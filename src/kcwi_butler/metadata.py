
"""Metadata translation utilities for KCWI raw FITS files."""

from pathlib import Path


# Numerical amplifier mode identifiers for the red detector.
RED_AMP_MODES = {
    "L2U2L1U1": 0,
    "L2U2": 1,
    "L1U1": 2,
    "L2L1": 3,
    "U2U1": 4,
    "L2": 5,
    "U2": 6,
    "L1": 7,
    "U1": 8,
}


def get_ccdcfg(header):
    """Return the KCWI detector configuration identifier.

    For blue exposures, read CCDCFG directly from the FITS header.

    For red exposures without CCDCFG, construct the identifier
    using the detector readout parameters.

    The configuration format is XYSGGAA:
        XY: CCD binning
        S:  readout speed
        GG: gain multiplier
        AA: amplifier mode identifier
    """

    camera = header["CAMERA"].strip().upper()

    if "CCDCFG" in header:
        return str(header["CCDCFG"]).strip()

    if camera == "RED":
        binning = "".join(header["CCDSUM"].split())
        ccdmode = int(header["CDSSPEED"])
        gainmul = 1
        ampnum = RED_AMP_MODES[header["AMPMODE"].strip()]

        return f"{binning}{ccdmode:01d}{gainmul:02d}{ampnum:02d}"

    raise ValueError(f"Missing CCDCFG for {camera}")


def translate_metadata(header):
    """Translate a KCWI FITS header into standardized metadata.

    Parameters
    ----------
    header : astropy.io.fits.Header
        Primary FITS header of a raw KCWI exposure.

    Returns
    -------
    dict
        Standardized exposure and instrument metadata.
    """

    camera = header["CAMERA"].strip().upper()

    # Detector identifiers used in our Butler repository.
    detector = {"BLUE": 0, "RED": 1}[camera]

    # Original observation identifier and frame number.
    obs_id = Path(header["OFNAME"].strip()).stem
    frame_no = int(header["FRAMENO"])

    # Observing-night date encoded in the original filename.
    day_obs = int("20" + obs_id[2:8])

    # Unique exposure identifier across both cameras.
    # Format: YYYYMMDD + detector ID + five-digit frame number.
    exposure_id = int(
        f"{day_obs:08d}{detector:01d}{frame_no:05d}"
    )

    return {
        # Dataset identification
        "instrument": header["INSTRUME"].strip(),
        "detector": detector,
        "camera": camera,
        "exposure": exposure_id,
        "obs_id": obs_id,
        "day_obs": day_obs,
        "frame_no": frame_no,
        "group": header["GROUPID"].strip(),

        # Observation metadata
        "observation_type": header["IMTYPE"].strip().lower(),
        "exposure_time": float(header["XPOSURE"]),
        "dark_time": float(header["TELAPSE"]),
        "date_begin": header["DATE-BEG"],
        "date_end": header["DATE-END"],
        "science_program": header["PROGNAME"].strip(),
        "target_name": header["TARGNAME"].strip(),

        # Detector configuration
        "ccdcfg": get_ccdcfg(header),
        "binning": header["BINNING"].strip(),
        "ampmode": header["AMPMODE"].strip(),

        # Instrument observing state
        "state_id": header["STATEID"].strip(),
    }
