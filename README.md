# Claude Skill: Haier Air Conditioning Control

Control your Haier air conditioning units through Claude using the hOn API.

## Features

- ✅ Control temperature, modes, and fan speed
- ✅ Manage presets (Sleep, Away, Boost)
- ✅ Toggle modes (Eco, Health, Silent, Night, etc.)
- ✅ Monitor temperature and status
- ✅ Control multiple units together
- ✅ Full fan direction control (vertical/horizontal)

## Installation

```bash
pip install claude-skill-haier
```

## Quick Start

Set up your hOn credentials as environment variables:

```bash
export HON_USERNAME="your-email@example.com"
export HON_PASSWORD="your-password"
export HAIER_DEVICE_IDS="device1:A50XCASHRA,device2:A35XCASHRA"
```

Or create `.claude/haier-skill.json`:

```json
{
  "username": "your-email@example.com",
  "password": "your-password",
  "devices": {
    "bedroom": "A35XCASHRA-MB",
    "living_room": "A50XCASHRA-MB"
  }
}
```

## Commands

### Temperature & Mode
```bash
claude ac set-temp bedroom 22
claude ac mode bedroom cool
claude ac fan bedroom high
```

### Presets
```bash
claude ac preset bedroom sleep
claude ac preset both away
```

### Toggles
```bash
claude ac toggle bedroom silent-mode
claude ac toggle bedroom eco-mode
claude ac toggle bedroom health-mode
```

### Status
```bash
claude ac status bedroom
claude ac status both
```

## Architecture

3-pillar design:

- **CLI**: Command routing and user interaction
- **Config**: 4-level hierarchy (code defaults → master → repo → env)
- **Guardrails**: Safety gates, confirmation, rate limiting

## Testing

```bash
make test        # Run tests
make coverage    # Check coverage (>85% required)
make lint        # Lint and format
make type-check  # Type checking
make check       # All of above
```

## Legal Notice

This skill uses the reverse-engineered hOn API. While thousands of users use this integration:
- It's not officially supported by Haier
- It violates hOn terms of service
- Haier may change/block the API at any time
- Use at your own risk, for personal use only

## Limitations

- Cannot read humidity sensor
- Cannot access error codes/diagnostics
- No weekly timer scheduling via API
- No UV light control
- Requires active hOn account with your devices registered

## See Also

- [pyhOn Library](https://github.com/Andre0512/pyhOn)
- [Home Assistant Integration](https://github.com/Andre0512/hon)
- [Confluence Documentation](https://darkmothcreative.atlassian.net/wiki/spaces/hoadplatfo/pages/25690114/claude-skill-haier)
