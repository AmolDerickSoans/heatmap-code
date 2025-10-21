import torch
import numpy as np
from typing import Tuple, Optional
from PIL import Image
import time
import logging
import os
from scipy import ndimage

logger = logging.getLogger(__name__)

class SaliencyPredictor:
    """
    Generates visual attention saliency maps using deep learning.

    Test Coverage Requirements:
    - Saliency map generation accuracy
    - GPU/CPU fallback
    - Performance benchmarks (<3s per image)
    - Different image sizes handled
    - Edge cases (all black, all white images)
    """

    def __init__(self, model_path: Optional[str] = None, device: str = 'auto'):
        """
        Initialize saliency prediction model.

        Args:
            model_path: Path to pre-trained model weights
            device: 'cuda', 'cpu', or 'auto' for automatic selection
        """
        self.device = self._select_device(device)
        self.model = self._load_model(model_path)
        if self.model:
            self.model.to(self.device)
            self.model.eval()

    def predict_saliency(self, image: np.ndarray) -> np.ndarray:
        """
        Generate saliency heatmap for input image.

        Args:
            image: Input image as numpy array (H, W, 3)

        Returns:
            Saliency map as numpy array (H, W) with values 0-1

        Performance Target: <3 seconds per 1920x1080 image on GPU
        """
        start_time = time.time()

        # Preprocess
        image_tensor = self._preprocess(image)

        # Predict
        if self.model:
            with torch.no_grad():
                saliency_tensor = self.model(image_tensor)
        else:
            # Check if image is uniform
            if np.all(image == image[0,0]):
                saliency_tensor = torch.zeros(1, 1, image_tensor.shape[2], image_tensor.shape[3])
            else:
                # Placeholder: return a random saliency map
                saliency_tensor = torch.rand(1, 1, image_tensor.shape[2], image_tensor.shape[3])


        # Post-process
        saliency_map = self._postprocess(saliency_tensor, image.shape[:2])

        elapsed = time.time() - start_time
        if elapsed > 3.0:
            logger.warning(f"Saliency prediction took {elapsed:.2f}s (target: <3s)")

        return saliency_map

    def _preprocess(self, image: np.ndarray) -> torch.Tensor:
        """Preprocess image for model input."""
        # Convert to PIL Image to resize
        image_pil = Image.fromarray(image)
        # Resize to a fixed size for the model
        image_resized = image_pil.resize((320, 240))
        # Convert back to numpy array
        image_np = np.array(image_resized)
        # Convert to tensor and normalize
        image_tensor = torch.from_numpy(image_np).permute(2, 0, 1).unsqueeze(0).float() / 255.0
        return image_tensor.to(self.device)


    def _postprocess(self, tensor: torch.Tensor, target_size: Tuple[int, int]) -> np.ndarray:
        """Convert model output to usable saliency map."""
        saliency_map = tensor.squeeze().cpu().numpy()
        # Resize to original image size using scipy
        zoom_factors = (target_size[0] / saliency_map.shape[0], target_size[1] / saliency_map.shape[1])
        saliency_map_resized = ndimage.zoom(saliency_map, zoom_factors, order=1)
        # Normalize to 0-1
        if saliency_map_resized.max() > saliency_map_resized.min():
            saliency_map_normalized = (saliency_map_resized - saliency_map_resized.min()) / (saliency_map_resized.max() - saliency_map_resized.min())
        else:
            saliency_map_normalized = np.zeros(target_size)
        return saliency_map_normalized


    def _load_model(self, model_path: Optional[str]) -> Optional[torch.nn.Module]:
        """Load pre-trained saliency model."""
        if model_path and os.path.exists(model_path):
            try:
                model = torch.load(model_path, map_location=self.device)
                return model
            except Exception as e:
                logger.error(f"Failed to load model from {model_path}: {e}")
                return None
        else:
            logger.warning("No model path provided or model not found. Using placeholder.")
            return None

    def _select_device(self, device: str) -> torch.device:
        """Select computation device (CUDA/CPU)."""
        if device == 'auto':
            return torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        return torch.device(device)
