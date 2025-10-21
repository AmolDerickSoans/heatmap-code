import boto3
from PIL import Image
import io
from typing import Optional, Tuple
import hashlib
import uuid
import os
from pathlib import Path

class ImageProcessor:
    """
    Handles image upload, validation, processing, and storage.
    Supports local storage for development and S3 for production.
    """

    def __init__(self, s3_bucket: str = None, max_size_mb: int = 10, max_resolution: Tuple[int, int] = (1920, 1080)):
        self.environment = os.environ.get('ENVIRONMENT', 'dev')
        self.max_size_bytes = max_size_mb * 1024 * 1024
        self.allowed_formats = {'PNG', 'JPEG', 'WEBP'}
        self.max_resolution = max_resolution

        if self.environment == 'production':
            self.s3_client = boto3.client('s3')
            self.s3_bucket = s3_bucket or os.environ.get('S3_BUCKET')
            if not self.s3_bucket:
                raise ValueError("S3_BUCKET environment variable is required for production environment.")
        else:
            # For dev, set up local storage directories
            self.local_storage_path = Path("local_uploads")
            self.originals_path = self.local_storage_path / "originals"
            self.processed_path = self.local_storage_path / "processed"
            self.heatmaps_path = self.local_storage_path / "heatmaps"
            self.originals_path.mkdir(parents=True, exist_ok=True)
            self.processed_path.mkdir(parents=True, exist_ok=True)
            self.heatmaps_path.mkdir(parents=True, exist_ok=True)

    def process_upload(self, file_data: bytes, filename: str) -> dict:
        """
        Process uploaded image and return metadata.
        """
        image_id = str(uuid.uuid4())
        file_extension = filename.split('.')[-1].upper()

        if file_extension not in self.allowed_formats:
            raise ValueError(f"Invalid image format: {file_extension}")

        if len(file_data) > self.max_size_bytes:
            raise ValueError("Image size exceeds the maximum limit.")

        try:
            image = Image.open(io.BytesIO(file_data))
            image.verify()  # Verify image integrity
            image = Image.open(io.BytesIO(file_data)) # Re-open after verify
        except Exception as e:
            raise ValueError(f"Corrupt or invalid image: {e}")

        width, height = image.size
        image_format = image.format

        # Save original image
        original_key = f"originals/{image_id}/{filename}"
        original_url = self._save_file(file_data, original_key)

        # Normalize and save processed image
        processed_image = self.normalize_image(image)
        processed_image_data = io.BytesIO()
        processed_image.save(processed_image_data, format='PNG')
        processed_image_data.seek(0)
        processed_key = f"processed/{image_id}/image.png"
        processed_url = self._save_file(processed_image_data.getvalue(), processed_key)

        return {
            'image_id': image_id,
            'original_url': original_url,
            'processed_url': processed_url,
            'width': width,
            'height': height,
            'format': image_format
        }

    def _save_file(self, image_data: bytes, key: str) -> str:
        """Conditionally saves file to S3 or local storage."""
        if self.environment == 'production':
            try:
                self.s3_client.put_object(Bucket=self.s3_bucket, Key=key, Body=image_data)
                return f"https://{self.s3_bucket}.s3.amazonaws.com/{key}"
            except Exception as e:
                raise IOError(f"S3 upload failed: {e}")
        else:
            # Save to local filesystem
            local_path = self.local_storage_path / key
            local_path.parent.mkdir(parents=True, exist_ok=True)
            with open(local_path, 'wb') as f:
                f.write(image_data)
            # Return a static URL path
            return f"/static/{key}"

    def normalize_image(self, image: Image.Image) -> Image.Image:
        """Normalize image for model input (resize, convert color space)."""
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        image.thumbnail(self.max_resolution, Image.Resampling.LANCZOS)
        return image
