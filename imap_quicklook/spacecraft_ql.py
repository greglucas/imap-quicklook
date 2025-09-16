"""Quicklook plots for spacecraft quaternions."""
# TODO: Making a plot of all the quaternions every day needs many pixels to represent
#       each data point (86400 s/day * 10 samples/s) = 8640000 points/day
#       This is a lot of data to plot, and the quaternions are not expected to change
#       Figure out what is desired, maybe a downsampling, anomaly report, or one
#       file per hour where it is more reasonable to show the rotations?

import xarray as xr
from matplotlib.figure import Figure


def plot_quaternions_over_time(ds: xr.Dataset) -> Figure:
    """
    Create a figure with the quaternions plotted over time.

    Parameters
    ----------
    ds : xarray.Dataset
        Dataset containing the quaternions (l1b).

    Returns
    -------
    Figure
        Figure containing the quaternions plotted over time.
    """
    fig = Figure(figsize=(12, 10), dpi=200, layout="constrained")
    axes = fig.subplots(
        4,
        1,
        sharex=True,
        sharey=True,
    )
    fig.suptitle("Spacecraft quaternions over time")
    for i, label in enumerate(ds.data_vars):
        axes[i].plot(ds["epoch"], ds[label], c="k", lw=0.5)
        axes[i].set_ylabel(label)
    axes[-1].set_xlabel("time")
    axes[-1].set_ylim(-1, 1)
    return fig


def plot_quaternions_grid(ds: xr.Dataset) -> Figure:
    """
    Plot quaternions against one another in a 4x4 grid.

    Parameters
    ----------
    ds : xarray.Dataset
        Dataset containing the quaternions (l1b).

    Returns
    -------
    Figure
        Figure containing the quaternions plotted over time.
    """
    fig = Figure(figsize=(12, 10), dpi=200, layout="constrained")
    axes = fig.subplots(
        4,
        4,
        sharex=True,
        sharey=True,
    )
    axes[0, 0].set(xlim=(-1, 1), ylim=(-1, 1))
    labels = ds.data_vars
    for i, label_i in enumerate(labels):
        for j, label_j in enumerate(labels):
            scat = axes[i, j].scatter(ds[label_i], ds[label_j], c=ds["epoch"], s=1)
            axes[i, j].set_aspect(1)
            if i == 0 and j == 0:
                fig.colorbar(scat, ax=axes[:, 3], label="time", orientation="vertical")
            if i == 0:
                axes[i, j].set_title(label_j)
            if j == 0:
                axes[i, j].set_ylabel(label_i)
    fig.suptitle("Quaternion Grid")
    return fig
