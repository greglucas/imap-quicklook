"""Quicklook data loader and visualization tools."""

import sys
from collections.abc import Callable
from pathlib import Path

import imap_data_access
import xarray as xr
from cdflib.xarray import cdf_to_xarray
from matplotlib.figure import Figure

from imap_quicklook import mag_ql, spacecraft_ql


def new_path_with_descriptor(
    science_file: imap_data_access.ScienceFilePath,
    extra_descriptor: str | None = None,
) -> Path:
    """Create a new quicklook path with optionally a different descriptor.

    Parameters
    ----------
    science_file : imap_data_access.ScienceFilePath
        The science file path object.
    extra_descriptor : str | None
        The extra descriptor to use in the quicklook file path.

    Returns
    -------
    Path
        The path where the quicklook file should be saved.
    """
    descriptor = science_file.descriptor
    if extra_descriptor is not None:
        descriptor = f"{descriptor}-{extra_descriptor}"

    # We want all attributes to be the same as the science file except potentially
    # the descriptor which can be changed.
    save_file = imap_data_access.QuicklookFilePath.generate_from_inputs(
        instrument=science_file.instrument,
        data_level=science_file.data_level,
        descriptor=descriptor,
        start_time=science_file.start_date,
        repointing=science_file.repointing,
        version=science_file.version,
        extension="png",
    )
    save_path = save_file.construct_path()
    # Make the parents so that we can save to this location
    save_path.parent.mkdir(parents=True, exist_ok=True)
    return save_path


def save_figure(
    fig: Figure,
    science_file: imap_data_access.ScienceFilePath,
    extra_descriptor: str | None = None,
    upload: bool = False,
) -> None:
    """Save a figure to a quicklook path with optionally a different descriptor.

    Parameters
    ----------
    fig : Figure
        The figure to save.
    science_file : imap_data_access.ScienceFilePath
        The science file path object.
    extra_descriptor : str | None
        The extra descriptor to use in the quicklook file path.
    upload : bool
        Whether to upload the quicklook file to S3 after saving.
    """
    save_file = new_path_with_descriptor(
        science_file, extra_descriptor=extra_descriptor
    )
    fig.savefig(save_file)
    if upload:
        imap_data_access.upload(save_file)


def save_figures(
    figures_and_descriptors: list[tuple[Figure, str]],
    science_file: imap_data_access.ScienceFilePath,
    upload: bool = False,
) -> None:
    """Save multiple figures with their descriptors.

    Parameters
    ----------
    figures_and_descriptors : list[tuple[Figure, str]]
        List of tuples containing figures and their descriptors.
    science_file : imap_data_access.ScienceFilePath
        The science file path object.
    upload : bool
        Whether to upload the quicklook files to S3 after saving.
    """
    for fig, extra_descriptor in figures_and_descriptors:
        save_file = new_path_with_descriptor(
            science_file, extra_descriptor=extra_descriptor
        )
        fig.savefig(save_file)
        if upload:
            imap_data_access.upload(save_file)


# ===== QUICKLOOK FUNCTIONS =====


def get_quicklook_function(
    instrument: str, data_level: str, descriptor: str
) -> Callable[[xr.Dataset], list[tuple[Figure, str]]] | None:
    """Get the appropriate quicklook function using match/case.

    Parameters
    ----------
    instrument : str
        The instrument name.
    data_level : str
        The data level.
    descriptor : str
        The data descriptor.

    Returns
    -------
    Callable[[xr.Dataset], list[tuple[Figure, str]]] | None
        The quicklook function if found, None otherwise.
    """
    match (instrument, data_level, descriptor):
        # MAG instrument
        case ("mag", "l1a", _):
            return mag_l1a_quicklook
        case ("mag", "l1d", _):
            return mag_l1d_quicklook
        case ("spacecraft", "l1b", "quaternions"):
            return spacecraft_quicklook

        # Add new instruments here
        case _:
            return None


def mag_l1a_quicklook(ds: xr.Dataset) -> list[tuple[Figure, str]]:
    """Create quicklook for MAG L1A data.

    Parameters
    ----------
    ds : xr.Dataset
        The MAG L1A dataset.

    Returns
    -------
    list[tuple[Figure, str]]
        List of tuples containing figures and their descriptors.
    """
    fig = mag_ql.plot_magnetic_field_over_time(
        ds, title="Magnetic field components over time in the sensor frame"
    )
    return [(fig, None)]


def mag_l1d_quicklook(ds: xr.Dataset) -> list[tuple[Figure, str]]:
    """Create quicklook for MAG L1D data.

    Parameters
    ----------
    ds : xr.Dataset
        The MAG L1D dataset.

    Returns
    -------
    list[tuple[Figure, str]]
        List of tuples containing figures and their descriptors.
    """
    # NOTE: The coordinate name is "record0" in the CDF file
    epoch_coord = ds["epoch"]
    ds = ds.drop_vars("epoch")
    ds = ds.rename_dims({"record0": "epoch", "dim0": "direction"})
    ds = ds.assign_coords({"epoch": epoch_coord})
    fig = mag_ql.plot_magnetic_field_over_time(
        ds, title="Magnetic field components over time in HAE coordinates"
    )
    return [(fig, None)]


def spacecraft_quicklook(ds: xr.Dataset) -> list[tuple[Figure, str]]:
    """Create quicklook for spacecraft data.

    Parameters
    ----------
    ds : xr.Dataset
        The spacecraft dataset.

    Returns
    -------
    list[tuple[Figure, str]]
        List of tuples containing figures and their descriptors.
    """
    # Downsample to 1 Hz to reduce the number of points plotted
    # and make the plot more readable.
    ds = ds.isel(epoch=slice(0, None, 10))

    fig1 = spacecraft_ql.plot_quaternions_over_time(ds)
    fig2 = spacecraft_ql.plot_quaternions_grid(ds)

    return [(fig1, "timeseries"), (fig2, "grid")]


# ===== FILE HANDLING =====


def create_quicklook_data(filepath: str | Path) -> xr.Dataset:
    """Load a science CDF file and create quicklook plots if applicable.

    Parameters
    ----------
    filepath : str | Path
        Path to the CDF file to process.

    Returns
    -------
    xr.Dataset
        The loaded dataset.
    """
    science_file = imap_data_access.ScienceFilePath(filename=filepath)

    # NOTE: change the epoch coordinate to datetime64[ns] for easier plotting
    #       This means we don't care about leap seconds for quicklooks which
    #       would require SPICE and make things more complicated.
    ds = cdf_to_xarray(filepath, to_datetime=True)

    # Find the appropriate quicklook function
    quicklook_func = get_quicklook_function(
        science_file.instrument,
        science_file.data_level,
        science_file.descriptor,
    )

    if quicklook_func:
        # Function only deals with the dataset
        figures_and_descriptors = quicklook_func(ds)
        # We handle all the file saving logic here
        save_figures(figures_and_descriptors, science_file)
    else:
        print(
            f"No quicklook plots implemented for instrument "
            f"{science_file.instrument}, data_level {science_file.data_level}, "
            f"descriptor {science_file.descriptor}"
        )

    return ds


def main() -> None:
    """Command line interface for quicklook generation."""
    if len(sys.argv) != 2:
        print("Usage: python quicklook.py <path_to_cdf_file>")
        sys.exit(1)

    cdf_file_path = sys.argv[1]
    if not Path(cdf_file_path).exists():
        print(f"Error: File {cdf_file_path} does not exist")
        sys.exit(1)

    try:
        create_quicklook_data(cdf_file_path)
        print(f"Quicklook generation completed for {cdf_file_path}")
    except Exception as e:
        print(f"Error generating quicklook: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
