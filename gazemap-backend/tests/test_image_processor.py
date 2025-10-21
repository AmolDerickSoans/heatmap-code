import pytest
from moto import mock_aws
import boto3
from PIL import Image
import io
from services.image_processor import ImageProcessor

@pytest.fixture
def aws_credentials():
    """Mocked AWS Credentials for moto."""
    import os
    os.environ["AWS_ACCESS_KEY_ID"] = "testing"
    os.environ["AWS_SECRET_ACCESS_KEY"] = "testing"
    os.environ["AWS_SECURITY_TOKEN"] = "testing"
    os.environ["AWS_SESSION_TOKEN"] = "testing"

@pytest.fixture
def s3_client(aws_credentials):
    with mock_aws():
        yield boto3.client("s3", region_name="us-east-1")

@pytest.fixture
def image_processor(s3_client):
    bucket_name = "test-bucket"
    s3_client.create_bucket(Bucket=bucket_name)
    # Set the environment variable for the bucket name
    import os
    os.environ['S3_BUCKET'] = bucket_name
    return ImageProcessor(s3_bucket=bucket_name)

def create_test_image(size=(100, 100), format='PNG'):
    image = Image.new('RGB', size)
    image_data = io.BytesIO()
    image.save(image_data, format=format)
    image_data.seek(0)
    return image_data.getvalue()

class TestImageProcessor:
    def test_valid_png_upload(self, image_processor):
        image_data = create_test_image()
        result = image_processor.process_upload(image_data, "test.png")
        assert result['image_id'] is not None
        assert "originals" in result['original_url']
        assert "processed" in result['processed_url']
        assert result['width'] == 100
        assert result['height'] == 100
        assert result['format'] == 'PNG'

    def test_invalid_format_rejected(self, image_processor):
        with pytest.raises(ValueError, match="Invalid image format: PDF"):
            image_processor.process_upload(b"not an image", "test.pdf")

    def test_oversized_image_rejected(self, image_processor):
        image_processor.max_size_bytes = 10  # 10 bytes
        image_data = create_test_image(size=(1000, 1000))
        with pytest.raises(ValueError, match="Image size exceeds the maximum limit."):
            image_processor.process_upload(image_data, "test.png")

    def test_corrupt_image_handled(self, image_processor):
        with pytest.raises(ValueError, match="Corrupt or invalid image"):
            image_processor.process_upload(b"corrupt image data", "test.png")

    def test_s3_upload_failure_handling(self, image_processor, monkeypatch):
        def mock_put_object(*args, **kwargs):
            raise Exception("S3 is down")

        monkeypatch.setattr(image_processor.s3_client, "put_object", mock_put_object)
        image_data = create_test_image()
        with pytest.raises(IOError, match="S3 upload failed"):
            image_processor.process_upload(image_data, "test.png")

    def test_image_normalization(self, image_processor):
        image = Image.new('RGB', (2000, 1200))
        normalized_image = image_processor.normalize_image(image)
        assert normalized_image.width <= 1920
        assert normalized_image.height <= 1080
        assert normalized_image.mode == 'RGB'
