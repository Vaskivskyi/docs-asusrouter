# Credentials

`asusrouter.modules.credentials`

Change the login of the router.

## Actions

### `ARCredentialsAction`

All arguments are keyword-only. At least one is required.

| Argument | Type | Description |
|---|---|---|
| `new_username` | `str | None` | New username |
| `new_password` | `str | None` | New password |

```python
from asusrouter.modules.credentials import ARCredentialsAction

result = await router.async_run_action(
    ARCredentialsAction(new_password="new-password")
)
```

On success, the instance stores the new credentials and logs in again. The new login is accepted by the device a few seconds after the change. Up to 3 attempts are made, 5 s apart. If the device refuses the new login, an error is logged: the new credentials are stored, so connect again later.

On failure, the stored credentials are not changed.

### Validation

The change is checked before it is sent. An invalid change returns `success=False` and logs the reason:

- Username: at least 2 characters, starts with a letter or digit, then letters, digits, `-` or `_`. Not `anonymous`, `guest` or `root`
- Password: printable ASCII characters only, not starting or ending with `"`, at least 5 characters
- Both: not empty and not longer than the device limit (32 by default)
- The resulting username and password differ

On devices with the `SECURE_DEFAULT` capability, the password also needs at least 10 characters, a letter, a digit and a special character, and no repeated consecutive characters.

`validate_credentials(...)` runs the same checks and returns the first error, or `None`.

## Support

Devices with the `CHPASS` capability in `CREDENTIALS_CAPABILITIES` change the login through the current method, which checks the current password. Other devices use the method of older firmware.
