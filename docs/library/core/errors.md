# Errors

All errors are subclasses of `AsusRouterError` from `asusrouter.error`.

| Error | Raised when |
|---|---|
| `AsusRouterAccessError` | The device refused the request. `error` holds the reason as `ARAccessError`, `timeout` the remaining lock time in seconds for `TRY_AGAIN` |
| `AsusRouterConnectionError` | The device cannot be reached |
| `AsusRouterTimeoutError` | The request timed out |
| `AsusRouterSSLCertificateError` | The HTTPS certificate cannot be verified. Raised as the cause of `AsusRouterAccessError` |
| `AsusRouterFallbackError` | No fallback option is left |
| `AsusRouterFallbackForbiddenError` | Fallback from HTTPS to HTTP is blocked by `STRICT_SSL` |
| `AsusRouterFallbackLoopError` | Fallback would retry a combination that already failed |
| `AsusRouterRequestFormatError` | The device rejected the request format |

`AsusRouter404Error` (an endpoint the device does not have) and `AsusRouterLogoutError` (the device confirms a logout) are handled inside the library and are not raised to your code.

`ARAccessError` (from `asusrouter.modules.common.access`) values you are most likely to see:

| Value | Meaning |
|---|---|
| `CREDENTIALS` | Wrong username or password |
| `TRY_AGAIN` | Too many failed logins, the device is locked for `timeout` seconds |
| `CAPTCHA` | The device requires a captcha to log in |
| `RESET_REQUIRED` | The device is locked and requires a factory reset or another method from the official Asus manual |
| `AUTHORIZATION` | The session expired |

An expired session is handled by the library: it reconnects and repeats the request once.

!!! warning "Refused credentials"
    After the device refused the credentials, the library does not send any new login with them and raises `AsusRouterAccessError` with `CREDENTIALS` right away. Repeated failed logins lock the device. Create a new instance with the correct credentials.
