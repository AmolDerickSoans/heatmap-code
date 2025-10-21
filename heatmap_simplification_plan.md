# Plan: Simplify Heatmap Generation

**Objective**: Refactor the heatmap generation process to rely solely on Gemini for identifying focal points and use OpenCV to render the heatmap. This will remove the PyTorch dependency and the `HeatmapFusionEngine`.

---

### Phase 1: Modify the VLM Detector

The goal here is to change the Gemini prompt to directly ask for the most salient regions, rather than a list of all UI elements.

1.  **File to Edit**: `services/vlm_detector.py`
2.  **Action**: Replace the existing `PROMPT_TEMPLATE` with a new one.
    *   **New Prompt Logic**: The prompt should instruct Gemini to act as a UX analyst and identify the top 3-5 points of interest for a human user's initial gaze. For each point, it must return a bounding box and a normalized "attention weight" (0.0 to 1.0) representing the intensity of focus.

    *   **Suggested New `PROMPT_TEMPLATE`**:
        ```python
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
        ```
3.  **Action**: Update the `detect_elements` method to parse the new `{"focal_regions": [...]}` structure.

---

### Phase 2: Isolate Future-Phase Services & Dependencies

Instead of deleting the more complex services, we will rename them to be reserved for a future "Phase 2" implementation. This keeps the advanced logic available for later use.

1.  **Action**: Rename the `saliency_predictor.py` file to mark it as a Phase 2 spike.
    ```bash
    mv services/saliency_predictor.py services/saliency_predictor_phase2_spike.py
    ```

2.  **Action**: Rename the `heatmap_fusion.py` file to mark it as a Phase 2 spike.
    ```bash
    mv services/heatmap_fusion.py services/heatmap_fusion_phase2_spike.py
    ```

3.  **File to Edit**: `requirements.txt`
4.  **Action**: Comment out the PyTorch-related libraries instead of removing them. Add a note for clarity.
    *   Find the lines containing `torch` and `torchvision`.
    *   Prepend a `#` to each line.
    *   Add a comment above them, e.g., `# Phase 2 Dependencies (Saliency Model)`.

5.  **Action**: Ensure `opencv-python-headless` and `numpy` are present and not commented out in `requirements.txt`.

---

### Phase 3: Create the New Heatmap Generator

This new service will be responsible for converting the bounding boxes from Gemini into a visual heatmap.

1.  **Action**: Create a new file: `services/heatmap_generator.py`.
2.  **Action**: Implement the `HeatmapGenerator` class inside this new file.

    *   **Suggested Implementation**:
        ```python
        import numpy as np
        import cv2

        class HeatmapGenerator:
            def generate_from_boxes(self, focal_regions: list, width: int, height: int) -> np.ndarray:
                """
                Generates a heatmap image from a list of focal regions.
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

                    # Draw a white spot on the canvas, with intensity based on weight
                    # The size of the spot can be based on the bounding box size
                    spot_intensity = 255 * weight
                    cv2.rectangle(heatmap_canvas, (x1, y1), (x2, y2), (spot_intensity), -1)

                # 3. Apply a heavy Gaussian blur to create the "heat" effect
                # The kernel size should be large and can be tuned
                kernel_size = int(max(width, height) / 10)
                if kernel_size % 2 == 0: kernel_size += 1 # Kernel must be odd
                blurred_heatmap = cv2.GaussianBlur(heatmap_canvas, (kernel_size, kernel_size), 0)

                # 4. Normalize the blurred map to a 0-255 range
                normalized_heatmap = cv2.normalize(blurred_heatmap, None, 0, 255, cv2.NORM_MINMAX, dtype=cv2.CV_8U)

                # 5. Apply a colormap to get the classic heatmap look
                colored_heatmap = cv2.applyColorMap(normalized_heatmap, cv2.COLORMAP_JET)

                return colored_heatmap
        ```

---

### Phase 4: Update the API Orchestration

Finally, tie the new services together in the main API logic.

1.  **File to Edit**: `api/main.py`
2.  **Action**: Modify the imports.
    *   Remove imports for `SaliencyPredictor` and `HeatmapFusionEngine`.
    *   Add an import for the new `HeatmapGenerator`.
3.  **Action**: Instantiate the new generator: `heatmap_generator = HeatmapGenerator()`.
4.  **Action**: In the `process_analysis` background task, replace the core logic.

    *   **Old Logic to Remove**:
        ```python
        # saliency_predictor = SaliencyPredictor()
        # saliency_map = saliency_predictor.predict_saliency(...)
        # fusion_engine = HeatmapFusionEngine()
        # result = fusion_engine.fuse(...)
        ```

    *   **New Logic to Add**:
        ```python
        # After getting the response from the vlm_detector
        focal_regions = vlm_result["focal_regions"]

        # Generate the heatmap image directly from the focal regions
        heatmap_image_array = heatmap_generator.generate_from_boxes(
            focal_regions=focal_regions,
            width=image_data['width'],
            height=image_data['height']
        )

        # Encode the image array to a byte buffer (e.g., PNG)
        _, buffer = cv2.imencode('.png', heatmap_image_array)
        image_bytes = buffer.tobytes()

        # Upload the final heatmap image to S3 and get the URL
        heatmap_url = image_processor.upload_to_s3(image_bytes, f"heatmaps/{analysis_id}.png")

        # Save the heatmap_url and other results to the database
        # ...
        ```

This plan accomplishes your goal of simplifying the architecture to a pure VLM-based approach, removing the PyTorch dependency, and generating a more visually appealing heatmap directly from Gemini's output.
