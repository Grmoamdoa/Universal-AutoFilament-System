# macOS slicer compatibility and phone handoff

Updated October 20, 2026. Orca was subsequently updated and launch-verified with the user's authorization; see [the update record](ORCA-UPDATE.md). A partial GUI project roundtrip is recorded in [SLICER-GUI-PROOF.md](SLICER-GUI-PROOF.md). No printer was connected or used to print.

## User environment

The user has an iPhone and a Mac with OrcaSlicer, reports Bambu Handy, and is open to changing slicers. The likely first printer is an X2D without an AMS. Bambu Handy is the mobile app; Bambu Studio is the desktop slicer. Bambu describes their roles in its [software overview](https://cdn1.bambulab.com/trust-center/file/bambulab-security-whitepaper-en.pdf).

Initial read-only inspection found `/Applications/OrcaSlicer.app` at **2.3.2**, without bundled X2D machine filenames. The user then authorized updating it. The installed app now reports **2.4.2** and contains the X2D model plus four nozzle-specific machine definitions. Bambu Studio was not found among matching apps at the inspected standard Applications locations; that does not prove it is absent elsewhere.

## Current Orca X2D support

The official [X2D support PR](https://github.com/OrcaSlicer/OrcaSlicer/pull/13388) was merged May 9, 2026. It added printer, machine, process, and filament definitions plus dual-nozzle handling. The [2.4.0 release notes](https://github.com/OrcaSlicer/OrcaSlicer/wiki/release_2_4_0_alpha) describe this support, and the [stable 2.4.2 X2D definition](https://github.com/OrcaSlicer/OrcaSlicer/blob/v2.4.2/resources/profiles/BBL/machine/Bambu%20Lab%20X2D.json) confirms it is included in a released version.

GitHub's latest stable release resolves to [2.4.2](https://github.com/OrcaSlicer/OrcaSlicer/releases/tag/v2.4.2) at this check. That release is now installed and verified. Profile/slicing support does not guarantee every network-control feature on every X2D firmware.

## Handoff capabilities

| Candidate | Established by documentation | Still unverified |
| --- | --- | --- |
| OrcaSlicer | [CLI loading and job preparation](https://github.com/OrcaSlicer/OrcaSlicer/wiki/cli_mode), including filament configurations; isolated GUI handoffs visibly changed PLA to PETG and opened saved updated copies, including an actual iPhone TPU handoff with manual GUI readback after reopening the prepared job | Fresh phone PLA/PETG checks, smoother cold-start recovery/confirmation, arbitrary custom-project coverage, and physical printer validation |
| Bambu Studio | [CLI loading of full filament/machine/process configurations](https://github.com/bambulab/BambuStudio/wiki/Command-Line-Usage) | The same live GUI selection behavior |

The [Orca plugin host documentation](https://github.com/OrcaSlicer/OrcaSlicer/wiki/host) characterizes its host API as read-only. This development documentation is not evidence that plugin facilities exist in stable 2.4.2 or that they permit changing presets. The installed app registers an `orcaslicer` URL scheme, but a registered scheme alone does not establish a filament-selection command.

No documented supported live preset-selection interface was established in this investigation. This is not an exhaustive proof that an undocumented mechanism cannot exist. Importing a preset, opening an updated saved project, and selecting a preset in an existing project remain distinct behaviors. The first version targets the saved-project workflow; active-project mutation is not a release gate.

A version-specific audit of [v2.4.2 instance handling](https://github.com/OrcaSlicer/OrcaSlicer/blob/v2.4.2/src/slic3r/GUI/InstanceCheck.cpp) confirms that forwarded arguments are filtered into existing file paths and supported open/download URLs. The --load-filaments option is applied in the [CLI processing path](https://github.com/OrcaSlicer/OrcaSlicer/blob/v2.4.2/src/OrcaSlicer.cpp), rather than forwarded as a live GUI selection command. In an isolated GUI experiment, the native binary's --datadir TEST FILE launch opened a GUI; strict CLI parsing rejected --single-instance. Test-only app.single_instance=true forwarded a second launch when both used the same datadir, but the sender exited 255 even though the isolated GUI received the file. Therefore its exit status alone cannot establish that the handoff was applied. See [the GUI proof](SLICER-GUI-PROOF.md).

## Provisional recommendation

Use Orca on macOS as the first research target, given the existing installation and the project's aim to cover other printer brands. Keep the QR/spool record independent of the slicer so another adapter can be added later. This is an architectural recommendation, not a user commitment or a claim that Orca already exposes the required control API.

The prepared-project CLI experiment passes its CLI-to-CLI checks, but its nondefault process values reset on native GUI loading. The prototype instead adapts a native saved project’s material arrays without CLI re-export. With the matching BBL vendor bundle present, its bounded X2D fixture visibly retains the plate, layer height, other material, and model while selecting PETG. See [the GUI results](SLICER-GUI-PROOF.md) and [the runbook](PROTOTYPE.md).

## iPhone entry point

Apple documents [scanning QR codes with Camera or Code Scanner](https://support.apple.com/en-us/102680): the user scans and taps the detected link. Use this built-in entry point for the first version; no dedicated iOS app is required for opening the spool page.

Proposed flow: label URL opens the spool record, the user sends its selection to an explicit printer/project/material slot on the paired Mac, and the Mac companion applies the material through the chosen slicer integration. For several printers, use separate targets rather than a global selected filament or the frontmost app window. The Mac service must be running and reachable by the iPhone; begin on the same local network with a stable address. Opening a label remains read-only, as previously planned. The local Mac interface, editable SQLite spool catalog, saved-project adapter, Orca opening, LAN-address pairing, and phone-sized Chrome layout are tested. Actual iPhone PETG and TPU scans, pairing, preparation, and open requests are verified. Actual phone-based spool add/edit/label has not yet been tested. The initial geometry-import default was fixed in app-owned Orca data, and the exact phone-created copies were opened and checked. During the TPU handoff Orca later loaded a recovery artifact with the older project's origin; the exact dialog choice is unknown, and the TPU job was explicitly reopened and manually verified. The derived Siraya TPU Air profile is software-only, uncalibrated, and not a full manufacturer import. Fresh iPhone PLA/PETG repeats and smoother recovery/confirmation handling are next. The user currently has no spool or printer, so physical validation is deferred. See [the online material test](ONLINE-MATERIAL-TEST.md) and [the proposed multiple-printer workflow](MULTI-PRINTER-WORKFLOW.md).

Optional NFC is later work. Apple documents [NFC-triggered Shortcuts automations](https://support.apple.com/en-gb/guide/shortcuts/apd602971e63/ios), but exact tag/device behavior needs checking for the user's model/iOS before selecting that route. Do not assume mobile Web NFC support or require per-spool Shortcuts setup for the initial QR workflow.
