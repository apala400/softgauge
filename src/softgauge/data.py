"""Download a dataset defined in datasets.toml and check that it is the expected file."""

import argparse
import hashlib
import sys
from pathlib import Path

import kagglehub
from pydantic import ValidationError

from softgauge.config import Settings, load_dataset_spec


def sha256_of(path: Path) -> str:
    """Return the SHA-256 checksum of a file as a lowercase hex string."""
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def download_dataset(name: str, data_dir: Path) -> Path:
    """Make sure the verified file for dataset `name` is in data_dir/name, and return its path.

    Skips the download if a correct copy is already there.
    Raises RuntimeError if the file is missing after download or its checksum is wrong.
    """
    spec = load_dataset_spec(name)
    target_dir = data_dir / name
    target = target_dir / spec["file_name"]
    expected = spec["sha256"]

    if target.exists() and sha256_of(target) == expected:
        print(f"Already present and verified: {target}")
        return target

    # Pin the exact version, so a newer upload on Kaggle can't silently replace it.
    handle = f"{spec['handle']}/versions/{spec['version']}"
    print(f"Downloading {handle} to {target_dir} ...")
    kagglehub.dataset_download(handle, output_dir=str(target_dir), force_download=True)

    if not target.exists():
        raise RuntimeError(f"Download finished, but {target} was not found.")

    actual = sha256_of(target)
    if actual != expected:
        raise RuntimeError(
            f"Checksum mismatch for {target}\n"
            f"  expected: {expected}\n"
            f"  got:      {actual}\n"
            "The file on Kaggle may have changed. It was left in place for inspection."
        )

    print(f"Downloaded and verified: {target}")
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description="Download and verify the raw dataset.")
    parser.add_argument(
        "--data-dir",
        type=Path,
        help="absolute path of the data folder (overrides SOFTGAUGE_DATA_DIR and .env)",
    )
    args = parser.parse_args()

    try:
        # Values passed here override environment variables and .env.
        settings = Settings(data_dir=args.data_dir) if args.data_dir else Settings()
    except ValidationError as error:
        sys.exit(
            f"Settings problem:\n{error}\n\n"
            "Set SOFTGAUGE_DATA_DIR in a .env file in the project folder (see .env.example), "
            "or as an environment variable, or pass --data-dir."
        )

    download_dataset("raw", settings.data_dir)


if __name__ == "__main__":
    main()