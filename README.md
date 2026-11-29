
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

## Initial Scope

- [x] Butler repository initialization
- [x] Custom KCWI dimension model
- [x] Metadata translation and registration
- [x] Installable Python package and command-line tools
- [x] Custom FITS storage class and formatter
- [x] Single-file ingestion and integrity validation
- [ ] Batch raw FITS ingestion
- [ ] Overscan subtraction and trimming
- [ ] Master bias generation
- [ ] Calibration registration and selection
- [ ] Bias subtraction
- [ ] Pipeline execution and validation against the KCWI DRP

## Related Projects

- [KCWI DRP](https://github.com/Keck-DataReductionPipelines/KCWI_DRP)
- [KeckDRPFramework](https://github.com/Keck-DataReductionPipelines/KeckDRPFramework)
- [Rubin Data Butler](https://github.com/lsst/daf_butler)
- [Rubin Pipeline Framework](https://github.com/lsst/pipe_base)
- [SPHEREx Butler POC](https://github.com/Caltech-IPAC/spherex_butler_poc)

## References

- [Jenness et al. (2022), The Vera C. Rubin Observatory Data Butler and Pipeline Execution System](https://doi.org/10.1117/12.2629569)
- [KCWI DRP Documentation](https://kcwi-drp.readthedocs.io/en/1.2.0/)
- [Rubin Science Pipelines Documentation](https://pipelines.lsst.io/)

## Disclaimer

This is an independent experimental project, not an official
KCWI data reduction pipeline. Existing KCWI algorithms and
software are credited to their original developers.
