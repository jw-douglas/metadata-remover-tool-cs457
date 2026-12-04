from os import path

from PIL import Image # pip install pillow 
import piexif # pip install piexif
import pathlib
import os
import argparse


def remove_thumbnail(image_path, output_path):    
    """ Removes embedded thumbnail from an image targeting the exif thumbnail data. 
        Rewrites to a new location if specified. """

    # Load image, remove thumbnail, and write to new location
    exif = piexif.load(image_path)
    exif["thumbnail"] = None  
    exif["1st"] = {}          
    piexif.insert(piexif.dump(exif), image_path, output_path) 

def path_exists(path):
    """ Checks if the given path exists.
        Raises an argparse.ArgumentTypeError if the path does not exist."""
    
    if not os.path.exists(path):
        raise argparse.ArgumentTypeError(f"Path '{path}' does not exist.")
    return path


def main():
    """ Takes in arguments for metadata removal and sets up the pipeline."""

    print("Hello CS457, preparing to remove image metadata.")
    
    # Argument Parser test setup
    parser = argparse.ArgumentParser(description ='Image metadata remover tools')
    # parser.add_argument("-date", action="store_true", help="Remove date and time.")
    parser.add_argument('-image', type=path_exists, help='Path to the image file') # Single image for now
    parser.add_argument('-output', type=str, help='Path to the output image file')
    args = parser.parse_args()
    print(str(args)) # To test args as they come in TODO remove later

    # TODO: Create list of images to process and loop through them
    # TODO: Change functions to return the edited image instead of writing to disk, then write to disk in main() after all edits are done

    remove_thumbnail(args.image, args.output) # TODO: Change to args.output


if __name__ == "__main__":
    main()