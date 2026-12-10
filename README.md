# Metadata Remover Tool CS457
Python tool for the viewing, removal, and comparison of JPEG metadata removal tools for CS457 Group 3 final project.

## Metadata Tool

### Installation
**This tool is intended for use with Python 3.X**

- Ensure Python 3 (3.12.x preferred) is installed on your machine.
- Unzip MetadataTool package into directory of your choice.
- Enter/Create Python virtual environment 
  - Create with `python -m venv .venv` 
  - Enter with `source .venv/bin/activate` Linux/Mac `.venv\Scripts\activate` Windows
- Install package requirements in virtual environment: `pip install -r requirements.txt`

### Command Line Interface

| Argument | Use | Description |
|--|--|--|
| `--view` |  |  |
|  |  |  |

### Use

## Compare Tool

To run the compare tool, adjust the directories in the program to the paths of original JPG, a location you want a cleaned exiftool JPG, and the location of the mat2 cleaned JPG (this was not automated due to mat2 being a linux only tool). use the -o argument to print out the results to a file in the current directory. Additionally add a path to this argument to put the file there.