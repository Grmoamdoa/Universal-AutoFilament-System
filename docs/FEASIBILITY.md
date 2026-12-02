# Phone-scanned filament information for a slicer

Updated: October 20, 2026. The user clarified that scanned information should go to the **slicer**, and confirmed an **iPhone** and a **Mac** with OrcaSlicer and Bambu Handy. They are open to other slicers. The first printer will likely be an X2D without an AMS; an AMS may be added later.

## Conclusion and scope

A phone-scanned label can identify a spool from any brand and pass that identity to a computer, where an integration selects or imports a compatible filament preset in the slicer. The universal part is the spool identity and material record; each slicer needs a way to receive and apply the selection.

Printer firmware changes, direct printer communication, LAN-only mode, and an AMS are not prerequisites. The printer receives ordinary output from the slicer. Earlier research into X2D external-spool writes is retained as background, outside the first prototype.

Automatic selection in an already-open slicer is **not yet verified**. Importing a preset, running command-line slicing, and changing the active project's selected filament are different capabilities. The integration must match the desired desktop behavior.

## Proposed workflow

1. Register a spool once, including product, material, color, diameter, and compatible preset mappings.
2. Attach a QR label containing a stable spool URL/ID and readable material/color text. Each physical spool can retain its own identity.
3. Scan with a phone. A page resolves the spool and passes the selection to a paired desktop companion or slicer extension.
4. For the first version, the Mac service creates a copy of the registered saved project with the chosen material slot changed, then requests that Orca open it. Additional profile setup is reported when required.
5. Slice the model and send or transfer the job through the slicer's normal workflow.

For example, a record for black PLA from a particular manufacturer could map to a calibrated X2D preset. Scanning should select that preset and color in the chosen project, preserving unrelated model and process settings.

```mermaid
flowchart LR
    A[Spool QR label] --> B[Phone resolves spool]
    B --> C[Desktop companion or slicer extension]
    C --> D[Compatible preset in project]
    D --> E[Slice model]
    E --> F[Normal printer workflow]
```

A companion service on the desktop is one candidate for the phone-to-computer handoff; a supported slicer extension is another. A local Mac companion and responsive web interface are now implemented for the accepted saved-copy route; see [the prototype](PROTOTYPE.md). Apple's [QR scanning instructions](https://support.apple.com/en-us/102680) confirm the iPhone's Camera/Code Scanner can scan a URL and open it when tapped. The proposed first version therefore uses a web page without a dedicated iOS app, with the iPhone and Mac on the same reachable local network. NFC can be considered later.

## Material records and presets

A label can point to a record instead of containing every setting, allowing profile mappings to change without replacing the sticker. Keep individual spool identity separate from the shared filament product and its slicer presets.

Useful information includes product, material, color, diameter, and profile references. Temperature, cooling, flow ratio, maximum volumetric flow, and retraction should come from a compatible preset and any required calibration. One material may need different presets for different printers, nozzles, extruders, or build plates.

A material change after slicing requires preparing the job again from the model/project. A scan cannot retroactively correct all decisions in existing sliced output.

An online Siraya TPU Air listing is now represented by a fixed test record and derived Orca preset. The software-only mapping selectively ports source values over the installed Generic TPU preset; it is not a full manufacturer import or a calibrated recommendation. See [the provenance and GUI evidence](ONLINE-MATERIAL-TEST.md).

## Integration options and present result

| Mechanism | Potential result | Required verification |
| --- | --- | --- |
| Supported extension or API | Receive a selection and apply a preset | Availability in the chosen slicer/version |
| Preset import | Add a filament preset | Whether it also selects it in the intended project |
| Generated project or command-line workflow | Prepare a project/job using a profile | Project fidelity and resolved configurations |
| Desktop UI automation | Operate visible controls | Reliability across app updates and window state |

Bambu Studio documents full filament, machine, and process configuration loading through its [command-line interface](https://github.com/bambulab/BambuStudio/wiki/Command-Line-Usage). This supports investigating job preparation; it does not prove a phone event can change a preset in an existing GUI session. No live-control API is assumed.

macOS and iPhone are confirmed. OrcaSlicer is the provisional first target; Bambu Studio is the desktop alternative to evaluate, while Bambu Handy is the mobile app. With the user's authorization, Orca was updated from 2.3.2 to stable 2.4.2, including X2D definitions. See [the slicer compatibility findings](SLICER-COMPATIBILITY.md) and [update record](ORCA-UPDATE.md). The user accepted saved-project copies for the first version. A material-only native-project adapter is verified for a bounded X2D fixture. The online Siraya TPU Air example has been exercised through an actual iPhone handoff and visually checked in the Mac GUI after explicitly reopening the phone-created job following an older session-recovery load. Fresh iPhone handoff checks for PLA and PETG remain; recovery behavior and app confirmation remain manual. The user has no spool or printer, so physical validation is deferred. See [the online test](ONLINE-MATERIAL-TEST.md); direct mutation of the open project is later work.

## Existing foundations

| Project | Existing contribution | Relevance |
| --- | --- | --- |
| [Spoolman](https://github.com/Donkie/Spoolman) | Individual spool inventory, REST API, QR labels | Candidate database; desktop/slicer handoff remains custom work |
| [OpenPrintTag](https://github.com/OpenPrintTag/openprinttag-specification) | Open material-data format and tooling | Candidate for later NFC interoperability |
| [OpenTag3D](https://opentag3d.info/spec.html) | Another open tag specification | Evaluate before choosing NFC encoding |
| [OpenSpool](https://github.com/spuder/OpenSpool) | NFC reader and Bambu printer metadata integration | Related prior art; direct-printer path is outside the first prototype |

Use QR first. NFC can later open the same URL or carry an open material payload. Manufacturer barcodes may identify a product rather than an individual spool; an unregistered code does not inherently reveal a calibrated preset.

Spoolman is optional. Our app's printer/project routing and preset-resolution logic remain custom under either inventory choice. A project-specific store may fit integrated Mac packaging and explicit profile/calibration relationships better; Spoolman saves existing inventory and integration work. See [the inventory options](INVENTORY-OPTIONS.md). The user has asked about tradeoffs and has not selected either approach.

Spoolman's default service lacks authentication according to its documentation. Use a trusted local network or authenticated access, stable label URLs, and pairing credentials stored separately from labels.

## Portability

The same labels can serve different printer brands through their slicer profiles, including printers using only SD/USB files. Slicer integrations replace direct printer adapters as the main portability work. Material, diameter, temperature, and feeder constraints still apply.

An AMS added later introduces project material/slot mapping without requiring a different label system.

For multiple printers, use the phone web app as a shared dashboard with separate printer/job targets. A scan should name the destination desktop, project/job, printer configuration, and material slot; it should not affect whichever slicer window happens to be active. Physical spool location and a running job's material remain separate from a planned next-job selection. The current prototype names its one X2D target and saved-project identity explicitly. Multiple targets and physical loading/current-job records remain proposed functionality. See [the multiple-printer workflow](MULTI-PRINTER-WORKFLOW.md).

## Firmware investigation retained as background

The supplied `offline-ota-x2d_v01` directory is a compiled update package. Its manifests identify version **01.02.00.00** and model **N6**, consistent with the official [X2D machine definition](https://github.com/bambulab/BambuStudio/blob/master/resources/profiles/BBL/machine/Bambu%20Lab%20X2D.json).

All 21 manifest-listed payload hashes matched. This establishes consistency with the supplied manifest, not vendor authenticity; signatures were not verified. Nothing was executed, decrypted, modified, or flashed.

| Filament table | Entries | Generic entries |
| --- | ---: | ---: |
| 0.2 mm | 31 | 9 |
| 0.4 mm | 74 | 27 |
| 0.6 mm | 75 | 27 |
| 0.8 mm | 75 | 27 |

The tables contain identifiers, material types, temperature ranges, density, hardness requirements, and drying fields. They are not complete slicer presets. See [firmware-inspection.json](firmware-inspection.json) for unchanged evidence.

Earlier research found editable external-spool information and Developer Mode in the [X2D manual](https://csm.bblcdn.com/hub/7c58718aaa2e40edab56efb87419a96a.pdf), plus an `ams_filament_setting` message with virtual-tray handling in [Bambu Studio source](https://github.com/bambulab/BambuStudio/blob/master/src/slic3r/GUI/DeviceManager.cpp). Custom writes on an actual X2D were never tested. These findings matter only if direct printer synchronization is added later.

## Prototype acceptance criteria

- A scan resolves the correct spool and reaches the paired desktop.
- The intended project/material slot visibly uses the correct compatible preset and color.
- Missing profiles and unavailable desktops are reported accurately.
- Import alone is not reported as successful active-project selection.
- Unrelated project settings are preserved; material changes require reslicing.
- Scanning does not start a print or heat a nozzle.

See [PLAN.md](../PLAN.md) for progress and next steps.
