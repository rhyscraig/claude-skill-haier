"""API client wrapper around pyhOn library."""

from typing import Optional

from pyhon import HonConnection

from haier_skill.config import HaierSkillConfig
from haier_skill.guardrails import RateLimiter


class HaierAPIClient:
    """Client for Haier hOn API.

    Wraps pyhOn library with error handling, rate limiting, and safety.
    """

    def __init__(self, config: HaierSkillConfig) -> None:
        """Initialize API client.

        Args:
            config: Configuration object with credentials
        """
        self.config = config
        self.connection: Optional[HonConnection] = None
        self.rate_limiter = RateLimiter(config.rate_limit_delay)
        self._devices: dict[str, dict] = {}

    async def connect(self) -> None:
        """Connect to Haier hOn API."""
        if self.connection is None:
            self.connection = HonConnection(
                email=self.config.username,
                password=self.config.password,
                session=None,
            )
            await self.connection.login()

    async def disconnect(self) -> None:
        """Disconnect from Haier hOn API."""
        if self.connection:
            await self.connection.close()
            self.connection = None

    async def get_devices(self) -> dict[str, dict]:
        """Get list of devices.

        Returns:
            Dict of device_name -> device_info
        """
        if self.connection is None:
            await self.connect()

        devices = {}
        for appliance in self.connection.devices:  # type: ignore
            if appliance.appliance_type == "AC":
                devices[appliance.nick_name or appliance.model_name] = {
                    "model": appliance.model_name,
                    "id": appliance.unique_id,
                    "appliance": appliance,
                }
        return devices

    async def get_device(self, device_name: str) -> Optional[dict]:
        """Get specific device.

        Args:
            device_name: Name of device

        Returns:
            Device info or None if not found
        """
        devices = await self.get_devices()
        return devices.get(device_name)

    async def set_temperature(self, device_name: str, temperature: float) -> bool:
        """Set target temperature.

        Args:
            device_name: Name of device
            temperature: Target temperature in Celsius

        Returns:
            True if successful
        """
        await self.rate_limiter.wait()
        device = await self.get_device(device_name)
        if not device:
            return False

        appliance = device["appliance"]
        if "setTempSel" in appliance.commands:
            await appliance.commands["setTempSel"].send(tempSel=str(int(temperature)))
            return True
        return False

    async def set_mode(self, device_name: str, mode: str) -> bool:
        """Set operating mode.

        Args:
            device_name: Name of device
            mode: Mode (COOL, HEAT, DRY, FAN_ONLY, OFF)

        Returns:
            True if successful
        """
        await self.rate_limiter.wait()
        device = await self.get_device(device_name)
        if not device:
            return False

        appliance = device["appliance"]
        if "setHvacMode" in appliance.commands:
            await appliance.commands["setHvacMode"].send(hvacMode=mode)
            return True
        return False

    async def set_fan_speed(self, device_name: str, speed: str) -> bool:
        """Set fan speed.

        Args:
            device_name: Name of device
            speed: Speed (LOW, MEDIUM, HIGH, AUTO)

        Returns:
            True if successful
        """
        await self.rate_limiter.wait()
        device = await self.get_device(device_name)
        if not device:
            return False

        appliance = device["appliance"]
        if "setWindSpeed" in appliance.commands:
            await appliance.commands["setWindSpeed"].send(windSpeed=speed)
            return True
        return False

    async def set_swing_mode(self, device_name: str, swing: str) -> bool:
        """Set swing mode.

        Args:
            device_name: Name of device
            swing: Swing mode (OFF, VERTICAL, HORIZONTAL, BOTH)

        Returns:
            True if successful
        """
        await self.rate_limiter.wait()
        device = await self.get_device(device_name)
        if not device:
            return False

        appliance = device["appliance"]
        if "setSwingMode" in appliance.commands:
            await appliance.commands["setSwingMode"].send(swingMode=swing)
            return True
        return False

    async def toggle_mode(self, device_name: str, mode_name: str) -> bool:
        """Toggle a specific mode/feature on/off.

        Args:
            device_name: Name of device
            mode_name: Mode name (e.g., ecoPilot, healthMode, silentMode)

        Returns:
            True if successful
        """
        await self.rate_limiter.wait()
        device = await self.get_device(device_name)
        if not device:
            return False

        appliance = device["appliance"]
        # Convert to appropriate command
        cmd_name = f"set{mode_name.capitalize()}"
        if cmd_name in appliance.commands:
            current_value = appliance.settings.get(mode_name, {}).value
            new_value = "0" if current_value == "1" else "1"
            await appliance.commands[cmd_name].send(**{mode_name: new_value})
            return True
        return False

    async def get_status(self, device_name: str) -> Optional[dict]:
        """Get device status.

        Args:
            device_name: Name of device

        Returns:
            Device status dict or None if not found
        """
        device = await self.get_device(device_name)
        if not device:
            return None

        appliance = device["appliance"]
        return {
            "name": device_name,
            "model": device["model"],
            "temperature": appliance.attributes.get("tempIndoor", {}).value,
            "target_temp": appliance.attributes.get("tempSel", {}).value,
            "mode": appliance.attributes.get("hvacMode", {}).value,
            "fan_speed": appliance.attributes.get("windSpeed", {}).value,
            "is_on": appliance.attributes.get("onOff", {}).value == "1",
        }
