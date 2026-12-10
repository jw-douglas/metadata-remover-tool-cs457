# metadata-remover-tool-cs457
Repository for the creation and testing of the metadata remover tool for CS457 Group 3 final project


## compare tool

Compare.py is designed to compare the metadata removal capabilities between exiftool, our tool and mat2. It comes pre-configured and can be run using '''python3 compare.py'''.
This will run a comparison for the image "test_images\20261202_145206_motion.jpg" and will use the mat2 pre cleaned image also present in the repo. 

To change the image for comparison, adjust the variables "ORIGINAL_IMAGE" and "MAT2_IMAGE" at the top of the file to point to the path of the new image and its pre-cleaned mat2 counterpart.
Optionally, "MAT2_IMAGE" can be left blank and instead the program will prompt the user for it. The user can choose to offer no input during this and the program will skip it for comparison.

the user can also run ''' python3 compare.py -o''' or '''python3 compare.py --output''' to generate a file with the comparison data, the file will generate in the current directory. The user can also add a path/filename to this argument to generate the file with a specific name or location.