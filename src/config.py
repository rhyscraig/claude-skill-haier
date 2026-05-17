"""Configuration layer with 4-level hierarchy."""

import json
import os
from pathlib import Path
from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator


class Device(BaseModel):
    """Single device configuration."""

    name: str = Field(..., description="Friendly name for the device")
    model: str = Field(..., description="Haier model ID (e.g., A50XCASHRA-MB)")


class HaierSkillConfig(BaseModel):
    """Haier skill configuration schema."""

    username: str = Field(..., description="hOn account email")
    password: str = Field(..., description="hOn account password")
    devices: dict[str, str] = Field(
        default_factory=dict, description="Device name -> model mapping"
    )
    rate_limit_delay: float = Field(
        default=0.5, description="Delay between API calls (seconds)"
    )
    request_timeout: int = Field(default=30, description="API request timeout (seconds)")
    confirm_destructive: bool = Field(
        default=True, description="Require confirmation for destructive actions"
    )

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        """Validate username is not empty."""
        if not v or not v.strip():
            raise ValueError("username cannot be empty")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Validate password is not empty."""
        if not v or not v.strip():
            raise ValueError("password cannot be empty")
        return v


class ConfigLoader:
    """4-level configuration hierarchy loader.

    Priority (highest to lowest):
    1. Environment variables (HON_*)
    2. Repo config (.claude/haier-skill.json)
    3. Master config (~/.claude/haier-skill.json)
    4. Code defaults
    """

    def __init__(self) -> None:
        """Initialize config loader."""
        self.home_dir = Path.home()
        self.repo_config_path = Path.cwd() / ".claude" / "haier-skill.json"
        self.master_config_path = self.home_dir / ".claude" / "haier-skill.json"

    def load(self) -> HaierSkillConfig:
        """Load configuration from all sources, highest priority first."""
        config_dict: dict[str, Any] = {}

        # Level 4: Code defaults (already in Pydantic defaults)
        config_dict.update(self._load_defaults())

        # Level 3: Master config
        if self.master_config_path.exists():
            config_dict.update(self._load_json_file(self.master_config_path))

        # Level 2: Repo config
        if self.repo_config_path.exists():
            config_dict.update(self._load_json_file(self.repo_config_path))

        # Level 1: Environment variables
        config_dict.update(self._load_env_vars())

        return HaierSkillConfig(**config_dict)

    def _load_defaults(self) -> dict[str, Any]:
        """Load code defaults."""
        return {}

    def _load_json_file(self, path: Path) -> dict[str, Any]:
        """Load JSON configuration file."""
        try:
            with open(path) as f:
                data = json.load(f)
            if not isinstance(data, dict):
                raise ValueError(f"Config file {path} must contain a JSON object")
            return data
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in {path}: {e}") from e

    def _load_env_vars(self) -> dict[str, Any]:
        """Load configuration from environment variables."""
        config: dict[str, Any] = {}

        if username := os.getenv("HON_USERNAME"):
            config["username"] = username

        if password := os.getenv("HON_PASSWORD"):
            config["password"] = password

        if devices_str := os.getenv("HAIER_DEVICES"):
            try:
                config["devices"] = json.loads(devices_str)
            except json.JSONDecodeError:
                pass

        if rate_limit := os.getenv("HAIER_RATE_LIMIT_DELAY"):
            try:
                config["rate_limit_delay"] = float(rate_limit)
            except ValueError:
                pass

        if timeout := os.getenv("HAIER_REQUEST_TIMEOUT"):
            try:
                config["request_timeout"] = int(timeout)
            except ValueError:
                pass

        if confirm := os.getenv("HAIER_CONFIRM_DESTRUCTIVE"):
            config["confirm_destructive"] = confirm.lower() in ("true", "1", "yes")

        return config

    def validate_config(self, config: HaierSkillConfig) -> list[str]:
        """Validate configuration and return list of warnings/errors."""
        errors: list[str] = []

        if not config.devices:
            errors.append("No devices configured. Add devices to your config.")

        if config.rate_limit_delay < 0.1:
            errors.append("Rate limit delay too low (<0.1s). May trigger Haier limits.")

        if config.request_timeout < 5:
            errors.append("Request timeout too low (<5s).")

        return errors


def get_config() -> HaierSkillConfig:
    """Get current configuration."""
    loader = ConfigLoader()
    return loader.load()
