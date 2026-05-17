# Usage Examples

## Setup

### 1. Install the Skill

```bash
pip install claude-skill-haier
```

### 2. Configure Credentials

Option A: Environment variables

```bash
export HON_USERNAME="your-email@example.com"
export HON_PASSWORD="your-haier-password"
export HAIER_DEVICES='{"bedroom":"A35XCASHRA-MB","living_room":"A50XCASHRA-MB"}'
```

Option B: Config file

Create `~/.claude/haier-skill.json`:

```json
{
  "username": "your-email@example.com",
  "password": "your-haier-password",
  "devices": {
    "bedroom": "A35XCASHRA-MB",
    "living_room": "A50XCASHRA-MB"
  }
}
```

### 3. Verify Configuration

```bash
haier-skill validate
```

Output:
```
✓ Configuration loaded successfully
  Username: your-em...
  Devices: 2
  Rate limit: 0.5s
✓ All checks passed
```

## Basic Commands

### Get Status

```bash
# Status of all devices
haier-skill status

# Output:
# bedroom:
#   Model: A35XCASHRA-MB
#   Power: On
#   Mode: COOL
#   Current: 24°C
#   Target: 22°C
#   Fan: HIGH
```

### Control Temperature

```bash
# Set to 22°C
haier-skill set-temp bedroom 22

# Set to 20°C in living room
haier-skill set-temp living_room 20

# Validate bounds (16°C - 32°C)
haier-skill set-temp bedroom 5    # ❌ Error: below minimum
haier-skill set-temp bedroom 50   # ❌ Error: exceeds maximum
```

### Set Operating Mode

```bash
# Cool mode
haier-skill set-mode bedroom cool

# Heat mode (winter)
haier-skill set-mode bedroom heat

# Dry mode (dehumidify)
haier-skill set-mode bedroom dry

# Fan-only mode
haier-skill set-mode bedroom fan_only

# Turn off
haier-skill set-mode bedroom off
```

### Control Fan Speed

```bash
# Low speed
haier-skill set-fan bedroom low

# Medium speed
haier-skill set-fan bedroom medium

# High speed
haier-skill set-fan bedroom high

# Auto (device decides)
haier-skill set-fan bedroom auto
```

### Fan Direction (Swing Mode)

```bash
# No swing
haier-skill set-swing bedroom off

# Vertical swing only (up/down)
haier-skill set-swing bedroom vertical

# Horizontal swing only (left/right)
haier-skill set-swing bedroom horizontal

# Both directions
haier-skill set-swing bedroom both
```

## Advanced Features

### Toggle Modes

```bash
# Toggle silent mode
haier-skill toggle bedroom silent_mode

# Toggle eco mode
haier-skill toggle bedroom eco_mode

# Toggle health mode
haier-skill toggle bedroom health_mode

# Toggle night mode
haier-skill toggle bedroom night_mode

# Toggle rapid mode
haier-skill toggle bedroom rapid_mode

# Toggle 10° heating
haier-skill toggle bedroom 10_degree_heating
```

### Get Device Info

```bash
# List all devices
haier-skill info all
# Output:
# bedroom: A35XCASHRA-MB
# living_room: A50XCASHRA-MB

# Info for specific device
haier-skill info bedroom
# Output:
# bedroom: A35XCASHRA-MB
```

## Usage in Scripts

### Bash Example

```bash
#!/bin/bash

# Nighttime routine
haier-skill set-mode bedroom cool
haier-skill set-temp bedroom 19
haier-skill toggle bedroom night_mode
haier-skill toggle bedroom silent_mode

# Set living room for guests
haier-skill set-temp living_room 22
haier-skill set-fan living_room auto
```

### Python Example

```python
import subprocess

def set_bedroom_temperature(temp):
    """Set bedroom temperature."""
    result = subprocess.run(
        ["haier-skill", "set-temp", "bedroom", str(temp)],
        capture_output=True,
        text=True
    )
    if result.returncode == 0:
        print("✓ Temperature set")
    else:
        print(f"❌ Error: {result.stderr}")

# Usage
set_bedroom_temperature(22)
```

## Error Handling

### Invalid Device

```bash
haier-skill set-temp kitchen 22
# ❌ Device 'kitchen' not found in configuration
```

**Fix:** Add device to config:
```json
{
  "devices": {
    "kitchen": "A50XCASHRA-MB"
  }
}
```

### Temperature Out of Range

```bash
haier-skill set-temp bedroom 5
# ❌ Temperature 5°C is below minimum 16°C
```

**Fix:** Use valid range (16°C - 32°C)

### API Connection Error

```bash
haier-skill status
# ❌ Failed to connect to hOn API
```

**Fix:** Check credentials and internet connection

### Confirmation Required

```bash
haier-skill power-off bedroom
# Confirm power off bedroom? (y/n)
```

Type `y` to confirm or `n` to cancel.

## Configuration Examples

### Minimal Configuration

```json
{
  "username": "you@example.com",
  "password": "your-password",
  "devices": {
    "bedroom": "A35XCASHRA-MB"
  }
}
```

### Full Configuration

```json
{
  "username": "you@example.com",
  "password": "your-password",
  "devices": {
    "bedroom": "A35XCASHRA-MB",
    "living_room": "A50XCASHRA-MB",
    "office": "A35XCASHRA-MB"
  },
  "rate_limit_delay": 1.0,
  "request_timeout": 60,
  "confirm_destructive": true
}
```

### Production Configuration with Rate Limiting

For automation that runs frequently:

```json
{
  "username": "automation@example.com",
  "password": "strong-password",
  "devices": {
    "bedroom": "A35XCASHRA-MB",
    "living_room": "A50XCASHRA-MB"
  },
  "rate_limit_delay": 2.0,
  "request_timeout": 30,
  "confirm_destructive": false
}
```

**Note:** Increase `rate_limit_delay` if running commands in a loop.

## Tips & Tricks

### Reusable Scripts

Create `~/.local/bin/bedroom-cool.sh`:

```bash
#!/bin/bash
haier-skill set-mode bedroom cool
haier-skill set-temp bedroom 22
haier-skill set-fan bedroom auto
haier-skill set-swing bedroom both
echo "✓ Bedroom set to cool mode"
```

Make executable and use:
```bash
chmod +x ~/.local/bin/bedroom-cool.sh
bedroom-cool.sh
```

### Cron Jobs

Cool bedroom before work:

```cron
# Cool bedroom at 6:30 AM every weekday
30 6 * * 1-5 /home/user/.local/bin/bedroom-cool.sh
```

### Rate Limiting for Automation

If running many commands quickly:

```bash
# Give 1 second between commands to avoid rate limits
for device in bedroom living_room; do
  haier-skill set-temp $device 22
  sleep 1
done
```

Or configure in settings:

```json
{
  "rate_limit_delay": 2.0
}
```

## Troubleshooting

### Commands Hang

**Symptom:** `haier-skill` command doesn't return  
**Cause:** Network issue or API timeout  
**Fix:** Check internet connection, increase timeout:

```bash
HAIER_REQUEST_TIMEOUT=60 haier-skill status
```

### Credentials Not Found

**Symptom:** "Invalid credentials" error  
**Cause:** Credentials not set  
**Fix:** Verify:

```bash
echo $HON_USERNAME
echo $HON_PASSWORD
# Or check ~/.claude/haier-skill.json
cat ~/.claude/haier-skill.json
```

### Devices Not Showing Up

**Symptom:** `haier-skill info all` returns no devices  
**Cause:** Devices not configured  
**Fix:** Add to config:

```json
{
  "devices": {
    "bedroom": "A35XCASHRA-MB"
  }
}
```

## See Also

- [README](../README.md) - Installation and quick start
- [ARCHITECTURE](./ARCHITECTURE.md) - How the skill works
- [SECURITY](./SECURITY.md) - Security considerations
