"""Tests for guardrails layer."""

import pytest

from haier_skill.guardrails import (
    ActionGates,
    CommandValidator,
    RateLimiter,
    TemperatureBounds,
)


class TestTemperatureBounds:
    """Tests for temperature boundary validation."""

    def test_valid_temperature(self) -> None:
        """Test validation of valid temperature."""
        is_valid, error = TemperatureBounds.validate(22.0)
        assert is_valid is True
        assert error == ""

    def test_min_boundary(self) -> None:
        """Test minimum temperature boundary."""
        is_valid, error = TemperatureBounds.validate(16.0)
        assert is_valid is True

    def test_max_boundary(self) -> None:
        """Test maximum temperature boundary."""
        is_valid, error = TemperatureBounds.validate(32.0)
        assert is_valid is True

    def test_below_minimum(self) -> None:
        """Test temperature below minimum."""
        is_valid, error = TemperatureBounds.validate(15.9)
        assert is_valid is False
        assert "below minimum" in error

    def test_above_maximum(self) -> None:
        """Test temperature above maximum."""
        is_valid, error = TemperatureBounds.validate(32.1)
        assert is_valid is False
        assert "exceeds maximum" in error


class TestActionGates:
    """Tests for action safety gates."""

    def test_destructive_actions(self) -> None:
        """Test identification of destructive actions."""
        assert ActionGates.is_destructive("power_off") is True
        assert ActionGates.is_destructive("reset_to_defaults") is True
        assert ActionGates.is_destructive("schedule_delete") is True

    def test_non_destructive_actions(self) -> None:
        """Test identification of non-destructive actions."""
        assert ActionGates.is_destructive("set_temperature") is False
        assert ActionGates.is_destructive("set_mode") is False
        assert ActionGates.is_destructive("get_status") is False

    def test_requires_confirmation_enabled(self) -> None:
        """Test confirmation requirement when enabled."""
        assert ActionGates.requires_confirmation("power_off", True) is True
        assert ActionGates.requires_confirmation("set_temperature", True) is False

    def test_requires_confirmation_disabled(self) -> None:
        """Test confirmation requirement when disabled."""
        assert ActionGates.requires_confirmation("power_off", False) is False
        assert ActionGates.requires_confirmation("set_temperature", False) is False

    def test_case_insensitivity(self) -> None:
        """Test case-insensitive action checking."""
        assert ActionGates.is_destructive("POWER_OFF") is True
        assert ActionGates.is_destructive("Power_Off") is True
        assert ActionGates.is_destructive("power_OFF") is True


class TestCommandValidator:
    """Tests for command validation."""

    def test_validate_device_name_exists(self) -> None:
        """Test validation of existing device name."""
        devices = {"bedroom": "A35XCASHRA-MB", "living_room": "A50XCASHRA-MB"}
        assert CommandValidator.validate_device_name("bedroom", devices) is True
        assert CommandValidator.validate_device_name("living_room", devices) is True

    def test_validate_device_name_not_exists(self) -> None:
        """Test validation of non-existing device name."""
        devices = {"bedroom": "A35XCASHRA-MB"}
        assert CommandValidator.validate_device_name("kitchen", devices) is False

    def test_validate_device_name_case_insensitive(self) -> None:
        """Test case-insensitive device name validation."""
        devices = {"bedroom": "A35XCASHRA-MB"}
        assert CommandValidator.validate_device_name("Bedroom", devices) is True
        assert CommandValidator.validate_device_name("BEDROOM", devices) is True
        assert CommandValidator.validate_device_name("BedrOom", devices) is True

    def test_validate_mode_supported(self) -> None:
        """Test validation of supported mode."""
        modes = ["COOL", "HEAT", "DRY", "FAN_ONLY", "OFF"]
        assert CommandValidator.validate_mode("cool", modes) is True
        assert CommandValidator.validate_mode("COOL", modes) is True
        assert CommandValidator.validate_mode("Heat", modes) is True

    def test_validate_mode_not_supported(self) -> None:
        """Test validation of unsupported mode."""
        modes = ["COOL", "HEAT", "DRY"]
        assert CommandValidator.validate_mode("fan_only", modes) is False
        assert CommandValidator.validate_mode("unknown", modes) is False

    def test_validate_fan_speed_supported(self) -> None:
        """Test validation of supported fan speed."""
        speeds = ["LOW", "MEDIUM", "HIGH", "AUTO"]
        assert CommandValidator.validate_fan_speed("low", speeds) is True
        assert CommandValidator.validate_fan_speed("HIGH", speeds) is True
        assert CommandValidator.validate_fan_speed("Auto", speeds) is True

    def test_validate_fan_speed_not_supported(self) -> None:
        """Test validation of unsupported fan speed."""
        speeds = ["LOW", "MEDIUM", "HIGH"]
        assert CommandValidator.validate_fan_speed("ultra", speeds) is False
        assert CommandValidator.validate_fan_speed("auto", speeds) is False


class TestRateLimiter:
    """Tests for rate limiting."""

    @pytest.mark.asyncio
    async def test_first_call_no_wait(self) -> None:
        """Test that first call doesn't wait."""
        limiter = RateLimiter(delay=1.0)
        # First call should not wait
        import time

        start = time.time()
        await limiter.wait()
        elapsed = time.time() - start
        # Should be nearly instant (< 0.1s)
        assert elapsed < 0.1

    def test_rate_limiter_initialization(self) -> None:
        """Test rate limiter initialization."""
        limiter = RateLimiter(delay=0.5)
        assert limiter.delay == 0.5
        assert limiter.last_call is None

    def test_rate_limiter_custom_delay(self) -> None:
        """Test rate limiter with custom delay."""
        limiter = RateLimiter(delay=2.0)
        assert limiter.delay == 2.0
