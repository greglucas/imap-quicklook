"""Basic tests for IMAP quicklook functionality."""

from pathlib import Path
from unittest.mock import Mock, patch

from imap_quicklook import quicklook


class TestQuicklookFunctions:
    """Test basic quicklook functionality."""

    def test_get_quicklook_function_mag_l1a(self):
        """Test that MAG L1A quicklook function is returned."""
        func = quicklook.get_quicklook_function("mag", "l1a", "mago")
        assert func is not None
        assert func.__name__ == "mag_l1a_quicklook"

    def test_get_quicklook_function_mag_l1d(self):
        """Test that MAG L1D quicklook function is returned."""
        func = quicklook.get_quicklook_function("mag", "l1d", "mago")
        assert func is not None
        assert func.__name__ == "mag_l1d_quicklook"

    def test_get_quicklook_function_spacecraft(self):
        """Test that spacecraft quicklook function is returned."""
        func = quicklook.get_quicklook_function("spacecraft", "l1b", "quaternions")
        assert func is not None
        assert func.__name__ == "spacecraft_quicklook"

    def test_get_quicklook_function_unknown(self):
        """Test that None is returned for unknown instrument/level."""
        func = quicklook.get_quicklook_function("unknown", "l1a", "data")
        assert func is None

    @patch("imap_quicklook.quicklook.new_path_with_descriptor")
    def test_save_figure(self, mock_new_path):
        """Test saving a figure."""
        # Mock the path creation
        mock_path = Path("/tmp/test.png")
        mock_new_path.return_value = mock_path

        # Mock the figure
        mock_fig = Mock()
        mock_fig.savefig = Mock()

        # Mock the science file
        mock_science_file = Mock()

        # Test without upload
        quicklook.save_figure(mock_fig, mock_science_file, "test", upload=False)

        mock_fig.savefig.assert_called_once_with(mock_path)
        mock_new_path.assert_called_once_with(
            mock_science_file, extra_descriptor="test"
        )

    def test_new_path_with_descriptor_basic(self):
        """Test path creation without extra descriptor."""
        # This would require mocking imap_data_access extensively
        # For now, just test that the function exists
        assert hasattr(quicklook, "new_path_with_descriptor")

    def test_main_function_exists(self):
        """Test that main function exists and is callable."""
        assert hasattr(quicklook, "main")
        assert callable(quicklook.main)


class TestCLI:
    """Test CLI functionality."""

    def test_cli_module_exists(self):
        """Test that CLI module can be imported."""
        from imap_quicklook import cli

        assert hasattr(cli, "main")
