
# Overscan Subtraction and Detector Trimming

[Back to project overview](../README.md)

## Physical Motivation

CCD readout introduces an electronic bias offset to the
recorded pixel values. This offset can vary between
amplifiers and individual exposures.

Overscan pixels are generated during detector readout
without collecting photoelectrons, providing an independent
measurement of the electronic offset in each exposure.

Overscan subtraction is therefore performed as an initial
detector calibration step, before master bias generation,
bias subtraction, and subsequent calibrations. It removes
exposure-dependent electronic offsets, while master bias
subtraction accounts for residual repeatable spatial bias
structure.

## Detector Geometry

Each KCWI camera supports multiple amplifier readout
configurations. In the two-amplifier configurations
considered here, the raw image contains two active
image regions and their associated overscan regions.

![Schematic of overscan subtraction and detector trimming](images/overscan_schematic.png)

*Schematic illustration of a two-amplifier detector image
before and after overscan subtraction and trimming
(not to scale).*

The active image regions (`DSECn`) and overscan regions
(`BSECn`) are identified from the FITS headers, allowing
the same algorithm to accommodate different detector
geometries.

## Algorithm

For each amplifier:

1. Extract the active image and overscan regions.
2. Exclude overscan edge columns affected by systematic
   readout structures.
3. Estimate the electronic offset using the median of
   the retained overscan pixels.
4. Subtract the estimated offset from the active image.
5. Assemble the corrected amplifier regions into a
   trimmed image.

Camera-specific overscan buffers are configurable through
the pipeline YAML file.

## Diagnostic Results

The task was successfully executed on all bias exposures
from one night of KCWI observations, including both
blue and red cameras.

The following diagnostic figures were automatically
generated during pipeline execution and retrieved
from the Butler Datastore.

### KCWI Blue Channel

![KCWI blue overscan diagnostic](images/overscan_blue.png)

The raw blue detector image exhibits a substantial
electronic offset difference between its two amplifiers.
Amplifier-specific overscan subtraction removes the
dominant discontinuity.

The overscan column profiles reveal systematic structures
near the edges, motivating their exclusion from the
offset estimation.

### KCWI Red Channel

![KCWI red overscan diagnostic](images/overscan_red.png)

The red detector exhibits a smaller difference between
amplifier offsets, but anomalous overscan edge columns
are also present.

Both cameras are processed using the same algorithm,
with camera-specific detector geometry and configuration.

## Quality Assurance

Each diagnostic figure provides four complementary checks:

| Panel | What to check |
| --- | --- |
| Raw image | Amplifier discontinuities and correct identification of overscan regions |
| Corrected image | Removal of dominant amplifier offsets and correct detector trimming |
| Overscan column profiles | Edge artifacts and stability across retained overscan columns |
| Overscan row profiles | Row-dependent variations and residual structures not captured by a scalar offset |

Shaded regions indicate overscan columns excluded from
the offset estimation.

Systematic trends in the residual profiles may indicate
that a scalar overscan correction is insufficient.

The raw and corrected images use independent display
stretches; visual inspection alone does not establish
numerical accuracy.

## Implementation and Limitations

- [Scientific algorithm](../src/kcwi_butler/detector.py)
- [Diagnostic visualization](../src/kcwi_butler/diagnostics.py)
- [PipelineTask](../src/kcwi_butler/tasks/overscan.py)
- [Pipeline configuration](../pipelines/overscan.yaml)

The current implementation supports two horizontally
arranged amplifiers, scalar overscan offsets, and simplified
detector assembly in raw-image order.

Full physical detector orientation, four-amplifier
configurations, and numerical validation against the
official KCWI DRP remain to be addressed.

[Back to project overview](../README.md)
