"""Diagnostic visualization for KCWI detector calibration."""

import numpy as np

from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.patches import Rectangle

from kcwi_butler.detector import (
    raw_section_to_slices,
    get_amplifier_ids,
)


def plot_overscan_diagnostic(
    image,
    corrected,
    header,
    offsets,
    buffer,
):
    """Generate an overscan correction diagnostic figure."""

    fig = Figure(
        figsize=(14, 10),
        dpi=140,
        layout="constrained",
    )

    FigureCanvasAgg(fig)

    axes = fig.subplots(2, 2)

    camera = header["CAMERA"]
    filename = header["OFNAME"]

    amp_ids = get_amplifier_ids(header)

    fig.suptitle(
        f"KCWI {camera} — Overscan Correction\n"
        f"{filename}",
        fontsize=16,
        fontweight="bold",
    )

    # --------------------------------------------------
    # Raw and corrected detector images
    # --------------------------------------------------

    for ax, data, title in [
        (axes[0, 0], image, "Raw detector image"),
        (axes[0, 1], corrected, "Overscan corrected and trimmed"),
    ]:

        vmin, vmax = np.nanpercentile(data, [1, 99])

        if vmin == vmax:
            vmin -= 0.5
            vmax += 0.5

        im = ax.imshow(
            data,
            origin="lower",
            cmap="gray",
            vmin=vmin,
            vmax=vmax,
            interpolation="nearest",
        )

        ax.set_title(f"{title}\nShape: {data.shape}")
        ax.set_xlabel("X pixel")
        ax.set_ylabel("Y pixel")

        fig.colorbar(
            im,
            ax=ax,
            label="ADU",
        )

    # --------------------------------------------------
    # Outline overscan regions on the raw detector
    # --------------------------------------------------

    ax_raw = axes[0, 0]

    for index, amp in enumerate(amp_ids):

        ys, xs = raw_section_to_slices(
            header[f"BSEC{amp}"]
        )

        width = xs.stop - xs.start
        height = ys.stop - ys.start

        rectangle = Rectangle(
            (xs.start - 0.5, ys.start - 0.5),
            width,
            height,
            linewidth=1.5,
            edgecolor=f"C{index}",
            facecolor="none",
            linestyle="--",
            label=f"Amp {amp} overscan",
        )

        ax_raw.add_patch(rectangle)

    ax_raw.legend(
        loc="upper right",
        fontsize=9,
    )

    # --------------------------------------------------
    # Amplifier-specific overscan profiles
    # --------------------------------------------------

    ax_col = axes[1, 0]
    ax_row = axes[1, 1]

    shaded_regions = set()

    for index, amp in enumerate(amp_ids):

        color = f"C{index}"

        overscan = image[
            raw_section_to_slices(header[f"BSEC{amp}"])
        ]

        ncols = overscan.shape[1]

        if buffer > 0:
            buffered = overscan[:, buffer:-buffer]
        else:
            buffered = overscan

        column_median = np.nanmedian(
            overscan,
            axis=0,
        )

        row_median = np.nanmedian(
            buffered,
            axis=1,
        )

        offset = offsets[amp]

        # ----------------------------------------------
        # Residual column profile
        # Include all columns to show edge structures.
        # ----------------------------------------------

        ax_col.plot(
            column_median - offset,
            color=color,
            marker=".",
            markersize=3,
            linewidth=1,
            label=f"Amp {amp}: {offset:.2f} ADU",
        )

        # Highlight excluded edge columns.
        # Avoid shading identical regions multiple times.

        if buffer > 0:

            regions = [
                (-0.5, buffer - 0.5),
                (ncols - buffer - 0.5, ncols - 0.5),
            ]

            for left, right in regions:

                if (left, right) not in shaded_regions:

                    ax_col.axvspan(
                        left,
                        right,
                        color="gray",
                        alpha=0.18,
                        label=(
                            "Excluded columns"
                            if not shaded_regions
                            else "_nolegend_"
                        ),
                    )

                    shaded_regions.add((left, right))

        # ----------------------------------------------
        # Residual row profile
        # Use only the retained overscan columns.
        # ----------------------------------------------

        ax_row.plot(
            row_median - offset,
            color=color,
            linewidth=0.6,
            alpha=0.8,
            label=f"Amp {amp}: {offset:.2f} ADU",
        )

    # --------------------------------------------------
    # Format residual column profiles
    # --------------------------------------------------

    ax_col.axhline(
        0,
        color="black",
        linestyle="--",
        linewidth=1,
        label="Subtracted level",
    )

    ax_col.set_title(
        f"Residual overscan column profiles\n"
        f"Buffer: {buffer} columns per edge"
    )

    ax_col.set_xlabel("Overscan column index")
    ax_col.set_ylabel("Residual (ADU)")

    ax_col.legend(
        fontsize=9,
        loc="best",
    )

    ax_col.grid(
        alpha=0.15,
    )

    # --------------------------------------------------
    # Format residual row profiles
    # --------------------------------------------------

    ax_row.axhline(
        0,
        color="black",
        linestyle="--",
        linewidth=1,
    )

    ax_row.set_title(
        "Residual overscan row profiles\n"
        "Using retained overscan columns"
    )

    ax_row.set_xlabel("Overscan row index")
    ax_row.set_ylabel("Residual (ADU)")

    ax_row.legend(
        fontsize=9,
        loc="best",
    )

    ax_row.grid(
        alpha=0.15,
    )

    return fig
