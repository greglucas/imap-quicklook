# IMAP Quicklook

A Python package for generating quicklook visualizations of IMAP (Interstellar Mapping and Acceleration Probe) science data, designed for deployment in AWS Lambda environments.

## Overview

This package provides tools to create quicklook plots from IMAP instrument data, including:

- Magnetometer (MAG) data visualization
- Spacecraft attitude and orientation plots
- Automated processing for AWS Lambda deployment
- Command-line interface for local processing

## Installation

### Basic Installation

```bash
# Install the package
pip install -e .

# Or install from source with core dependencies
pip install -r requirements.txt
pip install -e .
```

### Development Installation

```bash
# Install with development dependencies
pip install -e .[dev]

# Or using requirements files
pip install -r requirements.txt
pip install -r requirements-dev.txt
pip install -e .
```

### AWS Lambda Installation

```bash
# Install with Lambda dependencies
pip install -e .[lambda]

# Or using requirements files
pip install -r requirements.txt
pip install -r requirements-lambda.txt
pip install -e .
```

## Quick Start

### Command Line Usage

```bash
# Process a single file
imap-quicklook /path/to/imap_data_file.cdf

# Process with verbose output
imap-quicklook --verbose /path/to/imap_data_file.cdf

# Get help
imap-quicklook --help

# The system will automatically:
# 1. Parse the filename to determine instrument, data level, and descriptor
# 2. Find the appropriate registered function using match/case pattern
# 3. Load the data and call the function
# 4. Save all returned figures with proper naming
```

### Python API

```python
from imap_quicklook.quicklook import create_quicklook_data

# This loads data, generates plots, and saves them automatically
dataset = create_quicklook_data("path/to/data.cdf")
```

## Adding New Instruments

Adding support for a new instrument requires two steps:

### 1. Create your quicklook function

You can add functions anywhere, but organizing by instrument is recommended:

```python
# my_instrument_ql.py
import xarray as xr
from matplotlib.figure import Figure


def my_instrument_l1a_quicklook(ds: xr.Dataset) -> list[tuple[Figure, str]]:
    """Create quicklook for my instrument L1A data."""
    fig = Figure(figsize=(12, 8), dpi=200, layout="constrained")
    ax = fig.add_subplot(111)
    
    # Your plotting code here
    ax.plot(ds.epoch, ds.my_data)
    ax.set_title("My Instrument L1A Data")
    
    # Return list of (figure, descriptor) tuples
    # The descriptor becomes part of the filename
    return [(fig, "timeseries")]
```

### 2. Register your function in the match/case statement

In `quicklook.py`, add your function to the `get_quicklook_function` match/case statement:

```python
def get_quicklook_function(
    instrument: str, data_level: str, descriptor: str
) -> Callable[[xr.Dataset], list[tuple[Figure, str]]] | None:
    """Get the appropriate quicklook function using match/case."""
    match (instrument, data_level, descriptor):
        # MAG instrument
        case ("mag", "l1a", _):
            return mag_l1a_quicklook
        case ("mag", "l1d", _):
            return mag_l1d_quicklook
        case ("spacecraft", "l1b", "quaternions"):
            return spacecraft_quicklook
        
        # Your new instrument
        case ("my_instrument", "l1a", _):
            return my_instrument_l1a_quicklook
            
        # Add new instruments here
        case _:
            return None
```

Don't forget to import your function at the top of `quicklook.py`:

```python
from imap_quicklook import mag_ql, spacecraft_ql, my_instrument_ql
```

## Function Signature

All quicklook functions must follow this signature:

```python
def my_quicklook_function(ds: xr.Dataset) -> list[tuple[Figure, str]]:
    """
    Create quicklook plots.
    
    Parameters
    ----------
    ds : xr.Dataset
        The loaded dataset from the CDF file
        
    Returns
    -------
    list[tuple[Figure, str]]
        List of (figure, descriptor) tuples where:
        - figure: matplotlib Figure object
        - descriptor: string that becomes part of the filename
    """
```

## File Naming

Generated files follow this pattern based on the original science file:

```text
imap_{instrument}_{data_level}_{descriptor}_{extra_descriptor}_{start_time}_{version}.png
```

Where:

- `extra_descriptor` comes from the function return tuple (can be `None`)
- Other components are parsed from the original CDF filename

For example: `imap_mag_l1a_burst_timeseries_20231201_120000_v01-00.png`

## Tips for Implementation

1. **Keep it simple**: Functions should focus only on creating plots
2. **Use descriptive names**: The descriptor becomes part of the filename
3. **Handle missing data**: Check for required coordinates/variables
4. **Consider performance**: Downsample large datasets for visualization
5. **Add titles and labels**: Make plots self-explanatory
6. **Return multiple plots**: Use the list format to create comprehensive quicklooks
