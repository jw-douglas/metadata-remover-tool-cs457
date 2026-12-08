# from os import path # Uncomment these for the simplified piexif thumbnail remover
# from PIL import Image # pip install pillow 
# import piexif # pip install piexif
import struct 

""" Helper class for removing embedded thumbnails from images. """

# JPEG thumbnail EXIF offsets
THUMBNAIL_OFFSET = 0x0201
THUMBNAIL_LENGTH = 0x0202

# APP1 segment
JPEG_MARKER_APP1 = 0xE1

# Start of compressed image data
JPEG_MARKER_START_OF_SCAN = 0xDA

EXIF_HEADER = b"Exif\0\0"

# TIFF structure
IFD_ENTRY_SIZE = 12
TIFF_TYPE_SHORT = 3


def find_thumbnail_segment(src_bytes):
    """ Finds the thumbnail segment in the JPEG file.
        Returns a pair of the thumbnail segment start and end if found, otherwise None."""
    
    # Skip the start of image marker
    position = 2 

    # While not EOF, iterate over the file 
    while position + 4 <= len(src_bytes) and src_bytes[position] == 0xFF:
        marker_code = src_bytes[position + 1]

        # If at start of image data, return
        if marker_code == JPEG_MARKER_START_OF_SCAN:
            return None

        # Unpacks big endian (">H") struct ignoring th 2 byte markers in front
        (segment_length,) = struct.unpack(">H", src_bytes[position + 2:position + 4])
        
        # Segment data starts after the segment marker, validate header
        data_start = position + 4
        data_start_exif = src_bytes[data_start:data_start + len(EXIF_HEADER)] == EXIF_HEADER
        
        # If valid validate markers and return the start and end position of the thumbnail data
        if marker_code == JPEG_MARKER_APP1 and data_start_exif:
            return position, position + 2 + segment_length
        
        # Else iterate past this segment
        position += 2 + segment_length
    
    # Found nothing
    return None

def remove_thumbnail(src_bytes):
    """ Walks through a jpegs bytes and finds the IFD1 section and removes
        the bytes that represent the thumbnail. Checks along the way to ensure
        the file structure is as expected and that there is in fact a thumbnail 
        section, returns the file bytes. Makes no change if there is no thumbnail segment"""

    # Confirm the image starts with the JPG marker
    if src_bytes[0:2] != b'\xff\xd8':
        raise ValueError("Source file is not a JPEG")
    
    # Get byte segment with thumbnail data
    thumbnail_segment  = find_thumbnail_segment(src_bytes)
    
    # No thumbnail data found, return image.
    if thumbnail_segment is None:
        return src_bytes

    # Save start/end in variables
    segment_start = thumbnail_segment[0]
    segment_end = thumbnail_segment[1]

    # Get the TIFF segment from the EXIF data, which starts after the EXIF header
    tiff_start = segment_start + 4 + len(EXIF_HEADER)
    tiff_segment = bytearray(src_bytes[tiff_start:segment_end])

    # Checks if stored as little or big endian
    byte_order = {b"II": "<", b"MM": ">"}.get(bytes(tiff_segment[:2]))
    if byte_order is None:
        raise ValueError("TIFF byte-order invalid")

    # Reads the 2-byte integer in the TIFF offset and honors its byte order
    def read_uint16(offset):
        return struct.unpack_from(byte_order + "H", tiff_segment, offset)[0]
    def read_uint32(offset):
        return struct.unpack_from(byte_order + "I", tiff_segment, offset)[0]

    # Get the offset for the IFD0 marker
    ifd0_offset = read_uint32(4)

    # Get number of entries in the IFD0 segment
    ifd0_entry_count = read_uint16(ifd0_offset)

    # The next pointer sits just past the IFD0 offset and it's number of entries
    next_ifd_pointer_position = ifd0_offset + 2 + IFD_ENTRY_SIZE * ifd0_entry_count

    # Read IFD1's byte location based off the end of IFD0's end
    ifd1_offset = read_uint32(next_ifd_pointer_position)

    # No thumbnail directory
    if ifd1_offset == 0:
        return src_bytes
    
    # Find number of entries in the IFD1 segment
    ifd1_entry_count = read_uint16(ifd1_offset)
    ifd1_end_offset = ifd1_offset + 2 + IFD_ENTRY_SIZE * ifd1_entry_count + 4
    
    if ifd1_end_offset > len(tiff_segment):
        raise ValueError("IFD1 runs past end of Exif data")

    # Read the thumbnail's tags
    thumbnail_tags = {}
    for entry_number in range(ifd1_entry_count):
        entry_offset = ifd1_offset + 2 + IFD_ENTRY_SIZE * entry_number
        tag_id = read_uint16(entry_offset)
        value_type = read_uint16(entry_offset + 2)
        
        # If the tag is one we are looking for confirm if it is in little/big endian
        if tag_id in (THUMBNAIL_OFFSET, THUMBNAIL_LENGTH):
            value_position = entry_offset + 8
            if value_type == TIFF_TYPE_SHORT:
                thumbnail_tags[tag_id] = read_uint16(value_position)
            else:
                thumbnail_tags[tag_id] = read_uint32(value_position)

    # Unlink IFD1 from IFD0 and wipe the IFD1 directory itself
    tiff_segment[next_ifd_pointer_position:next_ifd_pointer_position + 4] = bytes(4)
    tiff_segment[ifd1_offset:ifd1_end_offset] = bytes(ifd1_end_offset - ifd1_offset)

    # Get rid of the thumbnail bytes.
    thumbnail_offset = thumbnail_tags.get(THUMBNAIL_OFFSET)
    thumbnail_length = thumbnail_tags.get(THUMBNAIL_LENGTH)

    # Get end of thumbnail data and check that it is within the bounds of the TIFF segment
    if thumbnail_offset and thumbnail_length:
        thumbnail_end = thumbnail_offset + thumbnail_length

        # Check that the thumbnail offset and length are within the bounds of the TIFF segment
        if thumbnail_offset < 8 or thumbnail_end > len(tiff_segment):
            raise ValueError("thumbnail offset/length is out of range")

        # If thumbnail is at the end remove it
        if thumbnail_end == len(tiff_segment):
            del tiff_segment[thumbnail_offset:]

        # Else, if the thumbnail is not at the end, zero it out in place
        else:
            tiff_segment[thumbnail_offset:thumbnail_end] = bytes(thumbnail_length)

    # Get the new EXIF header plus the modified TIFF segment
    new_segment_data = EXIF_HEADER + bytes(tiff_segment)
    new_segment_length = len(new_segment_data) + 2 
    
    # Reassemble the bytes and return the updated data
    return (src_bytes[:segment_start] + bytes([0xFF, JPEG_MARKER_APP1]) + struct.pack(">H", new_segment_length) + new_segment_data + src_bytes[segment_end:])


def remove_thumbnail_file(source_path, output_path):
    """ Opens a JPEG file, removes the thumbnail, and writes the modified image to a new file. 
        Takes the source path and output path as arguments.
        Returns the number of bytes written to the output file. """

    # Open the source file and read its bytes
    with open(source_path, "rb") as source_file:
        source_bytes = source_file.read()

    # Remove the thumbnail from the image bytes and return the modified bytes
    with open(output_path, "wb") as output_file:
        return output_file.write(remove_thumbnail(source_bytes))


# Simplified version using piexif

# def remove_thumbnail(src_img):    
#    """ Simple thumbnail remover that uses the piexif library 
#        to remove the thumbnail from the exif data of a jpg. """

#     # Drops thumbnail and 1st IFD data from the exif data
#     if src_img["thumbnail"] is not None:
#         src_img["thumbnail"] = None  
#         src_img["1st"] = {}     
#     else:
#         print("No thumbnail found in EXIF data.")

#     return src_img