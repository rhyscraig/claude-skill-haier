"""Tests for CLI layer."""

from unittest import mock

import pytest
from click.testing import CliRunner

from haier_skill.cli import main
from haier_skill.config import HaierSkillConfig


class TestCLI:
    """Tests for CLI commands."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.runner = CliRunner()
        self.mock_config = HaierSkillConfig(
            username="test@example.com",
            password="password123",
            devices={"bedroom": "A35XCASHRA-MB", "living_room": "A50XCASHRA-MB"},
        )

    def test_validate_command_success(self) -> None:
        """Test validate command with valid configuration."""
        with mock.patch("haier_skill.cli.get_config", return_value=self.mock_config):
            result = self.runner.invoke(main, ["validate"])
            assert result.exit_code == 0
            assert "✓" in result.output

    def test_validate_command_with_warnings(self) -> None:
        """Test validate command with configuration warnings."""
        config = HaierSkillConfig(
            username="test@example.com",
            password="password123",
            devices={},
            rate_limit_delay=0.05,
        )
        with mock.patch("haier_skill.cli.get_config", return_value=config):
            result = self.runner.invoke(main, ["validate"])
            assert result.exit_code == 0
            assert "No devices" in result.output

    def test_validate_command_error(self) -> None:
        """Test validate command with configuration error."""
        with mock.patch("haier_skill.cli.get_config", side_effect=ValueError("Bad config")):
            result = self.runner.invoke(main, ["validate"])
            assert result.exit_code == 1
            assert "❌" in result.output

    def test_set_temp_valid(self) -> None:
        """Test setting temperature with valid input."""
        with mock.patch("haier_skill.cli.get_config", return_value=self.mock_config):
            with mock.patch("haier_skill.cli.HaierAPIClient") as mock_client:
                mock_instance = mock.AsyncMock()
                mock_instance.set_temperature.return_value = True
                mock_instance.__aenter__.return_value = mock_instance
                mock_instance.__aexit__.return_value = None
                mock_client.return_value = mock_instance

                result = self.runner.invoke(main, ["set-temp", "bedroom", "22"])
                assert result.exit_code == 0

    def test_set_temp_invalid_device(self) -> None:
        """Test setting temperature for non-existent device."""
        with mock.patch("haier_skill.cli.get_config", return_value=self.mock_config):
            result = self.runner.invoke(main, ["set-temp", "kitchen", "22"])
            assert result.exit_code == 1
            assert "not found" in result.output

    def test_set_temp_below_minimum(self) -> None:
        """Test setting temperature below minimum."""
        with mock.patch("haier_skill.cli.get_config", return_value=self.mock_config):
            result = self.runner.invoke(main, ["set-temp", "bedroom", "15"])
            assert result.exit_code == 1
            assert "below minimum" in result.output

    def test_set_temp_above_maximum(self) -> None:
        """Test setting temperature above maximum."""
        with mock.patch("haier_skill.cli.get_config", return_value=self.mock_config):
            result = self.runner.invoke(main, ["set-temp", "bedroom", "33"])
            assert result.exit_code == 1
            assert "exceeds maximum" in result.output

    def test_set_mode_valid(self) -> None:
        """Test setting mode with valid input."""
        with mock.patch("haier_skill.cli.get_config", return_value=self.mock_config):
            with mock.patch("haier_skill.cli.HaierAPIClient") as mock_client:
                mock_instance = mock.AsyncMock()
                mock_instance.set_mode.return_value = True
                mock_instance.__aenter__.return_value = mock_instance
                mock_instance.__aexit__.return_value = None
                mock_client.return_value = mock_instance

                result = self.runner.invoke(main, ["set-mode", "bedroom", "cool"])
                assert result.exit_code == 0

    def test_set_mode_invalid_device(self) -> None:
        """Test setting mode for non-existent device."""
        with mock.patch("haier_skill.cli.get_config", return_value=self.mock_config):
            result = self.runner.invoke(main, ["set-mode", "kitchen", "cool"])
            assert result.exit_code == 1

    def test_set_fan_valid(self) -> None:
        """Test setting fan speed with valid input."""
        with mock.patch("haier_skill.cli.get_config", return_value=self.mock_config):
            with mock.patch("haier_skill.cli.HaierAPIClient") as mock_client:
                mock_instance = mock.AsyncMock()
                mock_instance.set_fan_speed.return_value = True
                mock_instance.__aenter__.return_value = mock_instance
                mock_instance.__aexit__.return_value = None
                mock_client.return_value = mock_instance

                result = self.runner.invoke(main, ["set-fan", "bedroom", "high"])
                assert result.exit_code == 0

    def test_set_swing_valid(self) -> None:
        """Test setting swing mode with valid input."""
        with mock.patch("haier_skill.cli.get_config", return_value=self.mock_config):
            with mock.patch("haier_skill.cli.HaierAPIClient") as mock_client:
                mock_instance = mock.AsyncMock()
                mock_instance.set_swing_mode.return_value = True
                mock_instance.__aenter__.return_value = mock_instance
                mock_instance.__aexit__.return_value = None
                mock_client.return_value = mock_instance

                result = self.runner.invoke(main, ["set-swing", "bedroom", "both"])
                assert result.exit_code == 0

    def test_toggle_valid(self) -> None:
        """Test toggling feature with valid input."""
        with mock.patch("haier_skill.cli.get_config", return_value=self.mock_config):
            with mock.patch("haier_skill.cli.HaierAPIClient") as mock_client:
                mock_instance = mock.AsyncMock()
                mock_instance.toggle_mode.return_value = True
                mock_instance.__aenter__.return_value = mock_instance
                mock_instance.__aexit__.return_value = None
                mock_client.return_value = mock_instance

                result = self.runner.invoke(main, ["toggle", "bedroom", "silent_mode"])
                assert result.exit_code == 0

    def test_info_all_devices(self) -> None:
        """Test info command for all devices."""
        with mock.patch("haier_skill.cli.get_config", return_value=self.mock_config):
            with mock.patch("haier_skill.cli.HaierAPIClient") as mock_client:
                mock_instance = mock.AsyncMock()
                mock_instance.get_devices.return_value = {
                    "bedroom": {"model": "A35XCASHRA-MB"},
                    "living_room": {"model": "A50XCASHRA-MB"},
                }
                mock_instance.__aenter__.return_value = mock_instance
                mock_instance.__aexit__.return_value = None
                mock_client.return_value = mock_instance

                result = self.runner.invoke(main, ["info", "all"])
                assert result.exit_code == 0

    def test_info_specific_device(self) -> None:
        """Test info command for specific device."""
        with mock.patch("haier_skill.cli.get_config", return_value=self.mock_config):
            with mock.patch("haier_skill.cli.HaierAPIClient") as mock_client:
                mock_instance = mock.AsyncMock()
                mock_instance.get_device.return_value = {
                    "model": "A35XCASHRA-MB",
                    "name": "bedroom",
                }
                mock_instance.__aenter__.return_value = mock_instance
                mock_instance.__aexit__.return_value = None
                mock_client.return_value = mock_instance

                result = self.runner.invoke(main, ["info", "bedroom"])
                assert result.exit_code == 0
