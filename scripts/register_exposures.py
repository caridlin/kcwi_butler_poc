
"""Register KCWI raw exposure metadata in Butler."""

import argparse
import logging
from pathlib import Path

from astropy.io import fits
from lsst.daf.butler import Butler

from kcwi_butler.registry import register_exposure


logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(
        description="Register KCWI raw exposure metadata."
    )

    parser.add_argument(
        "repo",
        type=Path,
        help="Path to the Butler repository",
    )

    parser.add_argument(
        "data",
        type=Path,
        help="Directory containing raw KCWI FITS files",
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s: %(message)s",
    )

    repo = args.repo.resolve()
    data_dir = args.data.resolve()

    if not data_dir.is_dir():
        raise FileNotFoundError(data_dir)

    butler = Butler.from_config(
        str(repo),
        writeable=True,
    )

    if butler.dimensions.namespace != "kcwi":
        raise ValueError(
            "This is not a KCWI Butler repository."
        )

    registry = butler.registry

    files = sorted(data_dir.rglob("k[br]*.fits"))

    if not files:
        raise FileNotFoundError(
            f"No KCWI FITS files found in {data_dir}"
        )

    logger.info("Found %d raw FITS files", len(files))

    for index, path in enumerate(files, start=1):

        try:
            header = fits.getheader(path)

            exposure_id = register_exposure(
                registry,
                header,
            )

            logger.info(
                "[%d/%d] %s -> %d",
                index,
                len(files),
                path.name,
                exposure_id,
            )

        except Exception as exc:
            raise RuntimeError(
                f"Failed to register {path.name}"
            ) from exc

    records = list(
        butler.query_dimension_records("exposure")
    )

    logger.info("Processed FITS files: %d", len(files))
    logger.info("Total registered exposures: %d", len(records))
    logger.info("Metadata registration complete.")


if __name__ == "__main__":
    main()
