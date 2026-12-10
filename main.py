import io
from os import path
from PIL import Image # pip install pillow 
import piexif # pip install piexif
import pathlib
import os
import argparse
from thumbnail import remove_thumbnail_file

# TODO: Change this to accept main args/run functions based on args. 
def process_image(image_path, output_path):
    """ Place holder for a driver function to process image(s) and remove metadata. """
    
    # todo add an if or some sort of flag to check if we want to remove the thumbnail or not.
    return remove_thumbnail_file(image_path, output_path)  # returns modified image bytes with thumbnail removed.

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

    # If a path is provided 
    if args.path:
        path = os.path.abspath(args.path)
        cleaned_dir = os.path.join(path, "cleaned")
        os.makedirs(cleaned_dir, exist_ok=True)

        for file in os.listdir(path):
            if file.lower().endswith((".jpg", ".jpeg")):
                output_path = os.path.join(cleaned_dir, file)
                process_image(os.path.join(path, file), output_path)
                print(f"Processed {file} and saved to {output_path}")

    # If a single image is provided
    if args.image:
        image_path = os.path.abspath(args.image)
        
        if args.output:
            output_path = os.path.abspath(args.output)
        else:
            image_name = os.path.basename(image_path)
            name, extension = os.path.splitext(image_name)

            output_dir = os.path.join(os.path.dirname(image_path), "output_images")
            os.makedirs(output_dir, exist_ok=True)

        output_path = os.path.join(output_dir, f"{name}_cleaned{extension}")
        
        process_image(image_path, output_path)
        print(f"Processed {image_path} and saved to {output_path}")

    # If no path or image is provided, process all images in the current working directory
    if not args.path and not args.image:
        cwd = os.getcwd()
        for file in os.listdir(cwd):
            if file.lower().endswith((".jpg", ".jpeg")):
                output_path = os.path.join(cwd, "cleaned_" + file)
                process_image(os.path.join(cwd, file), output_path)
                print(f"Processed {file} and saved to {output_path}")

if __name__ == "__main__":
    main()