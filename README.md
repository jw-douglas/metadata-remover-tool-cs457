# Metadata Remover Tool CS457
Python tool for the viewing, removal, and comparison of JPEG metadata removal tools for CS457 Group 3 final project.

## Metadata Tool

### Installation
**This tool is intended for use with Python 3.X**

- Ensure Python 3 (3.12.x preferred) is installed on your machine.
- Download or extract the project ZIP into a folder of your choice, then open a terminal in that folder.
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
### ExifTool Installation (Required for `compare.py`)

Install ExifTool using the command for your operating system:

- **Windows (PowerShell):** `winget install --id OliverBetz.ExifTool --exact`
- **macOS (Homebrew):** `brew install exiftool`
- **Linux (Ubuntu/Debian):** `sudo apt update && sudo apt install -y libimage-exiftool-perl`

After installation, run `exiftool -ver` to verify that ExifTool is installed correctly.

For other installation methods, visit the [official ExifTool website](https://exiftool.org/install.html).

### Metadata Tool Usage `cli.py`

| Argument | input | Description |
|--|--|--|
| --view | path | View metadata from a JPEG file or a directory of JPEGs |
| --output | path | Output filename or directory for cleaned JPEG images |
| --random-name | N/A | Generate a randomized filename for cleaned JPEG images |
| --clean | path | Remove supported metadata from a JPEG file or directory, this command with no other flags removes all currently supported metadata categories (GPS, Date/Time, camera information and EXIF Thumbnails)  |
| --gps | N/A | Remove GPS and location metadata |
| --date | N/A | Remove date and time metadata |
| --camera | N/A | Remove camera and lens metadata |
| --thumbnail | N/A | Remove thumbnail image data |

**The user must provide either `--view` or `--clean` followed by a file or directory path. Relative paths are resolved from the current working directory. Use `.` to select the current directory, for example, `python cli.py --clean .`.  Path arguments can be paths to individual images or paths to directories. Running `python cli.py` without arguments does not automatically process any images.**

### Example usage:
``` bash
python cli.py --clean test_images --output cleaned_images --thumbnail 
```
This will go through the images in `/test_images`, remove the EXIF thumbnail data, and save it to `/cleaned_images`.

## CLI Demonstration Screenshots

The following screenshots demonstrate how to use the metadata remover and verify its results.

### 1. CLI Help Menu

```bash
python cli.py --help
```

![CLI help menu](Documentation/Screenshots/01_cli_help.png)

*Figure 1: Displays the available CLI arguments and their descriptions.*

### 2. View Image Metadata

```bash
python cli.py --view test_images/20261202_145214.jpg
```

![View image metadata](Documentation/Screenshots/02_view_metadata.png)

*Figure 2: Displays the EXIF metadata stored in a JPEG image without modifying the original file.*

### 3. Remove GPS Metadata

```bash
python cli.py --clean test_images/20261202_145214.jpg --gps --output test_images/demo_gps_cleaned.jpg
```

![Remove GPS metadata](Documentation/Screenshots/03_remove_gps.png)

*Figure 3: Removes supported GPS metadata from a JPEG image and saves a separate cleaned copy.*

### 4. Remove Date/Time Metadata

```bash
python cli.py --clean test_images/20261202_145214.jpg --date --output test_images/demo_date_cleaned.jpg
```

![Remove date/time metadata](Documentation/Screenshots/04_remove_date.png)

*Figure 4: The `--clean --date` command removes supported date and time metadata from a JPEG image. The results are verified using ExifTool, although some manufacturer-specific timestamps may remain.*

### 5. Remove Camera Metadata

```bash
python cli.py --clean test_images/20261202_145214.jpg --camera --output test_images/demo_camera_cleaned.jpg
```

![Remove camera metadata](Documentation/Screenshots/05_remove_camera.png)

*Figure 5: Removes supported camera information, including manufacturer and model details.*

### Output Files

The tool saves cleaned images as new files without overwriting the originals.

- **Single image:** By default, the output is saved beside the original image with `cleaned_` added to its filename.
- **Directory:** By default, cleaned images are saved in a `cleaned` subdirectory inside the input directory.
- **Custom output:** Use `--output` to specify an output filename for a single image or an output directory when processing multiple images.
- **Random filenames:** Use `--random-name` to generate randomized filenames for cleaned images.

The tool does not overwrite existing output files.

## Project File Descriptions

| File | Description |
|---|---|
| `cli.py` | Main entry point for the metadata remover. Handles command-line arguments, viewing JPEG metadata, cleaning individual images or directories, output filenames, and input validation. |
| `cleaner.py` | Contains the functions for removing supported GPS, date/time, and camera metadata from EXIF, XMP, and IPTC metadata. |
| `thumbnail.py` | Removes embedded EXIF thumbnails by modifying JPEG metadata structures without recompressing the image. |
| `compare.py` | Compares metadata removal results between our tool, ExifTool, and mat2. It also checks whether the JPEG image data was preserved. |
| `requirements.txt` | Lists the Python packages needed to run the project. |
| `test_images/` | Contains sample JPEG images used for testing the tool. |
| `cleaned_images/` | Contains sample output images used for comparisons with other metadata removal tools. |
| `Threat_Modeling/threat_model.pdf` | Documents the privacy risks associated with image metadata and the threats the project aims to address. |
| `Documentation/annotated_bibliography.pdf` | Contains the annotated bibliography of sources consulted during the project, including a primary source and explanations of how and why each source was useful. |

## Compare Tool

Compare.py is designed to compare the metadata removal capabilities between exiftool, our tool and mat2. It comes pre-configured and can be run using `python3 compare.py`.
This will run a comparison for the image "test_images\20261202_145206_motion.jpg" and will use the mat2 pre cleaned image also present in the repo. 

To change the image for comparison, adjust the variables "ORIGINAL_IMAGE" and "MAT2_IMAGE" at the top of the file to point to the path of the new image and its pre-cleaned mat2 counterpart.
Optionally, "MAT2_IMAGE" can be left blank and instead the program will prompt the user for it. The user can choose to offer no input during this and the program will skip it for comparison.

The user can also run `python3 compare.py -o` or `python3 compare.py --output` to generate a file with the comparison data, the file will generate in the current directory. The user can also add a path/filename to this argument to generate the file with a specific name or location.

## Known Limitations

- **JPEG only:** The tool currently supports `.jpg` and `.jpeg` files. Other image formats are not supported.
- **Not all metadata is removed:** The tool focuses on supported GPS, date/time, camera, and EXIF thumbnail metadata. Other metadata fields may remain.
- **Samsung motion photos:** Some Samsung motion photos contain an embedded video and additional manufacturer-specific information that our cleaner does not remove.
- **No guarantee of complete privacy:** Users should verify cleaned images with a tool such as ExifTool before sharing files containing sensitive information.
- **Image preservation:** The cleaner is designed to preserve the original compressed JPEG image data rather than recompressing the photograph.
