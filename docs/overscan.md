
# Overscan Subtraction and Detector Trimming

[Back to project overview](../README.md)

## Algorithm

Overscan subtraction removes amplifier-dependent electronic
offsets from raw CCD images. Detector trimming removes
overscan and other inactive regions.

For each amplifier:

1. Extract the active image (`DSECn`) and overscan (`BSECn`)
   regions from the FITS header.
2. Exclude overscan edge columns using a configurable buffer.
3. Estimate the electronic offset using the median of the
   retained overscan pixels.
4. Subtract the offset from the active image.
5. Assemble the corrected amplifier regions into a trimmed image.

The same algorithm is applied to both KCWI cameras, with
detector geometry determined from FITS metadata and
camera-specific overscan buffers defined in the task configuration.

## Implementation

| Module | Responsibility |
| --- | --- |
| [`detector.py`](../src/kcwi_butler/detector.py) | Scientific algorithm |
| [`diagnostics.py`](../src/kcwi_butler/diagnostics.py) | Diagnostic visualization |
| [`overscan.py`](../src/kcwi_butler/tasks/overscan.py) | PipelineTask implementation |
| [`overscan.yaml`](../pipelines/overscan.yaml) | Pipeline definition and configuration |

```mermaid
flowchart TD
    A["raw<br/>KCWIRawFITS"] --> B

    subgraph Task[OverscanTask]
        B[Extract amplifier regions]
        C[Estimate overscan offsets]
        D[Subtract offsets and trim]
        E[Generate diagnostics]

        B --> C --> D --> E
    end

    D --> F["overscan_corrected<br/>KCWIProcessedFITS"]
    E --> G["overscan_diagnostic<br/>Plot"]

    F --> H[Butler output collection]
    G --> H

    classDef data fill:#DFEAF6,stroke:#8CAACB,color:#305C87
    classDef task fill:#F4E8D5,stroke:#C4A16C,color:#805C30
    classDef output fill:#DFEEE5,stroke:#84B19E,color:#28634F

    class A data
    class B,C,D,E task
    class F,G,H output
```

The task operates on the `instrument` and `exposure`
dimensions, producing a corrected FITS image and a
diagnostic figure per exposure. Butler manages both
products, together with task configurations, metadata,
and execution logs.

## Diagnostic Results

The task was successfully executed on all bias exposures
from one night of KCWI observations, including both
blue and red cameras.

The following figures were generated during pipeline
execution and retrieved directly from Butler.

Each figure shows the raw image, corrected and trimmed
image, residual overscan column profiles, and residual
row profiles. Shaded regions indicate excluded overscan
edge columns.

### KCWI Blue Channel

![KCWI blue overscan diagnostic](images/overscan_blue.png)

Amplifier-specific overscan subtraction removes the dominant
electronic offset discontinuity. Systematic structures near
the overscan edges motivate the exclusion of edge columns
from the offset estimation.

### KCWI Red Channel

![KCWI red overscan diagnostic](images/overscan_red.png)

The red detector exhibits smaller amplifier-dependent offsets
but also shows anomalous overscan edge columns.

Both cameras are processed using the same PipelineTask,
with camera-specific configuration parameters.

## Current Limitations

The current implementation supports two horizontally arranged
amplifiers, scalar overscan offsets, and simplified detector
assembly in raw-image order.

Full detector orientation, four-amplifier configurations,
and numerical validation against the official KCWI DRP
remain to be addressed.

The diagnostic figures provide qualitative validation;
the raw and corrected images use independent display stretches.

[Back to project overview](../README.md)
