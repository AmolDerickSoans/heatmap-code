import pytest
import torch
import numpy as np
from services.saliency_predictor import SaliencyPredictor

class TestSaliencyPredictor:
    def test_saliency_map_shape(self):
        predictor = SaliencyPredictor()
        image = np.random.randint(0, 256, (480, 640, 3), dtype=np.uint8)
        saliency_map = predictor.predict_saliency(image)
        assert saliency_map.shape == (480, 640)

    def test_saliency_values_normalized(self):
        predictor = SaliencyPredictor()
        image = np.random.randint(0, 256, (480, 640, 3), dtype=np.uint8)
        saliency_map = predictor.predict_saliency(image)
        assert saliency_map.min() >= 0.0
        assert saliency_map.max() <= 1.0

    def test_gpu_fallback_to_cpu(self, monkeypatch):
        monkeypatch.setattr(torch.cuda, "is_available", lambda: False)
        predictor = SaliencyPredictor()
        assert predictor.device.type == 'cpu'

    def test_edge_case_uniform_image(self):
        predictor = SaliencyPredictor()
        # All black image
        image = np.zeros((480, 640, 3), dtype=np.uint8)
        saliency_map = predictor.predict_saliency(image)
        assert np.all(saliency_map == 0)

        # All white image
        image = np.ones((480, 640, 3), dtype=np.uint8) * 255
        saliency_map = predictor.predict_saliency(image)
        assert np.all(saliency_map == 0)
