import numpy as np
from scipy.ndimage import gaussian_filter
from typing import List, Dict, Tuple
# Removed OpenCV import - using scipy for image processing
import logging

logger = logging.getLogger(__name__)

class HeatmapFusionEngine:
    """
    Fuses VLM element detections with saliency predictions to create
    final predictive attention heatmap.

    Test Coverage Requirements:
    - Fusion algorithm correctness
    - UI-specific weight application
    - Smoothing quality
    - Output format accuracy
    - Edge case handling (no elements detected, etc.)
    """

    # UI element type weights (how much to boost attention)
    ELEMENT_WEIGHTS = {
        'button': 1.5,
        'cta': 1.8,
        'input': 1.2,
        'link': 1.3,
        'nav': 1.1,
        'image': 1.0,
        'text': 0.8,
        'background': 0.5
    }

    def __init__(self, sigma: float = 20):
        """
        Initialize fusion engine.

        Args:
            sigma: Gaussian blur sigma for smoothing (default: 20)
        """
        self.sigma = sigma

    def fuse(
        self,
        elements: List[Dict],
        saliency_map: np.ndarray,
        image_size: Tuple[int, int]
    ) -> Dict:
        """
        Fuse VLM detections with saliency map to create final heatmap.

        Args:
            elements: List of detected UI elements from VLM
            saliency_map: Base saliency prediction (H, W) normalized 0-1
            image_size: Original image size (height, width)

        Returns:
            {
                'heatmap': np.ndarray,  # Final heatmap (H, W) 0-1 normalized
                'element_scores': List[Dict],  # Per-element attention scores
                'top_focal_points': List[Tuple[int, int]],  # Top 5 attention points
                'scan_path': List[Tuple[int, int]],  # Predicted eye scan path
                'metrics': {
                    'average_attention': float,
                    'attention_dispersion': float,  # How scattered attention is
                    'above_fold_attention': float  # % attention in top 50%
                }
            }
        """
        # Initialize heatmap with saliency base
        heatmap = saliency_map.copy()

        # Enhance based on UI elements
        heatmap = self._apply_element_weights(heatmap, elements, image_size)

        # Apply UI-specific biases (F-pattern, above-fold)
        heatmap = self._apply_ui_biases(heatmap, image_size)

        # Smooth the heatmap
        heatmap = gaussian_filter(heatmap, sigma=self.sigma)

        # Normalize to 0-1
        heatmap = self._normalize(heatmap)

        # Calculate element-level scores
        element_scores = self._calculate_element_scores(elements, heatmap, image_size)

        # Find focal points
        focal_points = self._find_focal_points(heatmap, n=5)

        # Predict scan path
        scan_path = self._predict_scan_path(heatmap, focal_points)

        # Calculate metrics
        metrics = self._calculate_metrics(heatmap, image_size)

        return {
            'heatmap': heatmap,
            'element_scores': element_scores,
            'top_focal_points': focal_points,
            'scan_path': scan_path,
            'metrics': metrics
        }

    def _apply_element_weights(
        self,
        heatmap: np.ndarray,
        elements: List[Dict],
        image_size: Tuple[int, int]
    ) -> np.ndarray:
        """Apply UI-specific attention weights to detected elements."""
        h, w = image_size

        for elem in elements:
            # Parse bounding box (normalized 0-1000)
            bbox = elem['bounding_box']
            y1 = int(bbox[0] * h / 1000)
            x1 = int(bbox[1] * w / 1000)
            y2 = int(bbox[2] * h / 1000)
            x2 = int(bbox[3] * w / 1000)

            # Ensure coordinates are within bounds
            y1, y2 = max(0, y1), min(h, y2)
            x1, x2 = max(0, x1), min(w, x2)

            if y2 <= y1 or x2 <= x1:
                continue  # Skip invalid bounding boxes

            # Get weight for this element type
            elem_type = elem['type']
            weight = self.ELEMENT_WEIGHTS.get(elem_type, 1.0)

            # Apply importance score
            importance = elem['importance_score'] / 100.0
            final_weight = 1.0 + (weight - 1.0) * importance

            # Boost this region in heatmap
            heatmap[y1:y2, x1:x2] *= final_weight

        return heatmap

    def _apply_ui_biases(self, heatmap: np.ndarray, image_size: Tuple[int, int]) -> np.ndarray:
        """
        Apply known UI attention biases:
        - F-pattern: More attention to top-left, then horizontal scan
        - Above-fold: More attention to top 50% of page
        - Center bias: Slight boost to center regions
        """
        h, w = image_size

        # Create bias masks
        # F-pattern bias
        f_pattern_mask = self._create_f_pattern_mask(h, w)

        # Above-fold bias
        above_fold_mask = self._create_above_fold_mask(h, w)

        # Center bias
        center_mask = self._create_center_bias_mask(h, w)

        # Combine biases (multiplicative)
        combined_bias = f_pattern_mask * above_fold_mask * center_mask

        # Apply to heatmap
        heatmap *= combined_bias

        return heatmap

    def _create_f_pattern_mask(self, h: int, w: int) -> np.ndarray:
        """Create F-pattern attention bias mask."""
        # F-pattern: High at top-left, decreases going down and right
        mask = np.ones((h, w))

        # Top region gets highest weight
        top_weight = 1.3
        top_region = int(h * 0.3)
        mask[:top_region, :] *= top_weight

        # Left side gets additional weight
        left_weight = 1.2
        left_region = int(w * 0.4)
        mask[:, :left_region] *= left_weight

        # Create gradient that decreases downward
        y_gradient = np.linspace(1.0, 0.7, h).reshape(-1, 1)
        mask *= y_gradient

        return mask

    def _create_above_fold_mask(self, h: int, w: int) -> np.ndarray:
        """Create above-fold bias mask (top 50% gets more attention)."""
        mask = np.ones((h, w))
        above_fold_height = h // 2
        mask[:above_fold_height, :] *= 1.4  # Boost top 50%
        mask[above_fold_height:, :] *= 0.8  # Reduce bottom 50%
        return mask

    def _create_center_bias_mask(self, h: int, w: int) -> np.ndarray:
        """Create center bias mask for natural eye attraction to center."""
        mask = np.ones((h, w))

        # Create 2D gaussian centered on image
        center_y, center_x = h // 2, w // 2
        y_coords, x_coords = np.ogrid[:h, :w]

        # Calculate distance from center
        dist_from_center = np.sqrt((y_coords - center_y)**2 + (x_coords - center_x)**2)
        max_dist = np.sqrt(center_y**2 + center_x**2)

        # Create gaussian falloff (slight boost near center)
        sigma = max_dist * 0.3
        gaussian = np.exp(-dist_from_center**2 / (2 * sigma**2))
        center_boost = 1.0 + 0.2 * gaussian  # Max 20% boost at center

        mask *= center_boost
        return mask

    def _calculate_element_scores(
        self,
        elements: List[Dict],
        heatmap: np.ndarray,
        image_size: Tuple[int, int]
    ) -> List[Dict]:
        """
        Calculate attention score for each detected element.

        Returns:
            List of element dicts with added 'attention_score' field (0-100)
        """
        h, w = image_size
        scored_elements = []

        for elem in elements.copy():
            # Parse bounding box
            bbox = elem['bounding_box']
            y1 = int(bbox[0] * h / 1000)
            x1 = int(bbox[1] * w / 1000)
            y2 = int(bbox[2] * h / 1000)
            x2 = int(bbox[3] * w / 1000)

            # Ensure coordinates are within bounds
            y1, y2 = max(0, y1), min(h, y2)
            x1, x2 = max(0, x1), min(w, x2)

            if y2 <= y1 or x2 <= x1:
                elem['attention_score'] = 0
            else:
                # Calculate average attention in bounding box
                region_attention = heatmap[y1:y2, x1:x2]
                avg_attention = np.mean(region_attention)
                elem['attention_score'] = min(100, int(avg_attention * 100))

            scored_elements.append(elem)

        return scored_elements

    def _find_focal_points(self, heatmap: np.ndarray, n: int = 5) -> List[Tuple[int, int]]:
        """
        Find top N focal points (highest attention areas).

        Returns:
            List of (y, x) coordinates
        """
        # Find local maxima using non-maximum suppression
        kernel_size = max(10, min(heatmap.shape) // 20)  # Adaptive kernel size
        kernel = np.ones((kernel_size, kernel_size)) / (kernel_size * kernel_size)

        # Apply slight blur to reduce noise
        smoothed = gaussian_filter(heatmap, sigma=1.0)

        # Find local maxima using maximum filter
        from scipy.ndimage import maximum_filter
        local_max = maximum_filter(smoothed, size=kernel_size)
        maxima_mask = (smoothed == local_max) & (smoothed > 0.1)  # Threshold to avoid very low attention areas

        # Get coordinates of maxima
        y_coords, x_coords = np.where(maxima_mask)
        values = smoothed[maxima_mask]

        # Sort by attention value (descending)
        sorted_indices = np.argsort(values)[::-1]

        focal_points = []
        for i in range(min(n, len(sorted_indices))):
            idx = sorted_indices[i]
            y, x = y_coords[idx], x_coords[idx]
            focal_points.append((int(y), int(x)))

        # If we don't have enough local maxima, add highest global points
        while len(focal_points) < n:
            # Find the highest remaining point
            max_idx = np.unravel_index(np.argmax(smoothed), smoothed.shape)
            y, x = max_idx

            # Check if this point is already in focal_points
            if (y, x) not in focal_points:
                focal_points.append((int(y), int(x)))

            # Zero out this region to find next maximum
            y1, y2 = max(0, y - kernel_size//2), min(smoothed.shape[0], y + kernel_size//2)
            x1, x2 = max(0, x - kernel_size//2), min(smoothed.shape[1], x + kernel_size//2)
            smoothed[y1:y2, x1:x2] = 0

        return focal_points[:n]

    def _predict_scan_path(
        self,
        heatmap: np.ndarray,
        focal_points: List[Tuple[int, int]]
    ) -> List[Tuple[int, int]]:
        """
        Predict likely eye scan path through focal points.
        Considers natural reading patterns (top-to-bottom, left-to-right).
        """
        if not focal_points:
            return []

        # Sort focal points by reading order: top-to-bottom, then left-to-right
        sorted_points = sorted(focal_points, key=lambda p: (p[0], p[1]))  # Sort by y, then x

        # Create a more natural scan path by considering attention flow
        scan_path = [sorted_points[0]]  # Start with top-left most point

        remaining_points = sorted_points[1:]

        while remaining_points:
            current_point = scan_path[-1]

            # Find the next point with highest attention that makes sense in reading flow
            best_next = None
            best_score = -1

            for point in remaining_points:
                # Calculate distance and attention
                distance = np.sqrt((point[0] - current_point[0])**2 + (point[1] - current_point[1])**2)
                attention = heatmap[point[0], point[1]]

                # Favor points that are reasonably close and have high attention
                # Also favor downward/rightward movement (natural reading direction)
                direction_bonus = 0
                if point[0] >= current_point[0] - 50:  # Not too far up
                    direction_bonus += 0.2
                if point[1] >= current_point[1] - 20:  # Slight preference for rightward
                    direction_bonus += 0.1

                score = attention / (1 + distance/100) + direction_bonus

                if score > best_score:
                    best_score = score
                    best_next = point

            if best_next:
                scan_path.append(best_next)
                remaining_points.remove(best_next)
            else:
                # If no good next point, just take the first remaining
                scan_path.append(remaining_points.pop(0))

        return scan_path

    def _calculate_metrics(self, heatmap: np.ndarray, image_size: Tuple[int, int]) -> Dict:
        """Calculate aggregate attention metrics."""
        h, w = image_size

        # Average attention
        average_attention = float(np.mean(heatmap))

        # Attention dispersion (variance)
        attention_dispersion = float(np.var(heatmap))

        # Above-fold attention (% in top 50%)
        above_fold_height = h // 2
        above_fold_region = heatmap[:above_fold_height, :]
        above_fold_attention = float(np.mean(above_fold_region))

        # Normalize above-fold attention as percentage
        total_attention = np.sum(heatmap)
        above_fold_total = np.sum(above_fold_region)
        above_fold_percentage = float(above_fold_total / total_attention) if total_attention > 0 else 0

        return {
            'average_attention': average_attention,
            'attention_dispersion': attention_dispersion,
            'above_fold_attention': above_fold_percentage
        }

    def _normalize(self, heatmap: np.ndarray) -> np.ndarray:
        """Normalize heatmap to 0-1 range."""
        min_val = heatmap.min()
        max_val = heatmap.max()
        if max_val == min_val:
            return np.zeros_like(heatmap)
        return (heatmap - min_val) / (max_val - min_val)