# Security Considerations

## API Usage & Legal

This skill uses the **reverse-engineered hOn API**. Important implications:

### Legal Status
- **Not official**: Haier does not publish this API
- **TOS violation**: Using it violates hOn terms of service
- **Legal risk**: Haier sent takedown notices in Jan 2024 (eased after dialogue)
- **Personal use only**: Using for commercial purposes is NOT recommended

### Risk Assessment

| Risk | Impact | Mitigation |
|------|--------|-----------|
| API changes | Skill stops working | Monitor pyhOn library for updates |
| Rate limit blocks | Credentials locked | Rate limiter prevents excessive calls |
| Credential leak | Account compromise | Never log credentials, use env vars |
| Unauthorized access | AC control abuse | Confirmation gates on destructive actions |

### Recommendations

1. **Use personal accounts only** - Don't share credentials
2. **Enable rate limiting** - Default 0.5s between calls
3. **Confirm destructive actions** - Defaults to `true`
4. **Monitor Haier's stance** - They may formally support integrations
5. **Keep credentials in env vars** - Never commit to git

## Credential Management

### Safe Practices

✅ **Do This:**
```bash
# Set credentials in environment
export HON_USERNAME="your-email@example.com"
export HON_PASSWORD="your-password"

# Or use .env file (gitignored)
echo "HON_USERNAME=your-email" > .env
echo "HON_PASSWORD=your-password" >> .env
```

❌ **Don't Do This:**
```bash
# Don't commit credentials
git add .claude/haier-skill.json  # WRONG if it contains passwords

# Don't pass in command line
haier-skill --password "secret123"  # WRONG

# Don't log credentials
logger.info(f"Username: {config.username}")  # WRONG
```

### Configuration Files

**`.claude/haier-skill.json`** (Repo-specific, gitignored)
- Can contain device names
- Should NOT contain passwords
- Safe to commit device config

**`~/.claude/haier-skill.json`** (User-wide, local only)
- Can contain credentials
- Never shared or committed
- Protected by user filesystem permissions

**Environment Variables** (Highest priority)
- Can override config files
- Perfect for CI/CD
- No file access needed

## API Rate Limiting

### Why It Matters

Haier complained that the Home Assistant plugin was making "substantial AWS calls" that triggered their billing alerts. To be a good citizen:

1. **Default delay**: 0.5 seconds between calls
2. **Configurable**: `HAIER_RATE_LIMIT_DELAY` environment variable
3. **Enforced**: Every API call waits

### Example Impact

```
Command: haier-skill set-temp bedroom 22
- Delay: 0.5s (rate limiter waits)
- Call: Set temperature
- Response: Instant

Command sequence:
- haier-skill set-temp bedroom 22  (0.5s delay)
- haier-skill set-mode bedroom cool (0.5s delay)
- Total: ~1 second for 2 operations
```

### Recommended Settings

| Use Case | Rate Limit | Reasoning |
|----------|-----------|-----------|
| Manual commands | 0.5s (default) | User waiting for response |
| Automation loops | 1.0-2.0s | Prevent overwhelming API |
| CI/CD checks | 0.1s (fastest safe) | Minimal overhead |

## Temperature Bounds

Temperature is validated at two levels:

### Guardrails Layer
```python
MIN_TEMP = 16°C   # Below this is dangerous
MAX_TEMP = 32°C   # Above this wastes energy
```

### CLI Layer
```bash
haier-skill set-temp bedroom 22  # ✓ Valid
haier-skill set-temp bedroom 5   # ❌ Error: below minimum
haier-skill set-temp bedroom 50  # ❌ Error: exceeds maximum
```

## Confirmation Gates

Destructive actions can require confirmation:

### Enabled (Default)
```bash
haier-skill power-off bedroom
# Would show: "Confirm power off bedroom? (y/n)"
```

### Disabled
```bash
HAIER_CONFIRM_DESTRUCTIVE=false haier-skill power-off bedroom
# Executes immediately without confirmation
```

### Destructive Actions
- `power_off` - Turns unit off
- `reset_to_defaults` - Resets all settings
- `schedule_delete` - Deletes scheduled tasks

## Data Handling

### What Data Is Collected

The hOn API uses these data:
- Device IDs and names
- Current temperature settings
- Operating mode and fan speed
- Status flags (on/off, error codes)
- Ambient temperature readings

### Haier's Data Policy

This skill sends NO data directly to Haier that you don't send via the official app. It uses the same API endpoints as the official hOn app.

However, Haier will see:
- API requests from your account
- Temperature and mode changes
- Regular status queries

This is identical to using the official app.

## Future Security Improvements

- [ ] Credential caching/encryption
- [ ] Rate limit per-device configuration
- [ ] Audit logging of all commands
- [ ] Two-factor authentication support
- [ ] IP-based access control
- [ ] Command signature verification

## Reporting Security Issues

If you discover a security issue:

1. **Do NOT** open a public GitHub issue
2. **Email** directly to the maintainer
3. **Include** reproduction steps
4. **Wait** for response before disclosing

Security issues will be patched promptly.
