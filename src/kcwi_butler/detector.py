
"""KCWI detector calibration algorithms."""

import numpy as np


def raw_section_to_slices(section):
    """Convert a raw FITS section to ascending NumPy slices."""

    x_section, y_section = section.strip("[]").split(",")

    def axis_slice(axis):
        values = [int(v) for v in axis.split(":")]
        start, end = values[:2]

        if len(values) == 3 and abs(values[2]) != 1:
            raise ValueError(f"Unsupported stride: {axis}")

        return slice(min(start, end) - 1, max(start, end))

    return axis_slice(y_section), axis_slice(x_section)


def get_amplifier_ids(header):
    """Identify active amplifier indices."""

    return sorted(
        int(key[4:])
        for key in header
        if key.startswith("DSEC") and key[4:].isdigit()
    )


def subtract_overscan_and_trim(image, header, buffer=5):
    """Subtract amplifier overscan and assemble active pixels.

    This initial implementation supports two amplifiers
    arranged horizontally in the raw detector array.

    Returns
    -------
    corrected : numpy.ndarray
        Overscan-corrected and trimmed image.
    offsets : dict
        Measured overscan offsets in ADU.
    """

    image = np.asarray(image, dtype=np.float64)
    amp_ids = get_amplifier_ids(header)

    if len(amp_ids) != 2:
        raise NotImplementedError(
            "Initial implementation supports two amplifiers."
        )

    if buffer < 0:
        raise ValueError("Buffer must be nonnegative.")

    regions = []
    offsets = {}

    for amp in amp_ids:

        data_slice = raw_section_to_slices(
            header[f"DSEC{amp}"]
        )

        bias_slice = raw_section_to_slices(
            header[f"BSEC{amp}"]
        )

        active = image[data_slice]
        overscan = image[bias_slice]

        if overscan.shape[1] <= 2 * buffer:
            raise ValueError(
                f"Insufficient overscan columns for amp {amp}"
            )

        if buffer > 0:
            overscan = overscan[:, buffer:-buffer]

        offset = float(np.nanmedian(overscan))

        if not np.isfinite(offset):
            raise ValueError(
                f"Invalid overscan offset for amp {amp}"
            )

        corrected = active - offset

        regions.append((data_slice, corrected))
        offsets[amp] = offset

    # Assemble amplifiers from left to right.
    regions.sort(key=lambda region: region[0][1].start)

    if regions[0][0][0] != regions[1][0][0]:
        raise NotImplementedError(
            "Amplifiers must cover the same raw image rows."
        )

    corrected = np.concatenate(
        [region[1] for region in regions],
        axis=1,
    )

    return corrected, offsets
