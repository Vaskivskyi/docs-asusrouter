# Security

## Credentials

Home Assistant stores the username and password of an entry in plain text in `.storage/core.config_entries` of the configuration folder, the same as for every integration. The integration needs the password at every login to the device, so it cannot be stored as a hash.

Anyone who can read the configuration folder or a backup of it can read the credentials. Protect the configuration folder and the backups the same way as the access to the device itself.

## Diagnostics

The diagnostics download of an entry contains the device model, firmware and the data read from the device. Identifiers such as MAC and IP addresses are masked. Hostname, credentials, serial numbers, names, SSIDs, usernames, passwords and keys are redacted.
