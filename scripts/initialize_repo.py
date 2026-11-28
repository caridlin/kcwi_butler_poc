
"""Initialize a KCWI Butler repository."""

import argparse
from pathlib import Path

from lsst.daf.butler import Butler, DimensionConfig

from kcwi_butler.registry import register_instrument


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
        default=Path("configs/dimensions.yaml"),
        help="Custom dimension configuration",
    )

    args = parser.parse_args()

    repo = args.repo.resolve()
    config_path = args.dimensions.resolve()

    dimension_config = DimensionConfig(str(config_path))

    if (repo / "butler.yaml").is_file():
        print(f"Repository already exists: {repo}")

    else:
        print(f"Creating repository: {repo}")

        Butler.makeRepo(
            str(repo),
            dimensionConfig=dimension_config,
        )

    butler = Butler.from_config(
        str(repo),
        writeable=True,
    )

    if (
        butler.dimensions.namespace != dimension_config["namespace"]
        or butler.dimensions.version != dimension_config["version"]
    ):
        raise ValueError(
            "Repository dimension universe does not match "
            "the requested namespace and version."
        )

    register_instrument(butler.registry)

    print("Dimension universe:", butler.dimensions)
    print("KCWI instrument and detectors registered.")
    print("Repository initialization complete.")


if __name__ == "__main__":
    main()
