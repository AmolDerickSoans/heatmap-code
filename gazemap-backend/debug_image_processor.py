import sys
from PIL import Image
import io

def main():
    if len(sys.argv) < 2:
        print("Usage: python debug_image_processor.py <path_to_image>")
        return

    image_path = sys.argv[1]
    print(f"---- Attempting to open {image_path} with Pillow ----")

    try:
        with open(image_path, 'rb') as f:
            file_data = f.read()
        
        print(f"Successfully read {len(file_data)} bytes from file.")

        image = Image.open(io.BytesIO(file_data))
        image.verify()

        print(f"---- SUCCESS! Pillow successfully verified the image. Format: {image.format}, Size: {image.size} ----")

    except Exception as e:
        print(f"---- FAILED! An exception occurred: {e} ----")

if __name__ == "__main__":
    main()
