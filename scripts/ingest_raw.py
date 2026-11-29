
"""Ingest a raw KCWI FITS file into Butler."""

import argparse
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


def main():
    parser = argparse.ArgumentParser(
        description="Ingest a raw KCWI FITS file."
    )

    parser.add_argument("repo", type=Path)
    parser.add_argument("file", type=Path)

    args = parser.parse_args()

    path = args.file.resolve()
    run = "KCWI/raw"

    butler = Butler.from_config(
        str(args.repo.resolve()),
        writeable=True,
    )

    registry = butler.registry

    # Register the dataset type.
    raw_type = DatasetType(
        "raw",
        dimensions=["instrument", "exposure"],
        storageClass="KCWIRawFITS",
        universe=butler.dimensions,
    )

    registry.registerDatasetType(raw_type)

    # Register the collection.
    registry.registerRun(run)

    # Read and register exposure metadata.
    header = fits.getheader(path)
    metadata = translate_metadata(header)

    register_exposure(registry, header)

    # Resolve the complete data coordinate.
    data_id = registry.expandDataId({
        "instrument": metadata["instrument"],
        "exposure": metadata["exposure"],
    })

    # Check whether the dataset already exists.
    ref = registry.findDataset(
        "raw",
        data_id,
        collections=run,
    )

    if ref is not None:
        print(f"Already registered: {path.name}")
        return

    # Associate the file with a dataset reference.
    ref = DatasetRef(
        raw_type,
        data_id,
        run=run,
    )

    dataset = FileDataset(
        str(path),
        refs=[ref],
        formatter=KCWIRawFormatter,
    )

    # Copy the original FITS file into the Datastore.
    butler.ingest(dataset, transfer="copy")

    print(f"Ingested: {path.name}")
    print(f"Exposure ID: {metadata['exposure']}")
    print(f"Collection: {run}")


if __name__ == "__main__":
    main()
