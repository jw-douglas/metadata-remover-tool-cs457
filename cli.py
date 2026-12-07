import argparse
import piexif
from pathlib import Path
from PIL import Image


def format_metadata_value(value):
    if isinstance(value, bytes):
        try:
            return value.decode("utf-8").rstrip("\x00")
        except UnicodeDecodeError:
            return f"<Binary data: {len(value)} bytes>"
    if (
        isinstance(value, tuple)
        and len(value) == 2
        and all(isinstance(num, int) for num in value)
    ):
        numerator, denominator = value
        if denominator == 0:
            return "Undefined (division by zero)"
        return round(numerator / denominator, 7)
    return value


def validate_jpeg(image_path):
    path = Path(image_path)

    if not path.is_file():
        raise ValueError(f"File does not exist: {image_path}")
    if path.suffix.lower() not in (".jpg", ".jpeg"):
        raise ValueError("Only JPEG (.jpg and .jpeg) files are supported.")
    try:
        with Image.open(path) as img:
            if img.format != "JPEG":
                raise ValueError("The selected file is not a valid JPEG.")
            img.verify()
    except (OSError, SyntaxError) as error:
        raise ValueError(f"Cannot open JPEG file: {error}") from error
    return path


def view_metadata(image_path):
    try:
        exif_data = piexif.load(str(image_path))
        found_metadata = False

        for category, tags in exif_data.items():
            if isinstance(tags, dict) and tags:
                print(f"\n[{category}]")

                for tag_id, value in tags.items():
                    tag_name = piexif.TAGS[category].get(
                        tag_id, {}
                    ).get("name", str(tag_id))

                    print(f"{tag_name}: {format_metadata_value(value)}")
                    found_metadata = True

        if not found_metadata:
            print("No EXIF metadata found.")

    except (OSError, ValueError, piexif.InvalidImageDataError) as error:
        print(f"Could not read image metadata: {error}")


def main():
    parser = argparse.ArgumentParser(
        description="CS457 Image Metadata Remover Tool"
    )
    parser.add_argument(
        "--view",
        metavar="PATH",
        help="View metadata from a JPEG file or a directory of JPEGs"
    )
    args = parser.parse_args()
    
    if args.view:
        input_path = Path(args.view)
        if input_path.is_dir():
            images = sorted(
                file for file in input_path.iterdir()
                if file.is_file()
                and file.suffix.lower() in (".jpg", ".jpeg")
            )
            if not images:
                print("No JPEG images found in the directory.")
            for image in images:
                print(f"\n{'=' * 50}")
                print(f"Viewing metadata for: {image}")
                print("=" * 50)
                try:
                    validated_image = validate_jpeg(image)
                    view_metadata(validated_image)
                except (ValueError, OSError) as error:
                    print(f"Skipping {image.name}: {error}")
        else:
            try:
                image_path = validate_jpeg(input_path)
                print(f"Viewing metadata for: {image_path}")
                view_metadata(image_path)
            except ValueError as error:
                parser.error(str(error))


if __name__ == "__main__":
    main()
