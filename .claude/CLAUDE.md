# Claude Skill: Haier Air Conditioning Control

**Status**: Alpha Development (v0.1.0)  
**Architecture**: 3-pillar (CLI, Config, Guardrails)  
**Test Coverage**: >85% required

## Overview

This skill allows Claude to control Haier air conditioning units via the reverse-engineered hOn API. It uses the [pyhOn](https://github.com/Andre0512/pyhOn) library to communicate with Haier's cloud infrastructure.

## Architecture

### 3 Pillars

1. **CLI Layer** (`src/cli.py`)
   - Command routing and user interaction
   - Click-based command structure
   - Input validation and error handling

2. **Config Layer** (`src/config.py`)
   - 4-level hierarchy (env > repo > master > defaults)
   - Pydantic schema validation
   - Secure credential handling

3. **Guardrails Layer** (`src/guardrails.py`)
   - Temperature bounds checking (16°C - 32°C)
   - Rate limiting (configurable, default 0.5s)
   - Action safety gates
   - Confirmation requirements for destructive actions

### API Client (`src/api.py`)

Wrapper around pyhOn library with:
- Async support
- Rate limiting integration
- Error handling
- Device discovery

## Development Guide

### Setup

```bash
# Install with dev dependencies
pip install -e ".[dev]"

# Run all quality checks
make check

# Run just tests
make test

# Generate coverage report
make coverage
```

### Configuration Hierarchy

1. **Code Defaults** (lowest priority)
   - Set in Pydantic model defaults
   - Example: `rate_limit_delay = 0.5`

2. **Master Config** (`~/.claude/haier-skill.json`)
   - User-wide settings
   - Shared across projects

3. **Repo Config** (`.claude/haier-skill.json`)
   - Project-specific settings
   - Git-ignored for security

4. **Environment Variables** (highest priority)
   - `HON_USERNAME` - hOn account email
   - `HON_PASSWORD` - hOn account password
   - `HAIER_DEVICES` - JSON dict of device names/models
   - `HAIER_RATE_LIMIT_DELAY` - Rate limiting (seconds)
   - `HAIER_REQUEST_TIMEOUT` - API timeout (seconds)
   - `HAIER_CONFIRM_DESTRUCTIVE` - Boolean for confirmation gates

### Adding New Commands

1. Add method to `HaierAPIClient` in `src/api.py`
2. Add Click command to `src/cli.py`
3. Add test in `tests/test_cli.py`
4. Ensure >85% coverage maintained

### Testing

All test files should:
- Test one concern per file (config, guardrails, CLI)
- Use mock/patch for external dependencies
- Include both happy path and error cases
- Maintain >85% coverage

Run coverage:
```bash
make coverage  # Must show >85%
```

## Legal/Risk Notes

- ⚠️ Uses reverse-engineered Haier hOn API
- ⚠️ Violates hOn Terms of Service
- ⚠️ Haier may block or change API at any time
- ⚠️ No official support from Haier
- ✅ For personal use only

## API Limitations

**Cannot Control:**
- Humidity sensor readings (DRY mode exists, but no sensor access)
- UV light activation
- Motion sensor modes (Follow/Avoid)
- Detailed error codes/diagnostics
- Weekly scheduling via API
- Air quality readings

**Can Control:**
- All temperature/mode/fan controls
- Presets (Sleep, Away, Boost)
- Toggle modes (Eco, Health, Silent, Night, Rapid, etc.)
- Fan direction (vertical/horizontal)
- Operating status monitoring

## Future Enhancements

- [ ] Web UI for configuration
- [ ] Webhook support for automation
- [ ] Home Assistant integration bridge
- [ ] Energy usage reporting
- [ ] Schedule management
- [ ] Multi-account support

## Release Process

1. Make changes and pass all checks: `make check`
2. Tag release: `git tag v0.1.0`
3. Push tag: `git push origin v0.1.0`
4. GitHub Actions:
   - Runs tests
   - Creates GitHub release
   - Publishes to python-packages repo

## References

- [pyhOn Library](https://github.com/Andre0512/pyhOn)
- [Home Assistant Integration](https://github.com/Andre0512/hon)
- [Confluence Docs](https://darkmothcreative.atlassian.net/wiki/spaces/hoadplatfo/pages/25690114/claude-skill-haier)
