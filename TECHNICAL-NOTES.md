# Technical notes

## Linux baseline

The official Linux arm64 archive for `natfrp-service` 3.1.8 contains only:

```text
natfrp-service   statically linked aarch64 ELF
frpc             statically linked aarch64 ELF
```

Linux runs `natfrp-service --daemon` under systemd and stores configuration relative to its working directory. The documented default is the FreeDesktop configuration directory; server installations commonly use `/etc/natfrp`.

## macOS 3.2.0 bundle structure

```text
SakuraLauncher.app
├── Contents/MacOS/SakuraLauncher
├── Contents/MacOS/natfrp-service.app
│   └── Contents/MacOS
│       ├── natfrp-service
│       └── frpc
└── Contents/Library/LoginItems/BootAgent.app
```

Observed metadata:

- Outer bundle ID: `com.natfrp.launcher.ui`
- Core bundle ID: `com.natfrp.launcher`
- Core executable: `natfrp-service`
- Core version: `3.1.8`
- Bundled frpc: `0.51.0-sakura-14`
- Developer Team ID: `C78T4CMK47`
- Core `LSBackgroundOnly`: `true`
- Core entitlements:
  - App Sandbox
  - app group `com.natfrp`
  - network client
  - network server

Static inspection of the current GUI and BootAgent shows both use `NSWorkspace.openApplication(at:configuration:completionHandler:)` for `Contents/MacOS/natfrp-service.app`. For a direct headless invocation, the core's built-in help explicitly requires `--daemon`; its default config argument is `config.json` relative to the working directory.

## LaunchDaemon compatibility layer

The core service is closed-source and SakuraFrp explicitly says its generic CLI/environment-variable documentation does not apply to macOS. The vendor copy contains App Sandbox metadata, which is not appropriate for a system LaunchDaemon and caused a `secinitd` execution-context trap. The installer verifies the vendor identity and pinned payload before ad-hoc signing only the extracted private copy without App Sandbox metadata.

The Darwin initialization code requires `HOME` to look like an app container and also requires the `com.natfrp` group-container cache. The private runtime therefore mirrors both directory shapes under `/Library/NatFrp/UserHome`. This root is intentionally short because the core binds `l.sock` in the group cache and macOS limits Unix-domain socket path length.

The resulting daemon has been verified after a reboot without logging in: the core logged in, Remote Management V2 connected, and the configured TCP tunnel started successfully.

The package intentionally requires an already initialized official config and never synthesizes Remote V2 cryptographic fields.
