# Architecture Guide

## Overview

This skill follows a 3-pillar architecture for maximum testability, maintainability, and safety.

```
┌─────────────────────────────┐
│   CLI Layer (cli.py)        │
│ - Command routing           │
│ - User interaction          │
│ - Input validation          │
└────────────┬────────────────┘
             │
┌────────────▼────────────────┐
│   Guardrails (guardrails.py)│
│ - Safety gates              │
│ - Rate limiting             │
│ - Bounds checking           │
│ - Confirmations             │
└────────────┬────────────────┘
             │
┌────────────▼────────────────┐
│   Config (config.py)        │
│ - 4-level hierarchy         │
│ - Credential management     │
│ - Validation                │
└────────────┬────────────────┘
             │
┌────────────▼────────────────┐
│   API Client (api.py)       │
│ - pyhOn wrapper             │
│ - Device control            │
│ - Status querying           │
└─────────────────────────────┘
```

## Each Pillar is Independent

**Why this matters:** You can test each layer without the others.

### Config Layer
- Can load and validate independently
- Tests don't need CLI or API
- Tests don't need guardrails

### Guardrails Layer
- Can validate independently
- Tests don't need API or config
- Tests don't need CLI

### CLI Layer
- Can mock config and API
- Tests validate command routing
- Tests validate input handling

### API Layer
- Pure wrapper around pyhOn
- Can test without real devices
- Can mock pyhOn library

## Configuration Hierarchy (4-Level)

```
Environment Variables (highest priority)
    ↑
    │ overrides
    │
Repo Config (.claude/haier-skill.json)
    ↑
    │ overrides
    │
Master Config (~/.claude/haier-skill.json)
    ↑
    │ overrides
    │
Code Defaults (lowest priority)
```

Each level can override the level below. This enables:
- Local defaults in code
- User-wide settings in master config
- Project-specific overrides in repo config
- Secrets in environment variables

## API Design

### Command Structure

All commands follow this pattern:

```python
@main.command()
@click.argument("device")
@click.argument("param")
def command_name(device: str, param: str) -> None:
    """Command docstring."""
    # 1. Load config
    config = get_config()
    
    # 2. Validate input
    if not CommandValidator.validate_device_name(device, config.devices):
        click.echo("❌ Invalid device", err=True)
        raise SystemExit(1)
    
    # 3. Create client
    client = HaierAPIClient(config)
    
    # 4. Execute async operation
    async def do_action() -> None:
        await client.connect()
        try:
            result = await client.some_action(device, param)
            if result:
                click.echo("✓ Success")
            else:
                click.echo("❌ Failed", err=True)
                raise SystemExit(1)
        finally:
            await client.disconnect()
    
    asyncio.run(do_action())
```

### Device Naming

Devices are accessed by friendly names from config:

```json
{
  "devices": {
    "bedroom": "A35XCASHRA-MB",
    "living_room": "A50XCASHRA-MB"
  }
}
```

Usage: `haier-skill set-temp bedroom 22`

## Error Handling

### Exit Codes

- `0`: Success
- `1`: User error (invalid input, device not found, etc.)
- `1`: API error (connection failed, command failed, etc.)

### User Messages

- ✓ Success: Green checkmark with action
- ❌ Error: Red X with explanation to stderr
- ⚠ Warning: Yellow warning for non-critical issues

## Rate Limiting

Default: 0.5 seconds between API calls

Why: Haier complained about excessive API calls in the past. The rate limiter prevents:
- Overwhelming Haier servers
- Triggering rate limit errors
- Getting your API credentials blocked

## Async/Await Design

All API calls are async to support:
- Future Web UI with concurrent requests
- Timeout handling
- Graceful connection management

The CLI uses `asyncio.run()` to bridge sync/async.

## Testing Strategy

### Test Files Match Pillars

- `test_config.py` - Config layer only
- `test_guardrails.py` - Guardrails only
- `test_cli.py` - CLI only (mock config/API)
- `test_api.py` (future) - API wrapper (mock pyhOn)

### Coverage Requirements

- Must be >85% overall
- Each file should be >85%
- All error paths must be tested
- All validation paths must be tested

### Mocking Guidelines

- Mock external dependencies (pyhOn, filesystem)
- Don't mock business logic (config loading, validation)
- Use `unittest.mock` for patches
- Use `AsyncMock` for async functions

## Security

### Secrets Handling

**Never:**
- Commit credentials
- Log credentials
- Include in error messages
- Pass in command arguments

**Always:**
- Load from environment variables
- Load from gitignored config files
- Use HTTPS for API calls
- Validate config on startup

### Validation Points

- **Input**: Device names, temperature ranges, modes
- **Config**: Required fields, type checking, bounds
- **API**: Response validation (future)

## Performance

### Rate Limiting

Default 0.5s between calls. This is:
- Fast enough for manual commands
- Slow enough to respect API limits
- Configurable if needed

### Async Support

All API operations are async-ready for:
- Web UI scaling
- Batch operations
- Future mobile app

## Future Extensibility

The 3-pillar architecture makes it easy to:
- Add new commands
- Add new validation rules
- Change config sources
- Add new guardrails
- Wrap with different UIs (Web, mobile, etc.)

All without breaking existing code.
