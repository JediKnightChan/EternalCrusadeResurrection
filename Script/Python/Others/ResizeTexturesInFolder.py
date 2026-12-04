import os
from PIL import Image


def resize_textures_in_place(folder_path):
    # Supported image extensions
    valid_extensions = ('.png', '.jpg', '.jpeg', '.tga', '.bmp')

    # Target resolution
    target_size = (1024, 1024)

    # Counter for processed images
    count = 0

    print(f"Scanning folder: {folder_path}")

    # Loop through all files in the directory
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(valid_extensions):
            file_path = os.path.join(folder_path, filename)

            try:
                with Image.open(file_path) as img:
                    # Check if the texture is 2048x2048
                    if img.size == (2048, 2048):
                        print(f"Resizing: {filename}...")

                        # Resampling with Resampling.LANCZOS for high-quality texture downscaling
                        resized_img = img.resize(target_size, Image.Resampling.LANCZOS)

                        # Save the image back to its original path (in place)
                        resized_img.save(file_path, quality=95)
                        count += 1
            except Exception as e:
                print(f"Error processing {filename}: {e}")

    print(f"\nDone! Successfully resized {count} textures.")


# Example usage:
# Replace 'your_texture_folder_path' with the actual path to your textures
folder_to_process = r'C:\Users\JediKnight\Desktop\v\t\Game\Characters\Misc\ImperialGuard01\Textures'
resize_textures_in_place(folder_to_process)