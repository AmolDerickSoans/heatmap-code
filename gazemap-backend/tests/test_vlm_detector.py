import pytest
import json
from unittest.mock import MagicMock, patch
from services.vlm_detector import GeminiUIDetector
import redis

@pytest.fixture
def mock_redis_client():
    return MagicMock(spec=redis.Redis)

@pytest.fixture
def gemini_detector(mock_redis_client):
    with patch('google.generativeai.GenerativeModel') as mock_model:
        import os
        os.environ['GEMINI_API_KEY'] = 'test-key'
        detector = GeminiUIDetector(redis_client=mock_redis_client)
        detector.model = mock_model
        return detector

class TestGeminiUIDetector:
    def test_successful_detection(self, gemini_detector):
        mock_response = {
            "focal_regions": [
                {"bounding_box": [100, 200, 150, 350], "attention_weight": 0.95}
            ]
        }
        gemini_detector.model.generate_content.return_value.text = json.dumps(mock_response)

        with patch('requests.get') as mock_get:
            mock_get.return_value.content = b'image data'
            result = gemini_detector.detect_elements("http://example.com/image.png")

        assert "focal_regions" in result
        assert result['focal_regions'][0]['attention_weight'] == 0.95
        assert 'processing_time_ms' in result

    def test_api_rate_limit_retry(self, gemini_detector):
        mock_response = MagicMock()
        mock_response.text = json.dumps({"focal_regions": []})
        gemini_detector.model.generate_content.side_effect = [Exception("Rate limit"), Exception("Rate limit"), mock_response]
        
        with patch('requests.get') as mock_get:
            mock_get.return_value.content = b'image data'
            with patch('time.sleep') as mock_sleep:
                gemini_detector.detect_elements("http://example.com/image.png")
                assert mock_sleep.call_count == 2

    def test_invalid_json_response(self, gemini_detector):
        gemini_detector.model.generate_content.return_value.text = "invalid json"
        with patch('requests.get') as mock_get:
            mock_get.return_value.content = b'image data'
            with pytest.raises(ValueError, match="Failed to parse Gemini response as JSON"):
                gemini_detector.detect_elements("http://example.com/image.png")

    def test_focal_region_validation_bad_box(self, gemini_detector):
        mock_response = {"focal_regions": [{"bounding_box": [0, 0, 1001, 100], "attention_weight": 0.9}]}
        gemini_detector.model.generate_content.return_value.text = json.dumps(mock_response)
        with patch('requests.get') as mock_get:
            mock_get.return_value.content = b'image data'
            with pytest.raises(ValueError, match="Invalid focal regions in response"):
                gemini_detector.detect_elements("http://example.com/image.png")

    def test_focal_region_validation_bad_weight(self, gemini_detector):
        mock_response = {"focal_regions": [{"bounding_box": [0, 0, 100, 100], "attention_weight": 1.1}]}
        gemini_detector.model.generate_content.return_value.text = json.dumps(mock_response)
        with patch('requests.get') as mock_get:
            mock_get.return_value.content = b'image data'
            with pytest.raises(ValueError, match="Invalid focal regions in response"):
                gemini_detector.detect_elements("http://example.com/image.png")

    def test_caching_behavior(self, gemini_detector, mock_redis_client):
        mock_response = {"focal_regions": []}
        mock_redis_client.get.return_value = None
        gemini_detector.model.generate_content.return_value.text = json.dumps(mock_response)

        with patch('requests.get') as mock_get:
            mock_get.return_value.content = b'image data'
            # First call should call the API and save to cache
            gemini_detector.detect_elements("http://example.com/image.png", cache_key="test_cache")
            mock_redis_client.setex.assert_called_once()

            # Second call should get from cache
            mock_redis_client.get.return_value = json.dumps(mock_response)
            gemini_detector.detect_elements("http://example.com/image.png", cache_key="test_cache")
            assert gemini_detector.model.generate_content.call_count == 1
