"""Tests for configuration layer."""

import json
import os
import tempfile
from pathlib import Path
from unittest import mock

import pytest

from haier_skill.config import ConfigLoader, HaierSkillConfig


class TestHaierSkillConfig:
    """Tests for HaierSkillConfig schema."""

    def test_valid_config(self) -> None:
        """Test creating valid configuration."""
        config = HaierSkillConfig(
            username="test@example.com",
            password="password123",
            devices={"bedroom": "A35XCASHRA-MB"},
        )
        assert config.username == "test@example.com"
        assert config.password == "password123"
        assert config.devices == {"bedroom": "A35XCASHRA-MB"}

    def test_config_defaults(self) -> None:
        """Test configuration defaults."""
        config = HaierSkillConfig(
            username="test@example.com",
            password="password123",
        )
        assert config.rate_limit_delay == 0.5
        assert config.request_timeout == 30
        assert config.confirm_destructive is True
        assert config.devices == {}

    def test_invalid_username(self) -> None:
        """Test validation of username."""
        with pytest.raises(ValueError, match="username cannot be empty"):
            HaierSkillConfig(username="", password="password123")

    def test_invalid_password(self) -> None:
        """Test validation of password."""
        with pytest.raises(ValueError, match="password cannot be empty"):
            HaierSkillConfig(username="test@example.com", password="")


class TestConfigLoader:
    """Tests for configuration hierarchy loader."""

    def test_load_defaults(self) -> None:
        """Test loading code defaults."""
        loader = ConfigLoader()
        defaults = loader._load_defaults()
        assert isinstance(defaults, dict)

    def test_load_json_file_valid(self) -> None:
        """Test loading valid JSON file."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump({"username": "test@example.com"}, f)
            f.flush()
            try:
                loader = ConfigLoader()
                data = loader._load_json_file(Path(f.name))
                assert data["username"] == "test@example.com"
            finally:
                os.unlink(f.name)

    def test_load_json_file_invalid(self) -> None:
        """Test loading invalid JSON file."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            f.write("invalid json{")
            f.flush()
            try:
                loader = ConfigLoader()
                with pytest.raises(ValueError, match="Invalid JSON"):
                    loader._load_json_file(Path(f.name))
            finally:
                os.unlink(f.name)

    def test_load_env_vars(self) -> None:
        """Test loading environment variables."""
        with mock.patch.dict(os.environ, {
            "HON_USERNAME": "env@example.com",
            "HON_PASSWORD": "envpass",
            "HAIER_DEVICES": '{"bedroom": "A35XCASHRA-MB"}',
            "HAIER_RATE_LIMIT_DELAY": "1.0",
            "HAIER_REQUEST_TIMEOUT": "60",
            "HAIER_CONFIRM_DESTRUCTIVE": "false",
        }):
            loader = ConfigLoader()
            env_config = loader._load_env_vars()

            assert env_config["username"] == "env@example.com"
            assert env_config["password"] == "envpass"
            assert env_config["devices"] == {"bedroom": "A35XCASHRA-MB"}
            assert env_config["rate_limit_delay"] == 1.0
            assert env_config["request_timeout"] == 60
            assert env_config["confirm_destructive"] is False

    def test_load_env_vars_invalid_json(self) -> None:
        """Test loading environment variables with invalid JSON."""
        with mock.patch.dict(os.environ, {"HAIER_DEVICES": "invalid json"}):
            loader = ConfigLoader()
            env_config = loader._load_env_vars()
            # Should skip invalid JSON gracefully
            assert "devices" not in env_config

    def test_load_hierarchy_priority(self) -> None:
        """Test that higher priority configs override lower priority."""
        with mock.patch.dict(os.environ, {"HON_USERNAME": "env@example.com"}):
            loader = ConfigLoader()
            # Mock the file-based configs to return empty
            loader._load_defaults = mock.Mock(return_value={})
            loader._load_json_file = mock.Mock(return_value={})

            with mock.patch.object(Path, "exists", return_value=False):
                # When using env vars, they should be used
                config = loader.load()
                assert config.username == "env@example.com"

    def test_validate_config_warnings(self) -> None:
        """Test configuration validation warnings."""
        loader = ConfigLoader()
        config = HaierSkillConfig(
            username="test@example.com",
            password="password123",
            devices={},
            rate_limit_delay=0.05,
            request_timeout=2,
        )

        errors = loader.validate_config(config)
        assert "No devices configured" in errors[0]
        assert "Rate limit delay too low" in errors[1]
        assert "Request timeout too low" in errors[2]

    def test_validate_config_valid(self) -> None:
        """Test validation of valid configuration."""
        loader = ConfigLoader()
        config = HaierSkillConfig(
            username="test@example.com",
            password="password123",
            devices={"bedroom": "A35XCASHRA-MB"},
        )

        errors = loader.validate_config(config)
        assert len(errors) == 0
