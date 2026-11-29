
"""FITS formatters for KCWI Butler datasets."""

from io import BytesIO

from astropy.io import fits
from lsst.daf.butler import FormatterV2


class KCWIRawFormatter(FormatterV2):
    """Read an original KCWI raw FITS exposure."""

    default_extension = ".fits"
    supported_extensions = frozenset({".fits"})

    can_read_from_local_file = True

    def read_from_local_file(
        self,
        path,
        component=None,
        expected_size=-1,
    ):
        """Read a complete FITS file into memory."""

        with open(path, "rb") as f:
            buffer = BytesIO(f.read())

        return fits.open(
            buffer,
            memmap=False,
            lazy_load_hdus=False,
        )


class KCWIProcessedFormatter(KCWIRawFormatter):
    """Read and write processed KCWI FITS datasets."""

    def to_bytes(self, in_memory_dataset):
        """Serialize an HDUList to FITS bytes."""

        with BytesIO() as buffer:
            in_memory_dataset.writeto(
                buffer,
                checksum=True,
            )

            return buffer.getvalue()
