import pytest
import numpy as np
from services.heatmap_fusion import HeatmapFusionEngine

class TestHeatmapFusionEngine:
    """Tests for heatmap fusion logic."""

    @pytest.fixture
    def fusion_engine(self):
        return HeatmapFusionEngine(sigma=10)  # Smaller sigma for faster tests

    @pytest.fixture
    def sample_elements(self):
        return [
            {
                "id": "elem_1",
                "type": "button",
                "bounding_box": [100, 200, 150, 350],  # y1,x1,y2,x2 normalized 0-1000
                "importance_score": 85,
                "is_interactive": True,
                "visual_prominence": 9,
                "estimated_attention_weight": 0.78,
                "description": "Primary CTA button"
            },
            {
                "id": "elem_2",
                "type": "text",
                "bounding_box": [200, 100, 250, 400],
                "importance_score": 60,
                "is_interactive": False,
                "visual_prominence": 5,
                "estimated_attention_weight": 0.45,
                "description": "Header text"
            }
        ]

    @pytest.fixture
    def sample_saliency_map(self):
        """Create a sample saliency map."""
        return np.random.rand(480, 640).astype(np.float32)

    @pytest.fixture
    def image_size(self):
        return (480, 640)

    def test_fusion_output_shape(self, fusion_engine, sample_elements, sample_saliency_map, image_size):
        """Test output heatmap has correct shape."""
        result = fusion_engine.fuse(sample_elements, sample_saliency_map, image_size)

        assert result['heatmap'].shape == image_size
        assert isinstance(result['element_scores'], list)
        assert isinstance(result['top_focal_points'], list)
        assert isinstance(result['scan_path'], list)
        assert isinstance(result['metrics'], dict)

    def test_fusion_normalization(self, fusion_engine, sample_elements, sample_saliency_map, image_size):
        """Test output is normalized to 0-1."""
        result = fusion_engine.fuse(sample_elements, sample_saliency_map, image_size)

        heatmap = result['heatmap']
        assert heatmap.min() >= 0.0
        assert heatmap.max() <= 1.0

    def test_element_weight_application(self, fusion_engine, sample_elements, image_size):
        """Test that elements correctly boost heatmap regions."""
        # Create uniform saliency map
        saliency_map = np.ones((480, 640)) * 0.5

        result = fusion_engine.fuse(sample_elements, saliency_map, image_size)
        heatmap = result['heatmap']

        # Button region should be boosted (weight 1.5, importance 0.85)
        # Text region should be reduced (weight 0.8, importance 0.6)
        button_region = heatmap[100:150, 200:350]  # button bbox scaled
        text_region = heatmap[200:250, 100:400]    # text bbox scaled

        # Button region should have higher average attention
        assert np.mean(button_region) > np.mean(text_region)

    def test_cta_gets_highest_weight(self, fusion_engine, image_size):
        """Test CTA elements get highest attention weight."""
        elements = [
            {
                "id": "cta",
                "type": "cta",
                "bounding_box": [100, 100, 200, 200],
                "importance_score": 90,
                "is_interactive": True,
                "visual_prominence": 10,
                "estimated_attention_weight": 0.9,
                "description": "Call to action"
            },
            {
                "id": "button",
                "type": "button",
                "bounding_box": [300, 300, 400, 400],
                "importance_score": 80,
                "is_interactive": True,
                "visual_prominence": 8,
                "estimated_attention_weight": 0.7,
                "description": "Regular button"
            }
        ]

        saliency_map = np.ones((480, 640)) * 0.5
        result = fusion_engine.fuse(elements, saliency_map, image_size)
        heatmap = result['heatmap']

        cta_region = heatmap[100:200, 100:200]
        button_region = heatmap[300:400, 300:400]

        # CTA should get higher boost than regular button
        assert np.mean(cta_region) > np.mean(button_region)

    def test_f_pattern_bias(self, fusion_engine, image_size):
        """Test F-pattern bias is correctly applied."""
        elements = []  # No elements, just test bias
        saliency_map = np.ones((480, 640)) * 0.5

        result = fusion_engine.fuse(elements, saliency_map, image_size)
        heatmap = result['heatmap']

        # Top region should have higher attention due to F-pattern
        top_quarter = heatmap[:120, :]  # Top 25%
        bottom_quarter = heatmap[360:, :]  # Bottom 25%

        assert np.mean(top_quarter) > np.mean(bottom_quarter)

    def test_focal_points_detection(self, fusion_engine, image_size):
        """Test that focal points are correctly identified."""
        # Create saliency map with clear peaks
        saliency_map = np.zeros((480, 640))
        # Add some high attention points
        saliency_map[100, 100] = 1.0
        saliency_map[200, 300] = 0.9
        saliency_map[350, 500] = 0.8

        elements = []
        result = fusion_engine.fuse(elements, saliency_map, image_size)

        focal_points = result['top_focal_points']
        assert len(focal_points) == 5  # Should find up to 5 focal points

        # Check that high attention points are included
        points_set = set(focal_points)
        assert (100, 100) in points_set
        assert (200, 300) in points_set
        assert (350, 500) in points_set

    def test_scan_path_logic(self, fusion_engine, image_size):
        """Test scan path follows logical reading order."""
        # Create focal points in non-optimal order
        focal_points = [(300, 100), (100, 100), (200, 300)]  # bottom, top, middle

        saliency_map = np.ones((480, 640)) * 0.5
        result = fusion_engine.fuse([], saliency_map, image_size)

        # Manually test scan path prediction
        scan_path = fusion_engine._predict_scan_path(result['heatmap'], focal_points)

        # Should start with top-most point
        assert scan_path[0] == (100, 100)  # Top-left most point

    def test_no_elements_scenario(self, fusion_engine, sample_saliency_map, image_size):
        """Test fusion works when no elements detected."""
        elements = []
        result = fusion_engine.fuse(elements, sample_saliency_map, image_size)

        assert result['heatmap'].shape == image_size
        assert result['element_scores'] == []
        assert len(result['top_focal_points']) == 5  # Still finds focal points
        assert isinstance(result['metrics'], dict)

    def test_metrics_calculation(self, fusion_engine, sample_elements, sample_saliency_map, image_size):
        """Test that metrics are calculated correctly."""
        result = fusion_engine.fuse(sample_elements, sample_saliency_map, image_size)
        metrics = result['metrics']

        assert 'average_attention' in metrics
        assert 'attention_dispersion' in metrics
        assert 'above_fold_attention' in metrics

        assert 0.0 <= metrics['average_attention'] <= 1.0
        assert metrics['attention_dispersion'] >= 0.0
        assert 0.0 <= metrics['above_fold_attention'] <= 1.0

    def test_element_scores_calculation(self, fusion_engine, sample_elements, image_size):
        """Test element attention scores are calculated."""
        # Create heatmap with known values
        saliency_map = np.ones((480, 640)) * 0.5
        # Boost button region
        saliency_map[100:150, 200:350] = 0.8

        result = fusion_engine.fuse(sample_elements, saliency_map, image_size)
        element_scores = result['element_scores']

        assert len(element_scores) == 2
        for elem in element_scores:
            assert 'attention_score' in elem
            assert 0 <= elem['attention_score'] <= 100

        # Button should have higher score due to boosted region
        button_score = next(e['attention_score'] for e in element_scores if e['id'] == 'elem_1')
        text_score = next(e['attention_score'] for e in element_scores if e['id'] == 'elem_2')
        assert button_score > text_score

    def test_edge_case_empty_heatmap(self, fusion_engine, image_size):
        """Test handling of empty/uniform heatmap."""
        saliency_map = np.zeros((480, 640))
        elements = []

        result = fusion_engine.fuse(elements, saliency_map, image_size)

        # Should still produce valid output
        assert result['heatmap'].shape == image_size
        assert np.all(result['heatmap'] == 0.0)  # Should remain zero after normalization

    def test_invalid_bounding_boxes(self, fusion_engine, image_size):
        """Test handling of invalid bounding boxes."""
        elements = [
            {
                "id": "invalid",
                "type": "button",
                "bounding_box": [1000, 1000, 1000, 1000],  # Outside bounds
                "importance_score": 50,
                "is_interactive": True,
                "visual_prominence": 5,
                "estimated_attention_weight": 0.5,
                "description": "Invalid element"
            }
        ]

        saliency_map = np.ones((480, 640)) * 0.5
        result = fusion_engine.fuse(elements, saliency_map, image_size)

        # Should handle gracefully
        assert result['element_scores'][0]['attention_score'] == 0

    def test_smoothing_effect(self, fusion_engine, image_size):
        """Test that gaussian smoothing is applied."""
        # Create a very peaked saliency map
        saliency_map = np.zeros((480, 640))
        saliency_map[240, 320] = 1.0  # Single peak at center

        elements = []
        result = fusion_engine.fuse(elements, saliency_map, image_size)

        # After smoothing, the peak should be spread out
        center_value = result['heatmap'][240, 320]
        corner_value = result['heatmap'][0, 0]

        # Center should still be higher than corners, but not as extreme
        assert center_value > corner_value
        assert center_value < 1.0  # Should be smoothed down from 1.0