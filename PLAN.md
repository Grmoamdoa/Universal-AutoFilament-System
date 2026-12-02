# Project plan

Updated: October 31, 2026, after the UI inventory and three concept design studies. The actual iPhone/Orca handoff evidence below remains dated October 21.

## Intended outcome

Attach a label to an individual filament spool, scan it with a phone, and create or open an updated copy of a saved desktop slicer project using the corresponding filament preset. The first printer will likely be an X2D without an AMS; an AMS may be added later. Direct printer synchronization is optional future work.

The devices are an iPhone and a Mac. OrcaSlicer is the provisional first integration target, with Bambu Studio as an alternative. The user has not committed to a slicer; Bambu Handy was also mentioned and is the mobile app.

Design the shared phone interface to support separate printer/job targets from the start. Multiple printers are a hypothetical future setup, not confirmed hardware. The first pilot remains one X2D. Record planned slicer selections separately from physical spool loading and any job already printing.

Orca 2.4.2, the local phone-paired web service, editable SQLite catalog, and native-project adapter are in place. On October 21 the actual iPhone edited the existing Voxel PLA-CF software-test record to revision 2, selected the installed Generic PLA-CF @BBL X2D 0.4 nozzle choice, and prepared/open-requested a new project; all phone requests returned HTTP 200. Manual Orca inspection verified the exact prepared title, blue PLA-CF material 1, Generic vendor, material type PLA-CF, 1.75 mm, 0.95 flow, 220 °C initial/normal, 12 mm³/s maximum flow, Textured PEI at 55 °C, unchanged orange PLA Basic second material, X2D 0.4 mm/no AMS, and 0.21 mm layer height. The archive audit found only project_settings.config changed, with 13 of 14 ZIP members byte-identical and unchanged nonmaterial settings and other material slot. The user subsequently confirmed this inspected CF job in the app; its saved status is **User confirmed**. The installed profile is an uncalibrated generic starting point, not Voxel-specific; no physical spool calibration or print is evidenced. Thirty-one checks pass (9 adapter, 14 service, 8 spool store); Node syntax passes. Fresh phone PLA/PETG and phone create/archive/restore remain pending. See docs/PROTOTYPE.md and docs/prototype-proof.json.

## Proposed working defaults

- Start with iPhone, Mac, OrcaSlicer, one X2D configuration, and one material slot.
- Use a disposable slicer project and two known compatible presets. A printer connection or physical print is not required for the first handoff experiment.
- Start local on the home network with a few project-owned sample records. Do not make a full inventory platform or Spoolman installation a prerequisite.
- Use QR labels first, with identities independent of printer and inventory provider.
- Use the accepted saved-project workflow: register a native saved project, prepare an updated copy, and explicitly open it in Orca. Live in-place mutation is later work.
- Include explicit printer/project/material-slot identity immediately. NFC, AMS, remote hosting, and live printer monitoring remain later work.

These are recommended defaults, not permanent commitments to a slicer or database.

## Completed investigation

- [x] Confirmed the first printer context: likely X2D, no AMS; possible AMS later.
- [x] Confirmed the intended destination: the slicer, rather than direct printer assignment.
- [x] Updated the architecture and priorities to match that clarification.
- [x] Reviewed Spoolman for spool records and QR labels, plus open NFC formats.
- [x] Identified Bambu Studio's documented command-line configuration loading as a candidate for preparing jobs. This does not establish control of an already-open slicer window.
- [x] Inspected the supplied firmware without modification: model N6, version 01.02.00.00, four filament tables, and 21 matching payload hashes. This background research is not a prerequisite for the clarified workflow.
- [x] Preserved firmware evidence and earlier printer-interface findings in the feasibility report and inspection JSON.
- [x] Confirmed macOS and the user's openness to OrcaSlicer or another slicer.
- [x] Read installed OrcaSlicer app metadata: version 2.3.2, with no bundled X2D machine filenames found. No user presets or app settings were modified.
- [x] Verified official Orca X2D support was merged and is included in stable 2.4.2; recorded primary sources in docs/SLICER-COMPATIBILITY.md.
- [x] Reviewed documented CLI and plugin-host interfaces. No supported active-project filament selection interface was established; CLI loading is a separate workflow.
- [x] Confirmed iPhone and checked Apple's documentation for built-in QR scanning. The proposed first phone entry point is Camera/Code Scanner plus opening the label URL, without a dedicated iOS app.
- [x] Evaluated a phone web app as the shared interaction layer for several printers. Recorded target selection, concurrent-job separation, optional printer QR labels, and delivery/readback behavior in docs/MULTI-PRINTER-WORKFLOW.md.
- [x] Compared Spoolman inventory reuse with a purpose-built local store: workflow ownership, profile relationships, Mac packaging, extensibility, optional authentication, and maintenance. Recorded the open decision in docs/INVENTORY-OPTIONS.md; no store has been selected or installed.

- [x] Defined prototype stages and pass criteria. The first implementation task is the slicer feasibility spike.
- [x] User authorized an Orca update while away. Updated /Applications/OrcaSlicer.app from 2.3.2 to official stable 2.4.2 after SHA-256, code-signature, and notarization checks; preserved the old app and settings.
- [x] Verified 2.4.2 launches, contains five X2D machine/model JSON files, and returns CLI help with an isolated data directory. The 15 saved user-preset files matched backup after launch. One normal GUI quit stalled; closed the empty verification process with SIGTERM and recorded it in docs/ORCA-UPDATE.md.
- [x] Audited v2.4.2 source: existing-instance forwarding accepts project/model files and open URLs, but does not forward --load-filaments into a running GUI. Prepared-project loading is a candidate partial path, not proof of live preset selection.
- [x] Implemented scripts/probe_slicer_cli.py and verified a prepared-project route: generate/slice PLA, reopen with PETG and reslice, retaining the mesh, effective placement, and checked machine/process settings. Nondefault 17% infill and 3-wall sentinels survive. See docs/SLICER-SPIKE.md and docs/slicer-cli-proof.json.

## Stage 1: prove saved-project Mac-to-slicer handoff

- [x] Install and verify an Orca build with X2D support: stable 2.4.2 is now installed.
- [x] Prepare an isolated CLI fixture: self-authored 20 mm cube and separate data/configuration under .local/slicer-spike/cli-proof. No user project was changed.
- [x] Test Orca 2.4.2 GUI preset selection and saved-project roundtrip in isolated data. The visible material change and unsaved-change guard worked. The roundtrip changed the plate from Textured PEI to High Temp and expanded the filament array from one entry to two; see [GUI proof](docs/SLICER-GUI-PROOF.md).
- [x] Select the first-version interaction: save a project on Mac, scan the spool on iPhone, then create/open an updated copy. Live mutation of the current project is not a first-release gate.
- [x] Record fixture configuration: Orca 2.4.2, X2D 0.4 mm, Textured PEI Plate, Bambu PLA Basic and Bambu PETG HF 0.4 mm presets. This does not establish the user's physical hardware setup or calibrate real filament.
- [x] Resolve the fixture context: install the matching BBL vendor registry in app-owned test data; this removes the relative-E warning and retains the Textured PEI plate. X2D GUI projects have two native material entries. CLI-generated process overrides did not survive GUI loading reliably, so the pilot accepts native GUI-saved unsliced projects instead.
- [x] Build the local service and explicit saved-project/material-1 adapter. Keep prepared, open requested, and user-confirmed states distinct. Never infer application from a launcher exit code.
- [x] Verify the bounded native X2D fixture: all archive member contents except project_settings.config are identical, nonmaterial settings and the untouched material slot are preserved, and the GUI shows PETG/blue, PLA/orange, Textured PEI, and 0.21 mm layer height. General project coverage and real filament calibration remain later validation.
- [x] For the CLI route, reslice the disposable model and verify expected embedded preset IDs, types, temperature settings, nonempty G-code, and retained geometry/process values. Both real CLI calls exit 0. This is separate CLI evidence; the prototype adapter edits a native saved project without CLI re-export.

**Deliverable:** a reproducible demonstration, disposable project, working adapter/harness if viable, and a short result record. No heating, motion, or print start is required.

**Decision checkpoint:** the local saved-project prototype is implemented. The earlier real iPhone scan reached the Mac. A resulting geometry-import trap was fixed by using Load All in app-owned Orca data; the phone-prepared copy was replayed and checked. The actual iPhone Siraya TPU Air handoff has now reached the GUI and was visually verified after saving the recovered current state and explicitly reopening the exact phone-created job. An older session-recovery project appeared after the phone job loaded; logs show the order and older project origin, but not the dialog text or choice. Next are fresh iPhone handoffs for PLA and PETG, plus a smoother cold-start recovery/confirmation flow. Keep live active-project selection as later work.

## Stage 2: one complete iPhone scan

- [x] Add a Python HTTP/SQLite local service with an explicit X2D project target, paired phone sessions, PLA/PETG factory plus software-test preset mappings. The Siraya TPU Air entry is an online product test record, not owned inventory; this temporary store does not settle the full inventory-provider decision.
- [x] Produce QR labels and stable IDs for the three initial test records. The current URL uses the Mac’s LAN IP; a stable host address/label migration strategy is still needed for lasting labels.
- [x] On the actual iPhone, open the PETG sample label, pair, prepare a copy, and send its open request. Server evidence confirms each request. The initial Orca default imported geometry; Load All now prevents that trap and the exact phone-created copy was replayed successfully on the Mac.
- [x] On the actual iPhone, scan the Siraya TPU Air label, pair, prepare the job, and request opening it. All four phone requests returned HTTP 200 for job `f5dea155af3f4c58bfa80f416f3f370f`. Orca loaded the prepared job twice, then loaded a temporary recovery artifact whose origin was the older `native-baseline-TPU-26ca45.3mf`. During Mac verification, the current Orca state was saved as `.local/pilot/outputs/phone-startup-recovery-20261020.3mf`, then the exact phone-created job was explicitly reopened. The GUI showed the expected title, one black cube, second PLA-orange material, Textured PEI, 0.21 mm layer height, and TPU/SirayaTech material values (260 °C initial and normal, 0.57 flow). GUI evidence is manual. The agent left confirmation untouched; the job was subsequently marked **User confirmed** through the app. No slicing, heating, or print occurred.
- [x] Connect the verified native-project adapter to the web interface. Show copy prepared, open requested, open failed, and user confirmed; do not claim automatic GUI readback.
- [x] Test missing/incompatible profile inputs, duplicate requests, changed destination projects, missing Orca, and pairing/Host/Origin guards. At this stage, 21 adapter/service checks passed (8 adapter, 13 service), including the TPU record and full-project loading policy; the current total is 31 checks including the spool store. The JavaScript syntax check passes. Review the UI in Chrome at 390 × 844 and test LAN-address pairing; actual phone PETG and TPU handoffs are recorded. Fresh phone PLA/PETG repeats, smoother cold-start recovery/confirmation, and Mac-off behavior remain hands-on checks.

**Deliverable:** two test labels and an iPhone-to-slicer demonstration. An unavailable connection must not produce false success.

## Stage 3: usable web app and inventory choice

- [x] Implement persistent SQLite spool creation/editing, explicit preset choices, stable QR labels, and archive/restore. SQLite is provisional; Spoolman is not installed and the provider decision remains open.
- [x] Preserve stable spool IDs across edits and keep prepared-job snapshots so later catalog edits do not rewrite job history.
- [x] Guard concurrent edits and duplicate creation requests; reject preparation from archived, unmapped, incompatible, or stale spool revisions.
- [x] Backfill snapshots for legacy jobs and create a pre-migration SQLite backup. The whole `.local/pilot/` directory remains the recommended backup because it includes the database, projects, outputs, isolated Orca data, and logs.
- [x] On the actual iPhone, edit the existing Voxel PLA-CF record, select Generic PLA-CF, prepare a fresh copy, and request opening it. All five phone requests (label GET, pairing, spool edit, prepare, job open) returned HTTP 200. Manually inspect the exact copy in Orca; see the evidence section in docs/SLICER-GUI-PROOF.md. The user subsequently recorded confirmation; app state is **User confirmed**.
- [x] In Chrome, verify the Generic PLA-CF choice and generic-profile note, and selected-spool handoff filtering. The historical unmapped revision-1 view showed zero CF jobs with Prepare disabled; **Show all handoffs** revealed five, PETG filtered to two, and switching back to CF returned to zero. This dated UI check preceded the successful phone edit and CF handoff.
- [ ] Exercise phone-side spool create/edit and label refresh on an already mapped record, then perform fresh iPhone PLA/PETG handoffs and alternate materials.
- [ ] Improve recovery/confirmation guidance and assess export/import and hostname migration before treating labels as portable or permanent.
- [ ] Validate a real filament/setup before making general compatibility claims.

**Deliverable:** a small usable app for the first X2D workflow, with startup instructions and recoverable data.

## Stage 4: simultaneous printer contexts

- [ ] Add a second simulated printer/project, then a second physical printer when available.
- [ ] Verify selections remain isolated, delayed requests cannot target a replacement project, and simultaneous requests preserve their destinations.
- [ ] Keep current-print material records separate from next-job selections and physical loading records.

**Deliverable:** independent printer/project workflows, with simulated and physical-hardware coverage clearly distinguished.

## Later expansion

- [ ] Consider optional NFC after checking the specific iPhone model/iOS version and choosing an interoperable encoding. This is not a prerequisite for QR scanning.
- [ ] Add more slicer integrations; maintain a capability table for import, active selection, and job preparation.
- [ ] Add multiple material slots and AMS mappings when needed.
- [ ] Add optional printer QR labels to select a target before scanning a spool, plus physical loading records and live printer status only when their data sources are available.
- [ ] Consider direct printer synchronization and usage tracking if requested.

## Current limits and immediate next work

### UI overhaul design round — October 31

- [x] Audit the current controls, generated UI, fields, validation, connection states, handoff behavior, labels, accessibility, hidden scaffolds, and known gaps in [the UI inventory](docs/ui-overhaul/UI-INVENTORY.md).
- [x] Separate functional requirements from presentation choices in [the open design brief](docs/ui-overhaul/DESIGN-BRIEF.md), with 24 requirement groups and a state matrix.
- [x] Develop three detailed, responsive, interactive concept studies: Relay (guided scan flow), Workbench (project workspace), and Fieldnotes (material library). Document their screen structure, phone/desktop roles, tradeoffs, and capability limits in [the concept directions](docs/ui-overhaul/CONCEPT-DIRECTIONS.md).
- [x] Check the demo workflows in Chrome. Concepts use local simulated data; they do not operate the service or modify spool/project records. The production interface has not been replaced.
- [x] Produce and visually inspect three built-in imagegen boards grounded in the same inventory: Fieldnotes (library/scan/review/labels), Workbench (project/prepared copy/phone check/editor), and Relay (phone journey/Mac setup). Refine Fieldnotes and Relay to correct history identity and pairing direction. Save selected raster images, exact generation/refinement prompts, dimensions/hashes and review notes in [the image-concept package](docs/ui-overhaul/image-concepts/README.md). No production UI or live records changed.
- [x] November 2: produce and visually review three fresh built-in imagegen directions—Switchboard, Passport, and Mosaic—with different relationship, identity, and task-card organisations. Save their exact prompts, selected boards and dimensions/hashes in [round 2](docs/ui-overhaul/image-concepts/round-2/README.md); correct Switchboard's historical-status cell with a targeted edit. Earlier concepts remain intact. No production UI or live data changed.
- [x] Respond to mobile/high-end feedback with [round 3](docs/ui-overhaul/image-concepts/mobile-round-3/README.md): Index, Nightfall and Offset, three mobile-only imagegen directions using complete pages, strong typography and restrained separators instead of card-heavy layouts. Visually review the scanned-spool/review, prepared-copy and pending manual-check states; correct Nightfall's open-request wording. Save selected boards, exact prompts and a file manifest; preserve earlier rounds and production UI.
- [x] Respond to feedback that round 3 was boring and too alike with [round 4](docs/ui-overhaul/image-concepts/mobile-round-4/README.md): Tangent, Vector and Cut, changing composition/navigation/screen coverage as well as visual treatment. Generate and visually inspect three mobile imagegen boards; preserve exact prompts, selected images, dimensions/hashes and review notes. The user has not selected a production direction.
- [x] Record the user's positive styling feedback for Tangent and Cut. These are preferred visual directions; a navigation pattern or production implementation has not been selected.
- [x] Produce the authorized [round-5 refinement](docs/ui-overhaul/image-concepts/mobile-round-5/README.md): refined Tangent, refined Cut, and Tangent × Cut hybrid, using the preferred boards as image references. Visually inspect the outputs, flatten Tangent's result page, improve Cut's swatches/readability, and save exact prompts, ordered reference roles, selected images and dimensions/hashes. No production UI or live records changed.
- [x] Record that the user likes the Tangent × Cut hybrid. Use it as the favored visual base for further refinement; navigation and detailed interaction decisions remain open.
- [x] Create and visually review [round 6](docs/ui-overhaul/image-concepts/mobile-round-6/README.md): a compact illustrative hybrid with smaller display text, labeled mapping/copy/check graphics, and explicit critical filenames/preset/status text. Simplify duplicated prose and correct the diagram's original Material 1 to a neutral prior material. Save exact requests, selected v2 image, retained v1 and file manifest. No production UI/live data changed.
- [ ] Resolve the refined hybrid's navigation/phone landing pattern, full saved-project workflow, supporting routes and remaining states.
- [ ] Specify unresolved validation/recovery decisions and implementation scope, then implement the chosen production overhaul and repeat the saved-project/phone/accessibility checks.

The user favors the hybrid and asks for less oversized text and more illustrative communication. The compact illustrative refinement is complete for review; next are feedback on diagram clarity, then navigation, secondary routes and remaining-state specification. The prior software and physical-validation tasks below remain open; the design studies do not establish additional printer compatibility.

The running pilot uses one X2D target, Orca 2.4.2, and an editable SQLite catalog. The Voxel PLA-CF software-test record is revision 2 and explicitly mapped to installed Generic PLA-CF. Its phone-prepared copy is manually verified in Orca; the archive audit confirmed only project_settings.config changed and the other material slot/nonmaterial settings remained intact. A sliced preview was already visible at inspection; the agent did not slice or save the project during this follow-up. The user subsequently recorded confirmation; the app now stores **User confirmed**. The generic preset is not Voxel-specific or calibrated, and no physical print evidence exists.

1. Complete fresh phone PLA/PETG handoffs and alternate materials. The inspected CF job has been confirmed by the user in the app.
2. Exercise phone-side spool creation, archive/restore, and recovery after Mac/service restart; improve cold-start instructions and test Mac-off behavior.
3. When a real spool and printer are available, validate the setup and calibrate before any separately authorized physical print.
4. Add stable label hostnames and export/import before treating labels as permanent; then test a second simulated target before adding hardware.

See [the runbook](docs/PROTOTYPE.md) for startup and [the evidence](docs/prototype-proof.json) for tested versus untested scope.
