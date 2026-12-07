import argparse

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

if __name__ == "__main__":
    main()
