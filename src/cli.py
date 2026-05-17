"""CLI layer: command routing and user interaction."""

import asyncio
from typing import Optional

import click

from haier_skill.api import HaierAPIClient
from haier_skill.config import get_config
from haier_skill.guardrails import CommandValidator, TemperatureBounds


@click.group()
def main() -> None:
    """Claude Skill for Haier Air Conditioning Control."""
    pass


@main.command()
def status() -> None:
    """Get status of all devices."""
    config = get_config()
    client = HaierAPIClient(config)

    async def get_all_status() -> None:
        await client.connect()
        try:
            devices = await client.get_devices()
            if not devices:
                click.echo("No devices found. Check your configuration.")
                return

            for device_name in devices:
                device_status = await client.get_status(device_name)
                if device_status:
                    click.echo(f"\n{device_name}:")
                    click.echo(f"  Model: {device_status['model']}")
                    click.echo(f"  Power: {'On' if device_status['is_on'] else 'Off'}")
                    click.echo(f"  Mode: {device_status['mode']}")
                    click.echo(f"  Current: {device_status['temperature']}°C")
                    click.echo(f"  Target: {device_status['target_temp']}°C")
                    click.echo(f"  Fan: {device_status['fan_speed']}")
        finally:
            await client.disconnect()

    asyncio.run(get_all_status())


@main.command()
@click.argument("device", required=False, default="all")
def info(device: str) -> None:
    """Get detailed info about a device."""
    config = get_config()
    client = HaierAPIClient(config)

    async def get_device_info() -> None:
        await client.connect()
        try:
            if device.lower() == "all":
                devices = await client.get_devices()
                for device_name in devices:
                    click.echo(f"\n{device_name}: {devices[device_name]['model']}")
            else:
                device_info = await client.get_device(device)
                if device_info:
                    click.echo(f"{device}: {device_info['model']}")
                else:
                    click.echo(f"Device '{device}' not found")
        finally:
            await client.disconnect()

    asyncio.run(get_device_info())


@main.command()
@click.argument("device")
@click.argument("temperature", type=float)
def set_temp(device: str, temperature: float) -> None:
    """Set target temperature for a device.

    Example: haier-skill set-temp bedroom 22
    """
    config = get_config()

    # Validate
    is_valid, error = TemperatureBounds.validate(temperature)
    if not is_valid:
        click.echo(f"❌ {error}", err=True)
        raise SystemExit(1)

    if not CommandValidator.validate_device_name(device, config.devices):
        click.echo(f"❌ Device '{device}' not found in configuration", err=True)
        raise SystemExit(1)

    client = HaierAPIClient(config)

    async def set_temperature() -> None:
        await client.connect()
        try:
            success = await client.set_temperature(device, temperature)
            if success:
                click.echo(f"✓ Set {device} temperature to {temperature}°C")
            else:
                click.echo(f"❌ Failed to set temperature", err=True)
                raise SystemExit(1)
        finally:
            await client.disconnect()

    asyncio.run(set_temperature())


@main.command()
@click.argument("device")
@click.argument("mode")
def set_mode(device: str, mode: str) -> None:
    """Set operating mode.

    Modes: cool, heat, dry, fan_only, off
    Example: haier-skill set-mode bedroom cool
    """
    config = get_config()

    if not CommandValidator.validate_device_name(device, config.devices):
        click.echo(f"❌ Device '{device}' not found", err=True)
        raise SystemExit(1)

    client = HaierAPIClient(config)

    async def set_operating_mode() -> None:
        await client.connect()
        try:
            success = await client.set_mode(device, mode.upper())
            if success:
                click.echo(f"✓ Set {device} mode to {mode}")
            else:
                click.echo(f"❌ Failed to set mode", err=True)
                raise SystemExit(1)
        finally:
            await client.disconnect()

    asyncio.run(set_operating_mode())


@main.command()
@click.argument("device")
@click.argument("speed")
def set_fan(device: str, speed: str) -> None:
    """Set fan speed.

    Speeds: low, medium, high, auto
    Example: haier-skill set-fan bedroom high
    """
    config = get_config()

    if not CommandValidator.validate_device_name(device, config.devices):
        click.echo(f"❌ Device '{device}' not found", err=True)
        raise SystemExit(1)

    client = HaierAPIClient(config)

    async def set_fan_speed() -> None:
        await client.connect()
        try:
            success = await client.set_fan_speed(device, speed.upper())
            if success:
                click.echo(f"✓ Set {device} fan to {speed}")
            else:
                click.echo(f"❌ Failed to set fan speed", err=True)
                raise SystemExit(1)
        finally:
            await client.disconnect()

    asyncio.run(set_fan_speed())


@main.command()
@click.argument("device")
@click.argument("swing")
def set_swing(device: str, swing: str) -> None:
    """Set swing mode (fan direction).

    Modes: off, vertical, horizontal, both
    Example: haier-skill set-swing bedroom both
    """
    config = get_config()

    if not CommandValidator.validate_device_name(device, config.devices):
        click.echo(f"❌ Device '{device}' not found", err=True)
        raise SystemExit(1)

    client = HaierAPIClient(config)

    async def set_swing_mode() -> None:
        await client.connect()
        try:
            success = await client.set_swing_mode(device, swing.upper())
            if success:
                click.echo(f"✓ Set {device} swing to {swing}")
            else:
                click.echo(f"❌ Failed to set swing mode", err=True)
                raise SystemExit(1)
        finally:
            await client.disconnect()

    asyncio.run(set_swing_mode())


@main.command()
@click.argument("device")
@click.argument("feature")
def toggle(device: str, feature: str) -> None:
    """Toggle a feature on/off.

    Features: eco_mode, health_mode, silent_mode, night_mode, rapid_mode, etc.
    Example: haier-skill toggle bedroom silent_mode
    """
    config = get_config()

    if not CommandValidator.validate_device_name(device, config.devices):
        click.echo(f"❌ Device '{device}' not found", err=True)
        raise SystemExit(1)

    client = HaierAPIClient(config)

    async def toggle_feature() -> None:
        await client.connect()
        try:
            success = await client.toggle_mode(device, feature.lower())
            if success:
                click.echo(f"✓ Toggled {device} {feature}")
            else:
                click.echo(f"❌ Failed to toggle {feature}", err=True)
                raise SystemExit(1)
        finally:
            await client.disconnect()

    asyncio.run(toggle_feature())


@main.command()
def validate() -> None:
    """Validate configuration."""
    try:
        config = get_config()
        loader_class = type(config).__module__.split(".")[-1]

        click.echo("✓ Configuration loaded successfully")
        click.echo(f"  Username: {config.username[:10]}...")
        click.echo(f"  Devices: {len(config.devices)}")
        click.echo(f"  Rate limit: {config.rate_limit_delay}s")

        from haier_skill.config import ConfigLoader

        loader = ConfigLoader()
        errors = loader.validate_config(config)

        if errors:
            click.echo("\n⚠ Warnings:")
            for error in errors:
                click.echo(f"  - {error}")
        else:
            click.echo("\n✓ All checks passed")

    except Exception as e:
        click.echo(f"❌ Configuration error: {e}", err=True)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
