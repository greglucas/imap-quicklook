"""Command line interface for IMAP quicklook generation."""

import argparse
import sys
from pathlib import Path

from .quicklook import create_quicklook_data


def main() -> None:
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description="Generate quicklook plots from IMAP science data files"
    )
    parser.add_argument(
        "input_file",
        type=str,
        help="Path to the CDF science data file to process",
    )
    parser.add_argument(
        "--upload",
        action="store_true",
        help="Upload generated plots to S3",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Enable verbose output",
    )

    args = parser.parse_args()

    # Validate input file exists
    input_path = Path(args.input_file)
    if not input_path.exists():
        print(f"Error: File {input_path} does not exist")
        sys.exit(1)

    if not input_path.suffix.lower() == ".cdf":
        print(f"Warning: File {input_path} does not have .cdf extension")

    try:
        if args.verbose:
            print(f"Processing file: {input_path}")

        dataset = create_quicklook_data(input_path)

        if args.verbose:
            print(f"Successfully processed {input_path}")
            print(f"Dataset dimensions: {dict(dataset.dims)}")
            print(f"Dataset variables: {list(dataset.data_vars)}")

    except Exception as e:
        print(f"Error processing {input_path}: {e}")
        if args.verbose:
            import traceback

            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
