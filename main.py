import io
from os import path
from PIL import Image # pip install pillow 
import piexif # pip install piexif
import pathlib
import os
import argparse


def remove_thumbnail(src_img):    
    """ Removes embedded thumbnail from an image targeting the exif thumbnail data."""

    # Drops thumbnail and 1st IFD data from the exif data
    if src_img["thumbnail"] is not None:
        src_img["thumbnail"] = None  
        src_img["1st"] = {}     
    else:
        print("No thumbnail found in EXIF data.")

    return src_img

def stale_thumbnail(src_img: dict, image_path):
    """ Checks if a thumbnail is present but possible stale"""

    # TODO: do we want this? Use this to check if a thumbnail is stale before removing? 
    # TODO: If we keep this, may want to implement a way to remake the thumbnail.
    thumb_bytes = src_img.get("thumbnail")
    if not thumb_bytes:
        print("No thumbnail found in EXIF data.")
        return False # No thumbnail

    thumbnail = Image.open(io.BytesIO(thumb_bytes)).convert("L")
    main = Image.open(image_path).convert("L")

    if abs(thumbnail.width / thumbnail.height - main.width / main.height) > 0.03: # Determine if this is a good value
        return True # Stale thumbnail
    else:
        return False # Thumbnail is not stale

# TODO: Change this to accept main args/run functions based on args. 
def process_image(image_path, output_path):
    """ Place holder for a driver function to process image(s) and remove metadata. """
    exif = piexif.load(image_path)
    exif = remove_thumbnail(exif)  # returns the modified exif dict
    piexif.insert(piexif.dump(exif), image_path, output_path)

def path_exists(path):
    """ Checks if the given path exists.
        Raises an argparse.ArgumentTypeError if the path does not exist."""
    
    if not os.path.exists(path):
        raise argparse.ArgumentTypeError(f"Path '{path}' does not exist.")
    return path

def image_exits(path):
    """ Checks if the given path exists and is a valid image file.
        Raises an argparse.ArgumentTypeError if the path does not exist or is not a valid image."""
    
    if not os.path.exists(path):
        raise argparse.ArgumentTypeError(f"Path '{path}' does not exist.")
    
    try:
        with Image.open(path) as img:
            img.verify()  # Verify that it's an image
    except (IOError, SyntaxError) as e:
        raise argparse.ArgumentTypeError(f"Path '{path}' is not a valid image file: {e}")
    
    return path


def main():
    """ Takes in arguments for metadata removal and sets up the pipeline."""

    print("Hello CS457, preparing to remove image metadata.")
    
    # Argument Parser test setup
    parser = argparse.ArgumentParser(description ='Image metadata remover tools')
    # parser.add_argument("-date", action="store_true", help="Remove date and time.")
    parser.add_argument('-image', type=image_exits, help='Path to the image file')
    parser.add_argument('-output', type=str, help='Path to the output image file')
    parser.add_argument('-path', type=path_exists, help='Path to the image folder')
    args = parser.parse_args()
    print(str(args)) # To test args as they come in TODO remove later

    # TODO maybe?: Streamline this and maybe abstract to function
    if args.path:
        path = os.path.abspath(args.path)
        cleaned_dir = os.path.join(path, "cleaned")
        os.makedirs(cleaned_dir, exist_ok=True)

        for file in os.listdir(path):
            if file.lower().endswith((".jpg", ".jpeg")):
                output_path = os.path.join(cleaned_dir, file)
                process_image(os.path.join(path, file), output_path)
                print(f"Processed {file} and saved to {output_path}")

    if args.image:
        image_path = os.path.abspath(args.image)
        
        if args.output:
            output_path = os.path.abspath(args.output)
        else:
            output_path = os.path.join(os.path.dirname(image_path), "cleaned_" + os.path.basename(image_path))
        
        process_image(image_path, output_path)
        print(f"Processed {image_path} and saved to {output_path}")

    if not args.path and not args.image:
        cwd = os.getcwd()
        for file in os.listdir(cwd):
            if file.lower().endswith((".jpg", ".jpeg")):
                output_path = os.path.join(cwd, "cleaned_" + file)
                process_image(os.path.join(cwd, file), output_path)
                print(f"Processed {file} and saved to {output_path}")

if __name__ == "__main__":
    main()