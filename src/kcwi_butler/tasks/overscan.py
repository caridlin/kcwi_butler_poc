
"""Rubin PipelineTask for KCWI overscan correction."""

from astropy.io import fits

from lsst.pex.config import Field
from lsst.pipe.base import (
    PipelineTask,
    PipelineTaskConfig,
    PipelineTaskConnections,
    Struct,
)
from lsst.pipe.base import connectionTypes as cT

from kcwi_butler.detector import subtract_overscan_and_trim
from kcwi_butler.diagnostics import plot_overscan_diagnostic


class OverscanConnections(
    PipelineTaskConnections,
    dimensions=("instrument", "exposure"),
):
    """Declare input and output dataset dependencies."""

    raw = cT.Input(
        name="raw",
        storageClass="KCWIRawFITS",
        dimensions=("instrument", "exposure"),
        doc="Original KCWI raw FITS exposure.",
    )

    corrected = cT.Output(
        name="overscan_corrected",
        storageClass="KCWIProcessedFITS",
        dimensions=("instrument", "exposure"),
        doc="Overscan-corrected and trimmed KCWI exposure.",
    )

    diagnostic = cT.Output(
        name="overscan_diagnostic",
        storageClass="Plot",
        dimensions=("instrument", "exposure"),
        doc="Overscan correction diagnostic figure.",
    )


class OverscanConfig(
    PipelineTaskConfig,
    pipelineConnections=OverscanConnections,
):
    """Configuration parameters for overscan correction."""

    blueBuffer = Field(
        dtype=int,
        default=20,
        doc="Number of overscan edge columns excluded for blue.",
    )

    redBuffer = Field(
        dtype=int,
        default=5,
        doc="Number of overscan edge columns excluded for red.",
    )


class OverscanTask(PipelineTask):
    """Subtract overscan, trim a KCWI exposure, and generate diagnostics."""

    ConfigClass = OverscanConfig
    _DefaultName = "overscan"

    def run(self, raw):
        """Process a single raw KCWI exposure.

        Parameters
        ----------
        raw : astropy.io.fits.HDUList
            Original KCWI raw FITS exposure.

        Returns
        -------
        result : lsst.pipe.base.Struct
            corrected : astropy.io.fits.HDUList
                Overscan-corrected and trimmed image.
            diagnostic : matplotlib.figure.Figure
                Overscan correction diagnostic figure.
        """

        image = raw[0].data
        header = raw[0].header

        camera = header["CAMERA"].strip().upper()

        # --------------------------------------------------
        # Select camera-specific configuration
        # --------------------------------------------------

        if camera == "BLUE":
            buffer = self.config.blueBuffer

        elif camera == "RED":
            buffer = self.config.redBuffer

        else:
            raise ValueError(f"Unknown camera: {camera}")

        self.log.info(
            "Processing %s exposure %s",
            camera,
            header["OFNAME"],
        )

        # --------------------------------------------------
        # Overscan subtraction and trimming
        # --------------------------------------------------

        corrected, offsets = subtract_overscan_and_trim(
            image,
            header,
            buffer=buffer,
        )

        for amp, offset in offsets.items():
            self.log.info(
                "Amplifier %d overscan: %.3f ADU",
                amp,
                offset,
            )

        self.log.info(
            "Image shape: %s -> %s",
            image.shape,
            corrected.shape,
        )

        # --------------------------------------------------
        # Construct processed FITS header
        # --------------------------------------------------

        # Preserve selected observational metadata.
        # Do not propagate obsolete raw detector geometry.

        output_header = fits.Header()

        for key in [
            "INSTRUME",
            "CAMERA",
            "OFNAME",
            "FRAMENO",
            "OBJECT",
            "TARGNAME",
            "IMTYPE",
            "GROUPID",
            "DATE-BEG",
            "DATE-END",
            "XPOSURE",
            "TELAPSE",
            "BINNING",
            "AMPMODE",
            "STATEID",
        ]:
            if key in header:
                output_header[key] = (
                    header[key],
                    header.comments[key],
                )

        output_header["BUNIT"] = (
            "ADU",
            "Pixel data unit",
        )

        output_header["OSCAN"] = (
            True,
            "Overscan subtraction performed",
        )

        output_header["TRIMMED"] = (
            True,
            "Overscan regions removed",
        )

        output_header["OSCANBUF"] = (
            buffer,
            "Excluded overscan columns per edge",
        )

        for amp, offset in offsets.items():
            output_header[f"OSCAN{amp}"] = (
                offset,
                "Subtracted overscan offset in ADU",
            )

        output_header.add_history(
            "Overscan subtraction using KCWI Butler POC."
        )

        # --------------------------------------------------
        # Construct scientific output dataset
        # --------------------------------------------------

        output = fits.HDUList([
            fits.PrimaryHDU(
                data=corrected,
                header=output_header,
            )
        ])

        # --------------------------------------------------
        # Generate diagnostic output dataset
        # --------------------------------------------------

        self.log.info(
            "Generating overscan diagnostic figure."
        )

        diagnostic = plot_overscan_diagnostic(
            image=image,
            corrected=corrected,
            header=header,
            offsets=offsets,
            buffer=buffer,
        )

        # --------------------------------------------------
        # Return both datasets to Rubin middleware
        # --------------------------------------------------

        return Struct(
            corrected=output,
            diagnostic=diagnostic,
        )
