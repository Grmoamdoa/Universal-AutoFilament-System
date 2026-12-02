# Phone web app for multiple printers

Design discussion: October 20, 2026. The user asked whether a phone web app would help with multiple printers, including concurrent printing. Additional printers are hypothetical. The first-version route is a saved Mac project, iPhone spool scan, and creation/opening of an updated project copy. A local web prototype and saved-copy Orca adapter now exist for one X2D target. Actual iPhone PETG and TPU scan/pair/prepare/open requests reached the Mac; the TPU job was visually checked after the exact phone-created copy was explicitly reopened following an older-origin recovery load. Fresh phone PLA/PETG repeat checks, smoother cold-start recovery/confirmation, and multiple targets remain untested. The user has no physical spool or printer currently.

## Recommendation

Use a shared phone web app as the main interaction layer, with spool records, named printer targets, and the material selected for each next job. Keep the first implementation focused on an iPhone, one Mac, and one X2D, while making printer/job identity explicit from the start.

The web app coordinates selections. A Mac companion will prepare an updated copy of a saved project and open it for the user. The native GUI handoff is verified only for the bounded X2D baseline and material-slot update; broad project coverage remains unproven. See [SLICER-GUI-PROOF.md](SLICER-GUI-PROOF.md).

## Suggested phone flow

1. Open the dashboard and select a named printer, or scan a QR label attached to that printer to select it.
2. Select the intended slicer project/job and material slot. With one matching project, show it as the default; do not silently switch targets if that project changes.
3. Scan the spool label. Its shared record identifies the individual spool and resolves a compatible preset for the selected printer configuration.
4. Show a concrete action such as **Use black PLA for X2D / bracket project / material 1**.
5. Report whether the choice is recorded, awaiting the Mac, applied and verified in the slicer, or requires a manual step.

The reverse order also works: scan a spool, then choose a destination. Printer QR labels are optional shortcuts; spool labels remain independent of printer identity and do not need replacing when a spool moves.

## Information the dashboard should show

- A separate card for each configured printer and its next job/material selection.
- A named slicer project or job, associated desktop, and material slot for the pending action.
- Physical loaded-spool information only when explicitly recorded or obtained from an integration, with its source clear.
- Current printing/idle status only when a working telemetry source supplies it. Otherwise show status as unknown; a slicer-only integration does not establish printer state.
- Missing profile mappings or incompatible printer/nozzle configurations before applying a selection.

These are proposed capabilities. Do not present sample printer cards as detected hardware.

## Concurrent jobs

Each prepared or running job needs its own material selection. A scan for printer B must leave printer A's project and active job unchanged. A scan for printer A's next job should not rewrite the record for the job already printing.

Keep these facts separate:

| Fact | Example | Source |
| --- | --- | --- |
| Spool identity | Physical spool S-17 contains black PLA | Shared spool record |
| Planned material | S-17 / calibrated preset selected for bracket job on printer B | Phone request and slicer confirmation |
| Physical location | S-17 is loaded at printer B's external input | User declaration or verified device integration |
| Running job material | Printer A's current job used another spool/preset at preparation time | Job record; live printer state only if integrated |

The same material preset may be reused for many spools and printers where compatible. A particular physical spool cannot normally supply two independent printer inputs at once. Detect conflicting *physical loading* records without forbidding reuse of a preset or planning a later job.

Use stable identities for the destination desktop/project/job/slot. If a project closes or changes before a delayed selection is applied, require a fresh target selection rather than using whichever project is now active. Repeated taps or retrying a request should not create duplicate assignments. Confirm actual slicer application before reporting success, and allow correcting the chosen target.

## Hosting and existing foundations

For the first version, the web service and companion can run on the Mac, reachable over the local network. The Mac needs to be awake and the service available. If availability becomes important across several computers, move the shared service to an always-on local host while keeping a companion on each slicer computer. A cloud service is an option, not a requirement.

[Spoolman](https://github.com/Donkie/Spoolman) already provides a shared spool inventory, QR labels, an API, and multi-printer usage integrations. It remains a candidate inventory foundation. The proposed printer/project routing and live slicer selection are additional work.

A custom inventory store is also a viable candidate, especially if bundled with the Mac service. The custom phone interface does not require replacing Spoolman; it can sit above either store. Inventory choice is open, with tradeoffs recorded in [INVENTORY-OPTIONS.md](INVENTORY-OPTIONS.md).

## Next validation

The [local pilot](PROTOTYPE.md) now stores an editable SQLite spool catalog, including an online product record for a software-only, uncalibrated TPU preset, pairs remote browsers, registers one explicit saved-project target, creates material-specific copies, and requests opening them in app-owned Orca data. The native X2D GUI fixture, stale-request guards, and repeated-request handling were tested; current capability is intentionally one target. See the [TPU test record](ONLINE-MATERIAL-TEST.md).

The first real iPhone PETG scan reached the Mac. Its default geometry-import trap was corrected using Load All in app-owned Orca data, and the same phone-created copy was replayed successfully. The actual phone TPU handoff also reached the Mac; Orca later loaded an older-origin recovery artifact, then the exact TPU job was reopened and manually verified. Next test phone add/edit/label and alternating PLA/PETG, perform fresh phone PLA and PETG handoffs, and improve cold-start recovery/confirmation; then add two simulated printer/project contexts, verifying independent selections and accurate unavailable-desktop status. Physical calibration and printer checks await equipment. No cloud site is deployed.
