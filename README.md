
# KCWI Butler Proof of Concept

A proof of concept for integrating the Keck Cosmic Web Imager (KCWI)
Data Reduction Pipeline (DRP) with the Vera C. Rubin Observatory's
Data Butler and PipelineTask framework.

## Motivation

Inspired by the SPHEREx Butler proof of concept, this project
explores Rubin's pipeline middleware for spectroscopic data reduction,
using the KCWI DRP as a reference.

The project investigates three architectural advantages:

- Standardized dataset registration, storage, and retrieval,
  independent of physical file locations.
- Declarative pipeline definitions and automatic resolution
  of computational dependencies.
- Separation of scientific algorithms from execution and storage
  infrastructure, facilitating parallel and distributed processing.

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

- [x] [Overscan subtraction and trimming](docs/overscan.md)
      (two-amplifier configurations)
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

The data management infrastructure has been tested on one
night of KCWI observations (103 raw exposures).
The initial overscan PipelineTask has been successfully
executed on all 14 bias exposures from both cameras.

See [Overscan Processing and Diagnostic Results](docs/overscan.md)
for scientific implementation details and example outputs.

## Architecture

### Data Management

The Butler repository separates metadata management (Registry)
from physical data storage (Datastore), providing a uniform
interface for dataset access.

```mermaid
flowchart TD
    A[Raw KCWI FITS files] --> B[Metadata translation and ingestion]

    B --> R
    B --> D

    subgraph Repository[Butler Repository]
        R["Registry<br/>Dimensions, datasets, collections"]
        D["Datastore<br/>Raw data, processed data, diagnostics"]

        R -. Dataset references .-> D
    end

    style R fill:#DFEAF6,stroke:#8CAACB,color:#305C87
    style D fill:#DFEEE5,stroke:#84B19E,color:#28634F
```

### KCWI Dimension Model

The custom dimension universe extends Rubin's default data model
to represent independent KCWI blue and red exposures and
detector-specific CCD configurations.

```mermaid
flowchart TD
    I["instrument<br/><b>KCWI</b>"]

    I --> B["detector<br/><b>0 — BLUE</b>"]
    I --> R["detector<br/><b>1 — RED</b>"]

    B --> B1["ccdcfg<br/><b>2200509</b><br/>Slow readout"]
    B --> B2["ccdcfg<br/><b>2211000</b><br/>Fast readout"]

    R --> R1["ccdcfg<br/><b>2200101</b><br/>Slow readout"]
    R --> R2["ccdcfg<br/><b>2210100</b><br/>Fast readout"]

    classDef blue fill:#DFEAF6,stroke:#8CAACB,color:#305C87
    classDef red fill:#F2DEDE,stroke:#C59B9B,color:#884646
    classDef config fill:#DFEEE5,stroke:#84B19E,color:#28634F

    class I,B blue
    class R red
    class B1,B2,R1,R2 config
```

| Dimension | Description |
| --- | --- |
| `instrument` | Instrument identity |
| `detector` | Blue or red camera |
| `ccdcfg` | CCD configuration: binning, readout speed, gain setting, and amplifier mode |
| `exposure` | Individual observation identifier |

Exposure-level datasets are identified by `instrument` and
`exposure`. Each exposure determines its associated detector
and CCD configuration.

Detector-level calibrations can therefore be organized by
`instrument`, `detector`, and `ccdcfg`.

The configurations shown above are examples from the test dataset.

### Pipeline Execution

Scientific algorithms are implemented independently of Rubin's
middleware. PipelineTasks declare dataset dependencies and
processing parameters, while YAML files define the pipeline.

Rubin handles data selection, dependency resolution, QuantumGraph
construction, execution, and output persistence.

```mermaid
flowchart TD
    A[PipelineTask definitions] --> C[QuantumGraph builder]
    B[Pipeline YAML] --> C
    R[Butler Registry] --> C

    C --> Q[QuantumGraph]
    Q --> E[Pipeline executor]

    D[Butler Datastore] --> E

    E --> S[Scientific processing]
    E --> V[Diagnostic visualization]

    S --> O[Butler output collection]
    V --> O
    E -->|Metadata and logs| O

    classDef definition fill:#DFEAF6,stroke:#8CAACB,color:#305C87
    classDef execution fill:#F4E8D5,stroke:#C4A16C,color:#805C30
    classDef data fill:#DFEEE5,stroke:#84B19E,color:#28634F

    class A,B definition
    class C,Q,E,S,V execution
    class R,D,O data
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

Place raw KCWI FITS files in `data/raw/`.

Initialize a Butler repository and ingest the data:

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

# Example exposure ID from the test dataset.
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
├── docs/             # Scientific processing documentation
│   ├── overscan.md
│   └── images/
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

Parallel and distributed execution, cloud-backed storage,
and automatic calibration selection remain to be demonstrated.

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
