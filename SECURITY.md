# Security

## Reporting an issue

Do not post SakuraFrp tokens, Remote V2 keys, complete `config.json` files,
tunnel credentials, public connection addresses, or unredacted logs in a
public issue.

When reporting a problem, include the macOS version, CPU architecture,
SakuraLauncher version, `natfrp-service` version, the command that failed, and
only redacted log excerpts.

## Trust boundary

The installer verifies the official bundle identity and pinned payload before
copying it. It then ad-hoc signs only the private extracted copy to remove the
App Sandbox metadata that is incompatible with the tested LaunchDaemon context.
The network-facing service runs as the selected non-root user.
