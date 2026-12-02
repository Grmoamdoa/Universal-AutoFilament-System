# OrcaSlicer update record

October 20, 2026. The user explicitly authorized trying an Orca update while away.

## Installed result

- Updated `/Applications/OrcaSlicer.app` from **2.3.2** to **2.4.2** using the [official stable GitHub release](https://github.com/OrcaSlicer/OrcaSlicer/releases/tag/v2.4.2).
- Used the universal macOS disk image on this arm64 Mac.
- Download SHA-256 matched GitHub's published asset digest: `e15e7bb1b66214ec6e96b169b388004179c4f5f705effcdaf8c80d4992ee0366`.
- macOS code-signature verification passed; Gatekeeper accepted the app as a notarized Developer ID application.
- The installed resources include the X2D model plus 0.2, 0.4, 0.6, and 0.8 mm machine definitions.
- The app opened successfully. CLI help also reported OrcaSlicer 2.4.2 and exited successfully using a separate --datadir under .local/slicer-spike.

No printer was connected, heated, moved, loaded, or started. No user project was opened or modified.

## Backups and data checks

Backups and verification JSON files are stored in the Git-ignored directory:

`~/Downloads/Universal-AutoFilament-System/.local/orca-update/2026-10-20/`

The backup subdirectory contains a copy of the old app, the original replaced app at `backup/OrcaSlicer-original-2.3.2.app`, the pre-update OrcaSlicer Application Support directory, and the app preference plist.

Before first GUI launch, all 918 regular files in the live Application Support tree matched the backup. After launch, all 15 saved user-preset files still matched the backup. The app may update its own caches/configuration during normal first launch; no manual profile edits, cloud login, or profile migration were performed.

## Launch observations

The app offered an optional 2.5.0-alpha download; it was canceled, leaving stable 2.4.2 installed. An informational notice explained that profile synchronization moved to Orca Cloud. The notice was dismissed without signing in or migrating anything.

One normal quit attempt stalled after the notices were dismissed. The empty app process launched for verification was closed with SIGTERM. No unsaved project was involved. This is a recorded launch/exit observation, not a diagnosis of a general Orca defect.

## Next

The isolated [CLI experiment](SLICER-SPIKE.md) and a later [native saved-project web prototype](PROTOTYPE.md) now exist. The latter visibly opened updated material copies in its own Orca data while the 15 saved user-preset files still matched backup. Live in-place mutation remains future work. Actual iPhone PETG and TPU handoffs have reached the Mac; the geometry-import default was corrected in app-owned Orca data. During the TPU handoff, Orca later loaded a recovery artifact with the older project as its origin, then the exact phone-created job was reopened and manually checked. Fresh phone PLA/PETG checks and smoother recovery/confirmation handling remain; see [PLAN.md](../PLAN.md).
