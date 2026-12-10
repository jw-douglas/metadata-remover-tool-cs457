# Metadata Remover Tool CS457
Python tool for the viewing, removal, and comparison of JPEG metadata removal tools for CS457 Group 3 final project.

## Metadata Tool

### Installation
**This tool is intended for use with Python 3.X**

- Ensure Python 3 (3.12.x preferred) is installed on your machine.
- Unzip MetadataTool package into directory of your choice.
- Enter/Create Python virtual environment 
    ``` bash
    python -m venv .venv        # Install environment
    source .venv/bin/activate   # Linux/Mac venv activation 
    .venv\Scripts\activate      # Windows venv activation
    ```
- Install package requirements in virtual environment:
    ``` bash
    pip install -r requirements.txt
    ```

### Metadata Tool Usage `cli.py`

| Argument | input | Description |
|--|--|--|
| --view | path | View metadata from a JPEG file or a directory of JPEGs |
| --output | path | Output filename or directory for cleaned JPEG images |
| --random-name | N/A | Generate a randomized filename for cleaned JPEG images |
| --clean | path | Remove supported metadata from a JPEG file or directory, this command with no other flags removes all currently sported metadata categories (GPS, Date/Time, camera information and EXIF Thumbnails)  |
| --gps | N/A | Remove GPS and location metadata |
| --date | N/A | Remove date and time metadata |
| --camera | N/A | Remove camera and lens metadata |
| --thumbnail | N/A | Remove thumbnail image data |

**Path arguments can be paths to individual images or paths to directories**

### Example usage:
``` bash
python cli.py --clean test_images --output cleaned_images --thumbnail 
```
This will go through the images in `/test_images`, remove the EXIF thumbnail data, and save it to `/cleaned_images`.

## Compare Tool

Compare.py is designed to compare the metadata removal capabilities between exiftool, our tool and mat2. It comes pre-configured and can be run using 'python3 compare.py'.
This will run a comparison for the image "test_images\20261202_145206_motion.jpg" and will use the mat2 pre cleaned image also present in the repo. 

To change the image for comparison, adjust the variables "ORIGINAL_IMAGE" and "MAT2_IMAGE" at the top of the file to point to the path of the new image and its pre-cleaned mat2 counterpart.
Optionally, "MAT2_IMAGE" can be left blank and instead the program will prompt the user for it. The user can choose to offer no input during this and the program will skip it for comparison.

the user can also run ' python3 compare.py -o' or 'python3 compare.py --output' to generate a file with the comparison data, the file will generate in the current directory. The user can also add a path/filename to this argument to generate the file with a specific name or location.
