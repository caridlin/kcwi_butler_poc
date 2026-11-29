
"""Initialize a KCWI Butler repository."""

import argparse
from pathlib import Path

from lsst.daf.butler import (
    Butler,
    DimensionConfig,
    StorageClassFactory,
)

from kcwi_butler.registry import register_instrument


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(
        description="Initialize a KCWI Butler repository."
    )

    parser.add_argument(
        "repo",
        type=Path,
        help="Path to the Butler repository",
    )

    parser.add_argument(
        "--dimensions",
        type=Path,
        default=PROJECT_ROOT / "configs/dimensions.yaml",
        help="Custom dimension configuration",
    )

    parser.add_argument(
        "--config",
        type=Path,
        default=PROJECT_ROOT / "configs/butler.yaml",
        help="Custom Butler configuration",
    )

    args = parser.parse_args()

    repo = args.repo.resolve()

    dimension_config = DimensionConfig(
        str(args.dimensions.resolve())
    )

    butler_config = args.config.resolve()

    if not butler_config.is_file():
        raise FileNotFoundError(butler_config)

    # Create the repository if it does not exist.
    if (repo / "butler.yaml").is_file():
        print(f"Repository already exists: {repo}")

    else:
        print(f"Creating repository: {repo}")

        Butler.makeRepo(
            str(repo),
            config=str(butler_config),
            dimensionConfig=dimension_config,
        )

    # Open the repository.
    butler = Butler.from_config(
        str(repo),
        writeable=True,
    )

    # Verify the dimension universe.
    if (
        butler.dimensions.namespace != dimension_config["namespace"]
        or butler.dimensions.version != dimension_config["version"]
    ):
        raise ValueError(
            "Repository dimension universe does not match "
            "the requested namespace and version."
        )

    # Verify that the custom storage class is available.
    try:
        storage_class = (
            StorageClassFactory()
            .getStorageClass("KCWIRawFITS")
        )
    except KeyError as exc:
        raise RuntimeError(
            "KCWIRawFITS is missing from the repository "
            "storage-class configuration."
        ) from exc

    # Register KCWI and its detectors.
    register_instrument(butler.registry)

    print("Dimension universe:", butler.dimensions)
    print("Storage class:", storage_class.name)
    print("Python type:", storage_class.pytype)
    print("KCWI instrument and detectors registered.")
    print("Repository initialization complete.")


if __name__ == "__main__":
    main()
