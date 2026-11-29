"""Ingest raw KCWI FITS files into Butler."""

import argparse
import logging
from pathlib import Path

from astropy.io import fits

from lsst.daf.butler import (
    Butler,
    DatasetType,
    DatasetRef,
    FileDataset,
)

from kcwi_butler.metadata import translate_metadata
from kcwi_butler.registry import register_exposure
from kcwi_butler.formatters import KCWIRawFormatter


logger = logging.getLogger(__name__)


def ingest_file(butler, raw_type, path, run):
    """Register metadata and ingest one raw FITS file."""

    registry = butler.registry

    # Read and translate the FITS header.
    header = fits.getheader(path)
    metadata = translate_metadata(header)

    # Register the exposure and its dimension dependencies.
    register_exposure(registry, header)

    # Resolve the complete data coordinate.
    data_id = registry.expandDataId({
        "instrument": metadata["instrument"],
        "exposure": metadata["exposure"],
    })

    # Check whether the dataset already exists.
    existing = registry.findDataset(
        "raw",
        data_id,
        collections=run,
    )

    if existing is not None:
        return False

    # Create a dataset reference.
    ref = DatasetRef(
        raw_type,
        data_id,
        run=run,
    )

    # Associate the physical file with the dataset.
    dataset = FileDataset(
        str(path),
        refs=[ref],
        formatter=KCWIRawFormatter,
    )

    # Copy the original FITS file into the Datastore.
    butler.ingest(dataset, transfer="copy")

    return True


def main():
    parser = argparse.ArgumentParser(
        description="Ingest raw KCWI FITS files."
    )

    parser.add_argument(
        "repo",
        type=Path,
        help="Path to the Butler repository",
    )

    parser.add_argument(
        "data",
        type=Path,
        help="Raw FITS file or directory",
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s: %(message)s",
    )

    repo = args.repo.resolve()
    data = args.data.resolve()

    run = "KCWI/raw"

    # Discover input files.
    if data.is_file():
        files = [data]

    elif data.is_dir():
        files = sorted(data.rglob("k[br]*.fits"))

    else:
        raise FileNotFoundError(data)

    if not files:
        raise FileNotFoundError(
            f"No KCWI FITS files found in {data}"
        )

    # Open the Butler repository.
    butler = Butler.from_config(
        str(repo),
        writeable=True,
    )

    if butler.dimensions.namespace != "kcwi":
        raise ValueError(
            "This is not a KCWI Butler repository."
        )

    registry = butler.registry

    # Register the raw dataset type.
    raw_type = DatasetType(
        "raw",
        dimensions=["instrument", "exposure"],
        storageClass="KCWIRawFITS",
        universe=butler.dimensions,
    )

    registry.registerDatasetType(raw_type)

    # Register the raw run collection.
    registry.registerRun(run)

    logger.info("Found %d FITS files", len(files))

    ingested = 0
    skipped = 0

    # Process all input files.
    for index, path in enumerate(files, start=1):

        try:
            added = ingest_file(
                butler,
                raw_type,
                path,
                run,
            )

            if added:
                ingested += 1
                status = "Ingested"

            else:
                skipped += 1
                status = "Already registered"

            logger.info(
                "[%d/%d] %s: %s",
                index,
                len(files),
                status,
                path.name,
            )

        except Exception as exc:
            raise RuntimeError(
                f"Failed to ingest {path.name}"
            ) from exc

    logger.info("Ingestion complete.")
    logger.info("Total input files: %d", len(files))
    logger.info("Newly ingested: %d", ingested)
    logger.info("Already registered: %d", skipped)


if __name__ == "__main__":
    main()