import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from fastapi import HTTPException
import json
from api.main import app

client = TestClient(app)

class TestAPIEndpoints:
    """
    API endpoint tests.

    CRITICAL: All API endpoints must be tested thoroughly.
    """

    def test_health_check(self):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    def test_create_analysis_success(self):
        """Test successful analysis creation."""
        with patch('api.main.verify_api_key', return_value='test_key'), \
             patch('api.main.check_rate_limit'), \
             patch('api.main.db') as mock_db, \
             patch('api.main.process_analysis') as mock_process_analysis:

            mock_db.create_job.return_value = 'test_analysis_id'

            response = client.post(
                "/api/v1/analyze",
                json={"image_url": "https://example.com/test.png"},
                headers={"Authorization": "Bearer test_key"}
            )

            assert response.status_code == 200
            data = response.json()
            assert "analysis_id" in data
            assert data["status"] == "pending"
            assert data["estimated_completion_seconds"] == 5
            mock_process_analysis.assert_called_once()

    def test_create_analysis_missing_api_key(self):
        """Test analysis creation without API key."""
        response = client.post(
            "/api/v1/analyze",
            json={"image_url": "https://example.com/test.png"}
        )
        assert response.status_code == 401

    def test_create_analysis_invalid_api_key(self):
        """Test analysis creation with invalid API key."""
        with patch('api.main.db') as mock_db:
            mock_db.get_user_by_api_key.return_value = None

            response = client.post(
                "/api/v1/analyze",
                json={"image_url": "https://example.com/test.png"},
                headers={"Authorization": "Bearer invalid_key"}
            )
            assert response.status_code == 401

    def test_create_analysis_missing_image_url(self):
        """Test analysis creation without image URL."""
        with patch('api.main.verify_api_key', return_value='test_key'):
            response = client.post(
                "/api/v1/analyze",
                json={},
                headers={"Authorization": "Bearer test_key"}
            )
            assert response.status_code == 400

    def test_create_analysis_rate_limit_exceeded(self):
        """Test rate limiting enforcement."""
        with patch('api.main.verify_api_key', return_value='test_key'), \
             patch('api.main.check_rate_limit', side_effect=HTTPException(status_code=429, detail="Rate limit exceeded")):
            
            response = client.post(
                "/api/v1/analyze",
                json={"image_url": "https://example.com/test.png"},
                headers={"Authorization": "Bearer test_key"}
            )
            assert response.status_code == 429
            assert "Rate limit exceeded" in response.text

    def test_get_analysis_success(self):
        """Test retrieving completed analysis."""
        with patch('api.main.verify_api_key', return_value='test_key'), \
             patch('api.main.db') as mock_db:

            mock_job = {
                "id": "test_analysis_id",
                "status": "completed",
                "api_key": "test_key"
            }
            mock_result = {
                "analysis_id": "test_analysis_id",
                "status": "completed",
                "heatmap_url": "https://example.com/heatmap.png",
                "element_scores": [],
                "focal_points": [[100, 200]],
                "scan_path": [[100, 200]],
                "metrics": {"average_attention": 0.5},
                "processing_time_ms": 1500,
                "created_at": "2024-01-01T00:00:00"
            }

            mock_db.get_job.return_value = mock_job
            mock_db.get_result.return_value = mock_result

            response = client.get(
                "/api/v1/analyze/test_analysis_id",
                headers={"Authorization": "Bearer test_key"}
            )

            assert response.status_code == 200
            data = response.json()
            assert data["analysis_id"] == "test_analysis_id"
            assert data["status"] == "completed"

    def test_get_analysis_still_processing(self):
        """Test retrieving analysis that's still processing."""
        with patch('api.main.verify_api_key', return_value='test_key'), \
             patch('api.main.db') as mock_db:

            mock_job = {
                "id": "test_analysis_id",
                "status": "processing",
                "api_key": "test_key"
            }

            mock_db.get_job.return_value = mock_job

            response = client.get(
                "/api/v1/analyze/test_analysis_id",
                headers={"Authorization": "Bearer test_key"}
            )

            assert response.status_code == 202

    def test_get_analysis_not_found(self):
        """Test retrieving non-existent analysis."""
        with patch('api.main.verify_api_key', return_value='test_key'), \
             patch('api.main.db') as mock_db:

            mock_db.get_job.return_value = None

            response = client.get(
                "/api/v1/analyze/nonexistent_id",
                headers={"Authorization": "Bearer test_key"}
            )

            assert response.status_code == 404

    def test_get_analysis_wrong_owner(self):
        """Test retrieving analysis owned by different user."""
        with patch('api.main.verify_api_key', return_value='test_key'), \
             patch('api.main.db') as mock_db:

            mock_job = {
                "id": "test_analysis_id",
                "status": "completed",
                "api_key": "different_key"
            }

            mock_db.get_job.return_value = mock_job

            response = client.get(
                "/api/v1/analyze/test_analysis_id",
                headers={"Authorization": "Bearer test_key"}
            )

            assert response.status_code == 403

    def test_get_heatmap_image_success(self):
        """Test downloading heatmap image."""
        with patch('api.main.verify_api_key', return_value='test_key'), \
             patch('api.main.db') as mock_db, \
             patch('api.main.generate_heatmap_image', return_value=b'mock_image_data'):

            mock_job = {
                "id": "test_analysis_id",
                "status": "completed",
                "api_key": "test_key"
            }
            mock_result = {"analysis_id": "test_analysis_id"}

            mock_db.get_job.return_value = mock_job
            mock_db.get_result.return_value = mock_result

            response = client.get(
                "/api/v1/analyze/test_analysis_id/heatmap",
                headers={"Authorization": "Bearer test_key"}
            )

            assert response.status_code == 200
            assert response.headers["content-type"] == "image/png"

    def test_get_heatmap_image_not_completed(self):
        """Test downloading heatmap when analysis not completed."""
        with patch('api.main.verify_api_key', return_value='test_key'), \
             patch('api.main.db') as mock_db:

            mock_job = {
                "id": "test_analysis_id",
                "status": "processing",
                "api_key": "test_key"
            }

            mock_db.get_job.return_value = mock_job

            response = client.get(
                "/api/v1/analyze/test_analysis_id/heatmap",
                headers={"Authorization": "Bearer test_key"}
            )

            assert response.status_code == 400

    def test_compare_designs_success(self):
        """Test A/B comparison endpoint."""
        with patch('api.main.verify_api_key', return_value='test_key'), \
             patch('api.main.db'), \
             patch('api.main.process_comparison') as mock_process_comparison:

            response = client.post(
                "/api/v1/compare",
                json={
                    "image_url_a": "https://example.com/a.png",
                    "image_url_b": "https://example.com/b.png"
                },
                headers={"Authorization": "Bearer test_key"}
            )

            assert response.status_code == 200
            data = response.json()
            assert "comparison_id" in data
            assert data["status"] == "pending"
            mock_process_comparison.assert_called_once()

    def test_usage_stats_success(self):
        """Test usage statistics endpoint."""
        with patch('api.main.verify_api_key', return_value='test_key'), \
             patch('api.main.db') as mock_db:

            mock_usage = {
                "analyses_used": 15,
                "analyses_limit": 1000,
                "reset_date": "2024-01-01T00:00:00",
                "current_tier": "pro"
            }

            mock_db.get_usage_stats.return_value = mock_usage

            response = client.get(
                "/api/v1/usage",
                headers={"Authorization": "Bearer test_key"}
            )

            assert response.status_code == 200
            data = response.json()
            assert data["analyses_used"] == 15
            assert data["current_tier"] == "pro"

    @pytest.mark.asyncio
    async def test_upload_image_success(self):
        """Test image upload endpoint."""
        from io import BytesIO
        from PIL import Image

        img = Image.new('RGB', (100, 100), color='red')
        img_bytes = BytesIO()
        img.save(img_bytes, format='PNG')
        img_bytes.seek(0)

        with patch('api.main.verify_api_key', return_value='test_key'), \
             patch('api.main.image_processor') as mock_processor:

            mock_processor.process_upload.return_value = {
                "original_url": "https://s3.amazonaws.com/test/image.png",
                "image_id": "test_image_id"
            }

            files = {"file": ("test.png", img_bytes.getvalue(), "image/png")}

            response = client.post(
                "/api/v1/upload",
                files=files,
                headers={"Authorization": "Bearer test_key"}
            )

            assert response.status_code == 200
            assert response.json()["image_id"] == "test_image_id"

    def test_upload_image_invalid_type(self):
        """Test upload with invalid file type."""
        with patch('api.main.verify_api_key', return_value='test_key'):
            files = {"file": ("test.pdf", b"fake pdf content", "application/pdf")}

            response = client.post(
                "/api/v1/upload",
                files=files,
                headers={"Authorization": "Bearer test_key"}
            )

            assert response.status_code == 400

    def test_cors_headers(self):
        """Test CORS headers are present on a valid request."""
        with patch('api.main.verify_api_key', return_value='test_key'), \
             patch('api.main.check_rate_limit'), \
             patch('api.main.db'), \
             patch('api.main.process_analysis'):
            
            response = client.post(
                "/api/v1/analyze",
                json={"image_url": "https://example.com/test.png"},
                headers={
                    "Authorization": "Bearer test_key",
                    "Origin": "https://example.com"
                }
            )
            assert "access-control-allow-origin" in response.headers

    def test_openapi_schema(self):
        """Test OpenAPI schema is accessible."""
        response = client.get("/openapi.json")
        assert response.status_code == 200
        schema = response.json()
        assert "paths" in schema
        assert "/api/v1/analyze" in schema["paths"]