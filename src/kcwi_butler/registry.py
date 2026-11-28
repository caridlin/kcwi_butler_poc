
"""KCWI Butler dimension registration utilities."""

from astropy.time import Time
from lsst.daf.butler import Timespan

from .metadata import translate_metadata


DETECTORS = {
    0: "BLUE",
    1: "RED",
}


def register_instrument(registry):
    """Register KCWI and its two detectors."""

    registry.syncDimensionData(
        "instrument",
        {
            "name": "KCWI",
        },
    )

    for detector_id, name in DETECTORS.items():
        registry.syncDimensionData(
            "detector",
            {
                "instrument": "KCWI",
                "id": detector_id,
                "full_name": name,
                "purpose": "SCIENCE",
            },
        )


def make_exposure_record(header):
    """Construct a Butler exposure record from a KCWI header."""

    metadata = translate_metadata(header)

    camera = metadata["camera"]
    obs_type = metadata["observation_type"]

    # Physical filter and spectral channel.
    if camera == "BLUE":
        physical_filter = header["BFILTNAM"].strip()
        band = "blue"

    elif camera == "RED":
        physical_filter = "RED_UNSPECIFIED"
        band = "red"

    else:
        raise ValueError(f"Unknown camera: {camera}")

    # Observation timestamps.
    begin = Time(metadata["date_begin"], scale="utc")
    end = Time(metadata["date_end"], scale="utc")

    # Construct the Butler exposure record.
    record = {
        "instrument": metadata["instrument"],
        "id": metadata["exposure"],
        "detector": metadata["detector"],
        "ccdcfg": metadata["ccdcfg"],

        "obs_id": metadata["obs_id"],
        "day_obs": metadata["day_obs"],
        "group": metadata["group"],
        "physical_filter": physical_filter,

        "observation_type": obs_type,
        "exposure_time": metadata["exposure_time"],
        "dark_time": metadata["dark_time"],

        "target_name": metadata["target_name"],
        "science_program": metadata["science_program"],

        "has_simulated": False,
        "can_see_sky": obs_type in ("object", "twiflat"),

        "timespan": Timespan(
            begin=begin,
            end=end,
        ),
    }

    return record, band


def register_exposure(registry, header):
    """Register an exposure and its dimension dependencies."""

    record, band = make_exposure_record(header)

    instrument = record["instrument"]

    # Register the detector configuration.
    registry.syncDimensionData(
        "ccdcfg",
        {
            "instrument": instrument,
            "detector": record["detector"],
            "name": record["ccdcfg"],
        },
    )

    # Register the observing day.
    registry.syncDimensionData(
        "day_obs",
        {
            "instrument": instrument,
            "id": record["day_obs"],
        },
    )

    # Register the observation group.
    registry.syncDimensionData(
        "group",
        {
            "instrument": instrument,
            "name": record["group"],
        },
    )

    # Register the physical filter.
    registry.syncDimensionData(
        "physical_filter",
        {
            "instrument": instrument,
            "name": record["physical_filter"],
            "band": band,
        },
    )

    # Register the exposure itself.
    registry.syncDimensionData(
        "exposure",
        record,
    )

    return record["id"]
