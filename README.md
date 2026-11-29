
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

### Data Management

- [x] Butler repository initialization
- [x] Custom KCWI dimension model
- [x] Metadata translation and registration
- [x] Installable Python package and command-line tools
- [x] Custom FITS storage classes and formatters
- [x] Single-file ingestion and integrity validation
- [x] Batch raw FITS ingestion
- [x] Reproducible repository initialization and ingestion
- [ ] Full dataset integrity validation

### Pipeline Execution

- [x] Overscan subtraction and trimming (two-amplifier configurations)
- [x] PipelineTask connections and configuration
- [x] Diagnostic figure generation
- [x] Declarative pipeline definition using YAML
- [x] QuantumGraph construction and serialization
- [x] Pipeline execution through `pipetask`
- [x] Scientific and diagnostic output persistence
- [ ] Four-amplifier detector configurations
- [ ] Master bias generation
- [ ] Calibration registration and certification
- [ ] Automatic calibration selection
- [ ] Bias subtraction
- [ ] Multi-task pipeline execution
- [ ] Numerical validation against the KCWI DRP

## Current Implementation

### Data Management

The custom Butler dimension model supports both KCWI blue and red
channels, including independently acquired exposures and
detector-specific readout configurations (`ccdcfg`).

The ingestion workflow automatically translates FITS metadata,
registers dimension records, and ingests original FITS files
into the Butler Datastore.

The implementation has been tested on 103 raw exposures
(42 blue and 61 red) from a single observing night, spanning
four detector readout configurations.

### Pipeline Execution

The first implemented PipelineTask performs amplifier-specific
overscan subtraction and detector trimming, with configurable
overscan buffers for the blue and red cameras.

Scientific algorithms and diagnostic visualization are implemented
independently of Rubin's middleware. PipelineTask connections
declare dataset dependencies, while pipeline YAML files specify
tasks and processing configurations.

Rubin handles dataset selection, dependency resolution,
QuantumGraph construction, task execution, and output persistence.

The overscan pipeline has been successfully executed on 14 bias
exposures (7 blue and 7 red), producing:

- 14 overscan-corrected and trimmed FITS images.
- 14 diagnostic PNG figures.
- 14 task execution metadata datasets.
- 14 task execution logs.
- Task configuration and software package information.

The diagnostic figures include raw and corrected detector images,
overscan region boundaries, residual column profiles, and
residual row profiles.

## Pipeline Architecture

```mermaid
flowchart TD
    A[Raw KCWI FITS files] --> B[Metadata translation and ingestion]
    B --> C[Butler Registry]
    B --> D[Butler Datastore]

    E[PipelineTask definitions] --> G[QuantumGraph construction]
    F[Pipeline YAML] --> G
    C --> G

    G --> H[QuantumGraph]
    H --> I[Pipeline execution]
    D --> I

    I --> J[OverscanTask]
    J --> K[Corrected FITS images]
    J --> L[Diagnostic figures]
    I --> M[Execution metadata and logs]

    K --> N[Butler output collection]
    L --> N
    M --> N
```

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

### Query Raw Datasets

```bash
butler query-datasets butler_repo_kcwi raw \
    --collections KCWI/raw
```

### Retrieve a Raw Dataset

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

### Construct a QuantumGraph

Select bias exposures through the Registry and construct
a QuantumGraph for overscan correction:

```bash
pipetask qgraph \
    -b butler_repo_kcwi \
    -p pipelines/overscan.yaml \
    -i KCWI/raw \
    --output-run KCWI/overscan/v1 \
    -d "exposure.observation_type = 'bias'" \
    --save-qgraph data/overscan_bias.qgraph
```

Graph construction resolves the input datasets and processing
dependencies without executing the scientific algorithms.

For the test dataset, this produces a QuantumGraph containing
14 independent overscan quanta.

### Execute the Pipeline

Execute the previously constructed QuantumGraph:

```bash
pipetask run \
    -b butler_repo_kcwi \
    --qgraph data/overscan_bias.qgraph \
    --output-run KCWI/overscan/v1 \
    --register-dataset-types
```

Rubin retrieves the input datasets, executes the quanta,
and persists the resulting products through Butler.

### Query Pipeline Outputs

```bash
butler query-datasets butler_repo_kcwi "*" \
    --collections KCWI/overscan/v1
```

The overscan pipeline produces the following dataset types:

| Dataset Type | Description |
| --- | --- |
| `overscan_corrected` | Overscan-corrected and trimmed FITS image |
| `overscan_diagnostic` | Diagnostic PNG figure |
| `overscan_metadata` | Task execution metadata |
| `overscan_log` | Task execution log |
| `overscan_config` | Task configuration |
| `packages` | Software package information |

### Retrieve a Processed Dataset

```python
from lsst.daf.butler import Butler

butler = Butler.from_config(
    "butler_repo_kcwi",
    collections=["KCWI/overscan/v1"],
)

with butler.get(
    "overscan_corrected",
    instrument="KCWI",
    exposure=20230825000011,
) as corrected:
    image = corrected[0].data.copy()
    header = corrected[0].header.copy()
```

### Retrieve a Diagnostic Figure

In a Jupyter notebook:

```python
from IPython.display import Image, display

ref = butler.find_dataset(
    "overscan_diagnostic",
    instrument="KCWI",
    exposure=20230825000011,
)

uri = butler.getURI(ref)

display(Image(data=uri.read()))
```

Scientific products and diagnostic figures are retrieved through
Butler without requiring knowledge of their physical file paths.

### Pipeline Configuration

Processing parameters are defined through `PipelineTaskConfig`
and can be overridden in the pipeline YAML file.

For example, `pipelines/overscan.yaml` contains:

```yaml
description: KCWI detector overscan subtraction and trimming

tasks:
  overscan:
    class: kcwi_butler.tasks.overscan.OverscanTask
    config:
      blueBuffer: 20
      redBuffer: 5
```

The buffer parameters specify the number of columns excluded
from each edge of an amplifier's overscan region.

Different configurations can be executed using separate Butler
run collections, allowing multiple versions of processed
datasets to coexist within the same repository.

## Repository Structure

```text
kcwi_butler_poc/
├── configs/
│   ├── butler.yaml
│   └── dimensions.yaml
├── src/
│   └── kcwi_butler/
│       ├── __init__.py
│       ├── metadata.py
│       ├── registry.py
│       ├── formatters.py
│       ├── detector.py
│       ├── diagnostics.py
│       └── tasks/
│           ├── __init__.py
│           └── overscan.py
├── scripts/
│   ├── initialize_repo.py
│   ├── register_exposures.py
│   └── ingest_raw.py
├── pipelines/
│   └── overscan.yaml
├── notebooks/
├── environment.yml
├── pyproject.toml
└── README.md
```

Raw observational data, generated Butler repositories, and
serialized QuantumGraphs are excluded from version control.

## Current Limitations

- Overscan correction currently supports two horizontally
  arranged amplifiers.
- Detector assembly follows raw-array ordering rather than
  full physical detector coordinate mapping.
- Gain correction and read-noise estimation are not yet implemented.
- Processed FITS headers retain a subset of the original metadata.
- The scientific algorithms are simplified implementations and
  have not been numerically validated against the official KCWI DRP.
- Distributed execution and cloud-backed storage have not yet
  been tested.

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
