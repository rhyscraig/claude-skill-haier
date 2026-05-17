"""Guardrails layer: safety gates, confirmation, rate limiting."""

import time
from typing import Callable, Optional


class RateLimiter:
    """Rate limiter to prevent overwhelming Haier API."""

    def __init__(self, delay: float = 0.5) -> None:
        """Initialize rate limiter.

        Args:
            delay: Minimum seconds between API calls
        """
        self.delay = delay
        self.last_call: Optional[float] = None

    async def wait(self) -> None:
        """Wait if needed to respect rate limit."""
        if self.last_call is None:
            self.last_call = time.time()
            return

        elapsed = time.time() - self.last_call
        if elapsed < self.delay:
            await self._async_sleep(self.delay - elapsed)

        self.last_call = time.time()

    @staticmethod
    async def _async_sleep(duration: float) -> None:
        """Sleep asynchronously (blocking for now, can be improved)."""
        time.sleep(duration)


class TemperatureBounds:
    """Temperature safety bounds."""

    MIN_TEMP = 16  # Celsius
    MAX_TEMP = 32  # Celsius

    @staticmethod
    def validate(temp: float) -> tuple[bool, str]:
        """Validate temperature is within safe bounds.

        Args:
            temp: Temperature in Celsius

        Returns:
            Tuple of (is_valid, error_message)
        """
        if temp < TemperatureBounds.MIN_TEMP:
            return (
                False,
                f"Temperature {temp}°C is below minimum {TemperatureBounds.MIN_TEMP}°C",
            )
        if temp > TemperatureBounds.MAX_TEMP:
            return (
                False,
                f"Temperature {temp}°C exceeds maximum {TemperatureBounds.MAX_TEMP}°C",
            )
        return (True, "")


class ActionGates:
    """Safety gates for different action types."""

    DESTRUCTIVE_ACTIONS = {
        "power_off",
        "reset_to_defaults",
        "schedule_delete",
    }

    @staticmethod
    def is_destructive(action: str) -> bool:
        """Check if action is potentially destructive.

        Args:
            action: Action name

        Returns:
            True if action may have permanent consequences
        """
        return action.lower() in ActionGates.DESTRUCTIVE_ACTIONS

    @staticmethod
    def requires_confirmation(action: str, confirm_destructive: bool) -> bool:
        """Check if action requires user confirmation.

        Args:
            action: Action name
            confirm_destructive: Whether to require confirmation for destructive actions

        Returns:
            True if confirmation should be requested
        """
        if not confirm_destructive:
            return False
        return ActionGates.is_destructive(action)


class CommandValidator:
    """Validate commands before execution."""

    @staticmethod
    def validate_device_name(device_name: str, available_devices: dict[str, str]) -> bool:
        """Validate device name exists.

        Args:
            device_name: Device name to validate
            available_devices: Dict of available device names

        Returns:
            True if device exists
        """
        return device_name.lower() in {k.lower() for k in available_devices.keys()}

    @staticmethod
    def validate_mode(mode: str, available_modes: list[str]) -> bool:
        """Validate operating mode is supported.

        Args:
            mode: Mode to validate
            available_modes: List of available modes

        Returns:
            True if mode is supported
        """
        return mode.upper() in {m.upper() for m in available_modes}

    @staticmethod
    def validate_fan_speed(speed: str, available_speeds: list[str]) -> bool:
        """Validate fan speed is supported.

        Args:
            speed: Speed to validate
            available_speeds: List of available speeds

        Returns:
            True if speed is supported
        """
        return speed.upper() in {s.upper() for s in available_speeds}
