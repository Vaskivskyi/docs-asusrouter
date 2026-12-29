# Exporting data

`asusrouter.tools.export`

Convert any data of the library to plain values or JSON: models, enums, identifiers and collections of them.

```python
to_plain(value, *, level: ARSecurityLevel = ARSecurityLevel.SANITIZED) -> Any
to_json(value, *, level: ARSecurityLevel = ARSecurityLevel.SANITIZED, **kwargs) -> str
```

```python
from asusrouter.modules.wan import ARWanSourceUniversal
from asusrouter.tools.export import to_json, to_plain

data = await router.async_fetch_data(ARWanSourceUniversal)
wan = to_plain(data[ARWanSourceUniversal])
text = to_json(data[ARWanSourceUniversal], indent=2)
```

| Value | Result |
|---|---|
| Model object | `dict` keyed by the field names. Properties are not included |
| `dict` | `dict` with string keys |
| `list`, `tuple` | `list` |
| `set`, `frozenset` | Sorted `list` |
| String enum | Its value |
| Any other enum | Its name in lowercase |
| `datetime`, `date`, `time` | ISO 8601 string |
| `timedelta` | Seconds |
| Sensitive value | Rendered at `level`, see [Security](../core/security.md) |

`to_json` passes the other arguments to `json.dumps`.

With the default level, identifiers are masked and secrets are redacted. A higher level can put passwords in the result as plain text.
