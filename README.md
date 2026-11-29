
# KCWI Butler Proof of Concept

A proof of concept for integrating the Keck Cosmic Web Imager (KCWI)
Data Reduction Pipeline (DRP) with the Vera C. Rubin Observatory's
Data Butler and PipelineTask framework.

## Motivation

Inspired by the SPHEREx Butler proof of concept, this project
explores Rubin's pipeline middleware for spectroscopic data reduction,
using the KCWI DRP as a reference.

The goal is to gain practical experience with Rubin's framework
and inform future pipeline development for the Stratospheric
Cosmic Web Imager (SCWI).

## Implementation Status

### Data Management

- [x] Butler repository initialization
- [x] Custom KCWI dimension model
- [x] Metadata translation and registration
- [x] Custom storage classes and FITS formatters
- [x] Batch raw data ingestion and retrieval
- [x] Reproducible command-line workflow
- [ ] Full dataset integrity validation

### Pipeline Execution

- [x] Overscan subtraction and trimming
- [x] PipelineTask connections and configuration
- [x] Diagnostic figure generation
- [x] Declarative pipeline definition
- [x] QuantumGraph construction and execution
- [x] Scientific and diagnostic output persistence
- [ ] Master bias generation
- [ ] Calibration certification and selection
- [ ] Bias subtraction
- [ ] Multi-task pipeline execution
- [ ] Numerical validation against the KCWI DRP

## Architecture

### Data Management

The Butler repository separates metadata management (Registry)
from physical data storage (Datastore).

A custom dimension model represents KCWI observations, including
independent blue and red exposures and detector-specific readout
configurations (`ccdcfg`).

```mermaid
flowchart TD
    A[Raw KCWI FITS files] --> B[Metadata translation and ingestion]

    B --> C
    B --> D

    subgraph Butler Repository
        subgraph C[Registry]
            I[Dimension records]
            J[Dataset references]
            K[Collections]
        end

        subgraph D[Datastore]
            L[Raw FITS files]
            M[Processed FITS files]
            N[Diagnostic figures]
            O[Configuration and execution records]
        end

        J -. Dataset location .-> D
    end
```

### KCWI Dimension Model

The custom dimension universe extends Rubin's default data model
with detector-specific CCD configurations.

```mermaid
flowchart TD
    I[instrument] --> D[detector]
    I --> E[exposure]
    I --> G[group]
    I --> T[day_obs]
    I --> F[physical_filter]

    D --> C[ccdcfg]

    E -. implies .-> D
    E -. implies .-> C
    E -. implies .-> G
    E -. implies .-> T
    E -. implies .-> F

    F -. implies .-> B[band]
```

Raw and processed exposure-level datasets are identified by
their instrument and exposure dimensions. Detector-level
calibrations can additionally be distinguished by `ccdcfg`.

### Pipeline Execution

Scientific algorithms are implemented independently of Rubin's
middleware. PipelineTasks declare dataset dependencies and
processing parameters, while YAML files define the pipeline.

Rubin handles data selection, dependency resolution, QuantumGraph
construction, execution, and output persistence.

```mermaid
flowchart TD
    A[PipelineTask definitions] --> D[QuantumGraph builder]
    B[Pipeline YAML] --> D
    C[Butler Registry] --> D

    D --> E[QuantumGraph]
    E --> F[Pipeline executor]

    G[Butler Datastore] --> F

    F --> H[Scientific algorithms]
    F --> I[Diagnostic visualization]

    H --> J[Processed datasets]
    I --> K[Diagnostic figures]
    F --> L[Execution metadata and logs]

    J --> M[Butler output collection]
    K --> M
    L --> M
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

### Data Ingestion

Initialize a repository and ingest raw KCWI FITS files:

```bash
python scripts/initialize_repo.py butler_repo_kcwi
python scripts/ingest_raw.py butler_repo_kcwi data/raw
```

Query the registered datasets:

```bash
butler query-datasets butler_repo_kcwi raw \
    --collections KCWI/raw
```

### Pipeline Execution

Construct a QuantumGraph for overscan correction:

```bash
pipetask qgraph \
    -b butler_repo_kcwi \
    -p pipelines/overscan.yaml \
    -i KCWI/raw \
    --output-run KCWI/overscan/v1 \
    -d "exposure.observation_type = 'bias'" \
    --save-qgraph data/overscan.qgraph
```

Execute the QuantumGraph:

```bash
pipetask run \
    -b butler_repo_kcwi \
    --qgraph data/overscan.qgraph \
    --output-run KCWI/overscan/v1 \
    --register-dataset-types
```

### Data Access

Query the pipeline outputs:

```bash
butler query-datasets butler_repo_kcwi "*" \
    --collections KCWI/overscan/v1
```

Retrieve a processed dataset through Butler:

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
) as dataset:
    image = dataset[0].data.copy()
```

Scientific products, diagnostic figures, configurations,
and execution records are managed within Butler.
Different processing versions can coexist in separate run
collections.

## Repository Structure

```text
kcwi_butler_poc/
├── configs/          # Butler and dimension configurations
├── src/
│   └── kcwi_butler/
│       ├── metadata.py
│       ├── registry.py
│       ├── formatters.py
│       ├── detector.py
│       ├── diagnostics.py
│       └── tasks/    # PipelineTask implementations
├── pipelines/        # Declarative pipeline definitions
├── scripts/          # Command-line utilities
├── notebooks/        # Exploration and validation
├── environment.yml
├── pyproject.toml
└── README.md
```

Raw data, generated Butler repositories, and serialized
QuantumGraphs are excluded from version control.

## Current Limitations

The current implementation focuses on middleware integration
rather than complete scientific equivalence with the KCWI DRP.
Detector processing currently supports two horizontally arranged
amplifiers and simplified detector assembly.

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
