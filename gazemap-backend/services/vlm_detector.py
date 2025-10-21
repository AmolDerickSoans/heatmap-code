import google.generativeai as genai
import json
import time
from typing import List, Dict, Optional
from functools import lru_cache
import redis
import os
import requests

class GeminiUIDetector:
    """
    Detects UI elements using Gemini 2.5 Pro vision model.

    Test Coverage Requirements:
    - Successful element detection
    - API error handling (rate limits, timeouts)
    - Response parsing accuracy
    - Caching behavior
    - Retry logic
    - Invalid responses handled
    """

    PROMPT_TEMPLATE = """
    Analyze this UI screenshot from the perspective of a human user seeing it for the first time. Identify the top 3 to 5 regions that will immediately draw the user's attention. Do not list all elements, only the primary focal points.

    For EACH focal region, provide:
    - "bounding_box": [y_min, x_min, y_max, x_max] normalized to a 0-1000 scale.
    - "attention_weight": A score from 0.0 to 1.0 indicating the intensity of visual attention this region will receive. A primary call-to-action might be 1.0, while a secondary interesting image might be 0.7.

    Return the output as a single JSON object with a single key, "focal_regions", containing a list of these objects.

    Example JSON structure:
    {
        "focal_regions": [
            {
                "bounding_box": [100, 200, 150, 350],
                "attention_weight": 0.95
            },
            {
                "bounding_box": [400, 100, 600, 900],
                "attention_weight": 0.8
            }
        ]
    }
    """

    def __init__(self, api_key: str = None, redis_client: redis.Redis = None):
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("Gemini API key not provided or set in environment variables.")
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-pro-vision')
        self.redis = redis_client
        self.max_retries = 3
        self.retry_delay = 2  # seconds

    def detect_elements(self, image_url: str, cache_key: str = None) -> Dict:
        """
        Detect focal regions in the given image.

        Returns:
            {
                'focal_regions': List[Dict],
                'processing_time_ms': int
            }

        Raises:
            APIError: If Gemini API fails after retries
            ValueError: If response parsing fails
        """
        start_time = time.time()

        # Check cache first
        if cache_key and self.redis:
            cached = self._get_from_cache(cache_key)
            if cached:
                return cached

        # Call Gemini API
        response_text = self._call_gemini_api(image_url)

        # Parse and validate response
        parsed_response = self._parse_response(response_text)

        # Validate focal regions
        if not self._validate_focal_regions(parsed_response.get("focal_regions", [])):
            raise ValueError("Invalid focal regions in response")

        processing_time_ms = int((time.time() - start_time) * 1000)
        parsed_response['processing_time_ms'] = processing_time_ms

        # Save to cache
        if cache_key and self.redis:
            self._save_to_cache(cache_key, parsed_response)

        return parsed_response

    def _call_gemini_api(self, image_url: str) -> str:
        """Make API call to Gemini with retry logic."""
        for attempt in range(self.max_retries):
            try:
                image_data = requests.get(image_url).content
                image_part = {"mime_type": "image/png", "data": image_data}
                response = self.model.generate_content([self.PROMPT_TEMPLATE, image_part])
                return response.text
            except Exception as e:
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                else:
                    raise IOError(f"Gemini API failed after {self.max_retries} retries: {e}")
        return ""


    def _parse_response(self, response: str) -> Dict:
        """Parse and validate Gemini response."""
        try:
            # The response might be in a markdown block
            if response.startswith("```json"):
                response = response[7:-4]
            return json.loads(response)
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse Gemini response as JSON: {e}")

    def _validate_focal_regions(self, focal_regions: List[Dict]) -> bool:
        """Ensure focal regions are valid (bounding boxes within 0-1000, attention weights 0-1)."""
        for region in focal_regions:
            bbox = region.get("bounding_box")
            weight = region.get("attention_weight")
            if not isinstance(bbox, list) or len(bbox) != 4:
                return False
            for val in bbox:
                if not isinstance(val, (int, float)) or not (0 <= val <= 1000):
                    return False
            if not isinstance(weight, (int, float)) or not (0.0 <= weight <= 1.0):
                return False
        return True

    def _get_from_cache(self, key: str) -> Optional[Dict]:
        """Retrieve cached detection results."""
        cached_data = self.redis.get(key)
        if cached_data:
            return json.loads(cached_data)
        return None

    def _save_to_cache(self, key: str, data: Dict, ttl: int = 3600):
        """Save detection results to cache."""
        self.redis.setex(key, ttl, json.dumps(data))
