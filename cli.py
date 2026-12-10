import tempfile
import shutil
from cleaner import clean_gps, clean_date, clean_camera, clean_all
from thumbnail import remove_thumbnail_file
from compare import get_jpeg_fingerprint
import argparse
import piexif
from pathlib import Path
from PIL import Image
import secrets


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


def get_output_path(image_path, output_path=None, random_name=False):
    image_path = Path(image_path)

    if random_name:
        filename = f"{secrets.token_hex(8)}{image_path.suffix.lower()}"
        return image_path.with_name(filename)
    if output_path:
        return Path(output_path)
    return image_path.with_name(f"cleaned_{image_path.name}")


def check_output_path(input_path, output_path):
    input_path = Path(input_path).resolve()
    output_path = Path(output_path).resolve()

    if input_path == output_path:
        raise ValueError(
            "Output path cannot be the same as the original image."
        )

    if output_path.exists():
        raise ValueError(
            f"Output file already exists: {output_path}"
        )

    return output_path

def get_selected_categories(args):
    categories = []

    if args.gps:
        categories.append("GPS")

    if args.date:
        categories.append("Date/Time")

    if args.camera:
        categories.append("Camera")

    if args.thumbnail:
        categories.append("Thumbnail")

    if not categories:
        categories.append("All")

    return categories


def clean_image(image_path, output_path, categories):
    cleaners = {
        "GPS": clean_gps,
        "Date/Time": clean_date,
        "Camera": clean_camera,
        "Thumbnail": remove_thumbnail_file,
        "All": clean_all,
    }

    if categories == ["All"]:
        selected_cleaners = [clean_all, remove_thumbnail_file]
    else:
        selected_cleaners = [
            cleaners[category]
            for category in categories
            if category in cleaners
        ]
    if not selected_cleaners:
        raise ValueError(
            "No supported cleaning categories were selected."
        )

    image_path = Path(image_path)
    output_path = Path(output_path)

    with tempfile.TemporaryDirectory() as temp_dir:
        current_image = image_path
        for index, cleaner in enumerate(selected_cleaners):
            temp_output = Path(temp_dir) / f"step_{index}.jpg"

            cleaner(str(current_image), str(temp_output))
            current_image = temp_output
        shutil.copy2(current_image, output_path)

    print(f"Removed: {', '.join(categories)}")
    print(f"Cleaned image saved to: {output_path}")
    warn_trailing_data(output_path)


def warn_trailing_data(image_path):
    try:
        fingerprint = get_jpeg_fingerprint(str(image_path))
        trailing_bytes = fingerprint["trailing_bytes"]

        if trailing_bytes > 0:
            print(
                f"WARNING: {image_path} contains "
                f"{trailing_bytes:,} bytes of data after "
                "the JPEG end marker."
            )
            print(
                "This extra data may contain embedded media "
                "or information not removed by the cleaner."
            )

    except (OSError, ValueError) as error:
        print(f"WARNING: Could not inspect trailing data: {error}")

def main():
    parser = argparse.ArgumentParser(
        description="CS457 Image Metadata Remover Tool"
    )
    parser.add_argument(
        "--view",
        metavar="PATH",
        help="View metadata from a JPEG file or a directory of JPEGs"
    )
    parser.add_argument(
        "--output",
        metavar="PATH",
        help="Output filename or directory for cleaned JPEG images"
    )
    parser.add_argument(
        "--random-name",
        action="store_true",
        help="Generate a randomized filename for cleaned JPEG images"
    )
    parser.add_argument(
        "--clean",
        metavar="PATH",
        help="Remove supported metadata from a JPEG file or directory"
    )
    parser.add_argument(
        "--gps",
        action="store_true",
        help="Remove GPS and location metadata"
    )
    parser.add_argument(
        "--date",
        action="store_true",
        help="Remove date and time metadata"
    )
    parser.add_argument(
        "--camera",
        action="store_true",
        help="Remove camera and lens metadata"
    )
    parser.add_argument(
        "--thumbnail",
        action="store_true",
        help="Remove thumbnail image data",
    )

    args = parser.parse_args()
    if (args.output or args.random_name) and not args.clean:
        parser.error(
            "--output and --random-name can only be used with --clean."
        )
    if (args.gps or args.date or args.camera or args.thumbnail) and not args.clean:
        parser.error(
            "--gps, --date, --thumbnail, and --camera can only be used with --clean."
        )
    if args.output and args.random_name:
        parser.error(
            "Cannot use --output and --random-name together. "
            "Choose one."
        )
    if args.view and args.clean:
        parser.error(
            "Cannot use --view and --clean together. Choose one."
        )   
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
    
    if args.clean:
        selected_categories = get_selected_categories(args)
        print(f"Selected metadata categories: {', '.join(selected_categories)}")
        input_path = Path(args.clean)

        if input_path.is_dir():
            images = sorted(
                file for file in input_path.iterdir()
                if file.is_file()
                and file.suffix.lower() in (".jpg", ".jpeg")
            )
            if not images:
                print("No JPEG images found in the directory.")
            else:
                print(f"Found {len(images)} JPEG image(s) to clean.")
            output_directory = (
                Path(args.output)
                if args.output
                else input_path / "cleaned"
            )
            for image in images:
                try:
                    validate_jpeg(image)
                    output_file = output_directory / get_output_path(
                        image,
                        random_name=args.random_name
                    ).name
                    output_file = check_output_path(image, output_file)
                    print(f"Ready to clean: {image.name}")
                    print(f"Output will be: {output_file}")
                    output_file.parent.mkdir(parents=True, exist_ok=True)
                    clean_image(image, output_file, selected_categories)
                except (ValueError, OSError) as error:
                    print(f"Skipping {image.name}: {error}")
        else:
            try:
                image_path = validate_jpeg(input_path)
                output_file = get_output_path(
                    image_path,
                    output_path=args.output,
                    random_name=args.random_name
                )
                output_file = check_output_path(image_path, output_file)
                print(f"Ready to clean: {image_path}")
                print(f"Output will be: {output_file}")
                clean_image(image_path, output_file, selected_categories)
            except (ValueError, OSError) as error:
                parser.error(f"Could not clean image: {error}")

if __name__ == "__main__":
    main()
