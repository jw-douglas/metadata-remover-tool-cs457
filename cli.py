import argparse
import piexif


def view_metadata(image_path):
    try:
        exif_data = piexif.load(image_path)

        found_metadata = False

        for category, tags in exif_data.items():
            if isinstance(tags, dict) and tags:
                print(f"\n[{category}]")

                for tag_id, value in tags.items():
                    tag_name = piexif.TAGS[category].get(
                        tag_id, {}
                    ).get("name", str(tag_id))

                    print(f"{tag_name}: {value}")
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
        metavar="IMAGE",
        help="View JPEG metadata without modifying the image"
    )
    args = parser.parse_args()
    if args.view:
        print(f"Viewing metadata for: {args.view}")
        view_metadata(args.view)

if __name__ == "__main__":
    main()
