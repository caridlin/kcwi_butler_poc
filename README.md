
# KCWI Butler Proof of Concept

A proof of concept for integrating the Keck Cosmic Web Imager (KCWI)
Data Reduction Pipeline (DRP) with the Vera C. Rubin Observatory's
Data Butler and PipelineTask framework.

## Motivation

Inspired by the SPHEREx Butler proof of concept, this project
explores the use of Rubin's pipeline middleware for spectroscopic
data reduction, using the existing KCWI DRP as a reference.

The goal is to gain practical experience with Rubin's framework
and inform future pipeline development for the Stratospheric
Cosmic Web Imager (SCWI).

## Initial Scope

Reproduce the initial detector-calibration steps of the KCWI DRP
using Rubin's middleware:

- [x] Butler repository initialization
- [x] Custom KCWI dimension model
- [x] Metadata translation and registration
- [x] Installable Python package and command-line tools
- [x] Custom FITS storage class and formatter
- [x] Single-file ingestion and integrity validation
- [x] Batch raw FITS ingestion
- [x] Reproducible repository initialization and ingestion
- [ ] Full dataset integrity validation
- [ ] Overscan subtraction and trimming
- [ ] Master bias generation
- [ ] Calibration registration and selection
- [ ] Bias subtraction
- [ ] Pipeline execution and validation against the KCWI DRP

## Current Implementation

The custom Butler dimension model supports both KCWI blue and red
channels, including independently acquired exposures and
detector-specific readout configurations (`ccdcfg`).

The ingestion workflow automatically translates FITS metadata,
registers dimension records, and ingests original FITS files
into the Butler Datastore.

The implementation has been tested on 103 raw exposures
(42 blue and 61 red) from a single observing night, spanning
four detector readout configurations.

## Quick Start

### Installation

```bash
git clone https://github.com/caridlin/kcwi_butler_poc.git
cd kcwi_butler_poc

conda env create -f environment.yml
conda activate kcwi_butler

python -m pip install -e .
```

### Initialize a Butler Repository

```bash
python scripts/initialize_repo.py butler_repo_kcwi
```

This initializes a Butler repository using the custom KCWI
dimension model and storage-class configuration.

### Ingest Raw FITS Data

Place raw KCWI FITS files in `data/raw/`, then run:

```bash
python scripts/ingest_raw.py butler_repo_kcwi data/raw
```

The ingestion script supports both individual FITS files and
directories, automatically registers exposure metadata, and
skips previously registered datasets.

### Query Datasets

```bash
butler query-datasets butler_repo_kcwi raw \
    --collections KCWI/raw
```

### Retrieve a Dataset

```python
from lsst.daf.butler import Butler

butler = Butler.from_config(
    "butler_repo_kcwi",
    collections=["KCWI/raw"],
)

# Example exposure ID from the test dataset.
with butler.get(
    "raw",
    instrument="KCWI",
    exposure=20230825000095,
) as raw:
    image = raw[0].data.copy()
    header = raw[0].header.copy()
```

## Repository Structure

```text
kcwi_butler_poc/
├── configs/          # Butler and dimension configurations
├── src/
│   └── kcwi_butler/  # Reusable Python package
├── scripts/          # Command-line tools
├── notebooks/        # Exploration and validation
├── environment.yml
├── pyproject.toml
└── README.md
```

Raw observational data and generated Butler repositories are
excluded from version control.

## Related Projects

- [KCWI DRP](https://github.com/Keck-DataReductionPipelines/KCWI_DRP)
- [KeckDRPFramework](https://github.com/Keck-DataReductionPipelines/KeckDRPFramework)
- [Rubin Data Butler](https://github.com/lsst/daf_butler)
- [Rubin Pipeline Framework](https://github.com/lsst/pipe_base)
- [Rubin Pipeline Execution](https://github.com/lsst/ctrl_mpexec)
- [SPHEREx Butler POC](https://github.com/Caltech-IPAC/spherex_butler_poc)

## References

- [Jenness et al. (2022), The Vera C. Rubin Observatory Data Butler and Pipeline Execution System](https://doi.org/10.1117/12.2629569)
- [KCWI DRP Documentation](https://kcwi-drp.readthedocs.io/en/1.2.0/)
- [Rubin Science Pipelines Documentation](https://pipelines.lsst.io/)

## Disclaimer

This is an independent experimental project, not an official
KCWI data reduction pipeline. Existing KCWI algorithms and
software are credited to their original developers.
