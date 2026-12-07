import io
from os import path
from PIL import Image # pip install pillow 
import piexif # pip install piexif
import pathlib
import os

""" Helper class for removing embedded thumbnails from images. """



def remove_thumbnail(src_img):    
    """ Removes embedded thumbnail from an image targeting the exif thumbnail data."""

    # Drops thumbnail and 1st IFD data from the exif data
    if src_img["thumbnail"] is not None:
        src_img["thumbnail"] = None  
        src_img["1st"] = {}     
    else:
        print("No thumbnail found in EXIF data.")

    return src_img