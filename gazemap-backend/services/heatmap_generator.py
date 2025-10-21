import numpy as np
import cv2

class HeatmapGenerator:
    """
    Generates visual heatmaps from focal region data.

    Test Coverage Requirements:
    - Heatmap generation from bounding boxes
    - Proper coordinate denormalization
    - Gaussian blur application
    - Colormap application
    - Output format validation
    """

    def generate_from_boxes(self, focal_regions: list, width: int, height: int) -> np.ndarray:
        """
        Generates a heatmap image from a list of focal regions.

        Args:
            focal_regions: List of dicts with 'bounding_box' and 'attention_weight'
            width: Image width in pixels
            height: Image height in pixels

        Returns:
            Colored heatmap as numpy array (H, W, 3) in BGR format
        """
        # 1. Create a blank canvas
        heatmap_canvas = np.zeros((height, width), dtype=np.float32)

        # 2. Draw "attention spots" for each focal region
        for region in focal_regions:
            box = region['bounding_box']
            weight = region['attention_weight']

            # Denormalize coordinates
            y1, x1 = int(box[0] * height / 1000), int(box[1] * width / 1000)
            y2, x2 = int(box[2] * height / 1000), int(box[3] * width / 1000)

            # Ensure coordinates are within bounds
            y1, y2 = max(0, y1), min(height, y2)
            x1, x2 = max(0, x1), min(width, x2)

            if y2 > y1 and x2 > x1:
                # Draw a white spot on the canvas, with intensity based on weight
                spot_intensity = 255 * weight
                cv2.rectangle(heatmap_canvas, (x1, y1), (x2, y2), (spot_intensity), -1)

        # 3. Apply a heavy Gaussian blur to create the "heat" effect
        # The kernel size should be large and can be tuned
        kernel_size = int(max(width, height) / 10)
        if kernel_size % 2 == 0:
            kernel_size += 1  # Kernel must be odd
        blurred_heatmap = cv2.GaussianBlur(heatmap_canvas, (kernel_size, kernel_size), 0)

        # 4. Normalize the blurred map to a 0-255 range
        normalized_heatmap = cv2.normalize(blurred_heatmap, None, 0, 255, cv2.NORM_MINMAX, dtype=cv2.CV_8U)

        # 5. Apply a colormap to get the classic heatmap look
        colored_heatmap = cv2.applyColorMap(normalized_heatmap, cv2.COLORMAP_JET)

        return colored_heatmap