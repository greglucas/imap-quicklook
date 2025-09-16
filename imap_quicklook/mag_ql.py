"""Quicklook plots for magnetometer data."""

import matplotlib.dates as mdates
import numpy as np
import xarray as xr
from matplotlib.figure import Figure


def plot_magnetic_field_over_time(ds: xr.Dataset, title=None) -> Figure:
    """
    Create a figure with the magnetic field components plotted over time.

    Parameters
    ----------
    ds : xarray.Dataset
        Dataset containing the magnetic field data.
    title : str, optional
        Title for the plot.

    Returns
    -------
    Figure
        Figure containing the magnetic field components plotted over time.
    """
    fig = Figure(figsize=(12, 10), dpi=200, layout="constrained")
    axes = fig.subplots(
        3,
        1,
        sharex=True,
        sharey=True,
    )
    # Make the plot symmetric about zero for better visualization
    max_y = np.abs(ds["vectors"].isel(direction=slice(0, 3))).max().item()
    # 5% padding on the maximum value
    max_y *= 1.05
    # Set the symmetric y-limits, because we are shared, we only need to set it on one
    axes[0].set_ylim(-max_y, max_y)

    if title is not None:
        fig.suptitle(title)
    for i in range(3):
        axes[i].plot(ds["epoch"], ds["vectors"].isel(direction=i), c="k", lw=0.5)
        axes[i].set_ylabel(f"Component {i} (nT)")

    axes[-1].set_xlabel("time (UTC)")
    axes[-1].xaxis.set_major_formatter(
        mdates.ConciseDateFormatter(axes[-1].xaxis.get_major_locator())
    )
    return fig
