# Orca 2.4.2 GUI project handoff proof

Run October 20, 2026, using an isolated Orca data directory. This is a partial GUI proof for the first-version saved-project workflow: save on the Mac, scan a spool on iPhone, then create or open an updated copy. It does not establish a complete preservation-safe handoff, print readiness, or live mutation of an arbitrary open user project.

## Launch and forwarding behavior

- The native Orca 2.4.2 binary accepts `--datadir TEST FILE` and opens a GUI with the file.
- `--single-instance` is rejected by the strict CLI parser.
- In the isolated test configuration, setting `app.single_instance=true` allows a second launch to forward its file when both launches use the same datadir.
- The forwarding sender exits with status 255 even though the isolated GUI receives the file. Exit status alone therefore cannot establish that the handoff was applied.

## GUI interactions observed

The project-open dialog defaults to **Import geometry only**. To load the slicer project and its settings, choose **Open as project** and acknowledge the custom-preset warning.

Changing the selected material from PLA to PETG was visibly successful. The displayed PETG preset values were 245 °C normal nozzle temperature and 230 °C initial-layer nozzle temperature.

The unsaved-change guard was exercised by changing layer height to 0.21 mm and canceling the open-project action. Cancel preserved the current GUI project.

The saved GUI roundtrip is at `.local/slicer-spike/gui-proof/gui-roundtrip-petg.3mf`. Opening it as a project completed, but comparison exposed two unresolved differences: the build plate changed from **Textured PEI** to **High Temp**, and the filament array expanded from one entry to two. A relative-extrusion `G92` warning also appeared because this isolated fixture lacks Bambu vendor context. These observations mean preservation is incomplete; do not describe the result as usable, print-ready, or fully preserved.

The 15 personal user presets still match the saved backup. This check does not establish that every project field or custom setting is preserved by the roundtrip.

## Follow-up: native saved-project adapter

The app-matched BBL.json and BBL profile tree were installed in a new, app-owned isolated data directory, with X2D 0.4 mm selected. This removed the relative-E warning and retained the Textured PEI plate. No G-code was changed to suppress validation. The one-to-two material expansion was an artifact of introducing the headless one-material fixture into the X2D’s two-material GUI context.

Opening the CLI-generated fixture with the correct vendor context also restored the factory process values rather than retaining its 17%/3-wall sentinels. Thus the successful CLI-to-CLI export is insufficient evidence for a general GUI workflow. The prototype does not use CLI re-export.

A native GUI baseline was saved with two PLA material entries, Textured PEI, and a deliberately edited 0.21 mm layer height at `.local/slicer-spike/bbl-context/native-baseline.3mf`. The new adapter changes only material arrays and identity/color for slot 1 in `Metadata/project_settings.config`, retaining other archive member contents byte-for-byte.

The local Chrome interface registered this baseline, prepared PETG, and requested opening `.local/pilot/outputs/native-baseline-PETG-af7755.3mf` in its own Orca data. The actual GUI showed main material PETG/blue, second material PLA/orange, Textured PEI, and 0.21 mm layer height. Its material dialog read PETG with 245 °C normal and 230 °C initial-layer nozzle temperature. There was no relative-E validation warning. These are factory test values, not arbitrary-spool recommendations.

The 15 personal user-preset files still match the original backup after the complete prototype check. The app’s copied projects and Orca configuration live under `.local/pilot/`; ordinary user presets were not used for the handoff.

## Current result and next work

The native saved-copy route is implemented and visibly verified for this bounded fixture. The online Siraya TPU Air and Voxel PLA-CF software-only profile handoffs have also been opened in the isolated GUI; see [the material test record](ONLINE-MATERIAL-TEST.md) and the follow-up below. The current suite has 31 passing checks (9 adapter, 14 service, 8 spool store), and the JavaScript syntax check passes. Local-network pairing was exercised in Chrome, and the responsive layout was inspected at 390 × 844 CSS pixels. See [the runbook](PROTOTYPE.md) and [compact evidence](prototype-proof.json).

General custom/multi-plate project coverage, physical printer compatibility, and printing remain untested. The user has confirmed the verified CF job in the app; its saved status is **User confirmed**. Fresh phone PLA/PETG checks, phone creation and archive/restore, cold-start recovery, export/import, and provider choice remain open.

## First iPhone follow-up and geometry-import correction

The user completed the PETG scan on the actual iPhone. A separate LAN client opened the sample spool URL, paired, prepared a new copy, and requested opening it; each operation returned 200. The new job is `e4b16ef158744c0fa22d85e62db5bd8d`.

Inspection then showed two overlapping cubes in the previous `af7755` project rather than the new project title. This is consistent with the default **Import geometry only** choice. The initial state was preserved as `.local/pilot/outputs/phone-test-before-handoff-fix-20261020.3mf`.

The pilot now seeds its own Orca data with `project_load_behaviour=load_all` and rejects opening if that policy is absent. Ordinary Orca preferences are outside that scope. The setting is defined in [AppConfig.hpp](https://github.com/OrcaSlicer/OrcaSlicer/blob/v2.4.2/src/libslic3r/AppConfig.hpp#L20), and [the 3MF loading path](https://github.com/OrcaSlicer/OrcaSlicer/blob/v2.4.2/src/slic3r/GUI/Plater.cpp#L13201) selects complete-project loading for it while retaining the unsaved-work check.

An explicit **Open project again** action now permits retrying an earlier open request. Automatic duplicate calls remain idempotent; a launch request still does not claim application. Three additional tests cover the policy, rejection of unsafe geometry-choice defaults, and deliberate retries. At that checkpoint 18 checks passed, then 21 (8 adapter, 13 service); at the October 20 checkpoint there were 29 (8 adapter, 14 service, 7 spool store). The current suite has 31 (9 adapter, 14 service, 8 spool store).

The exact phone-created copy, `native-baseline-PETG-e4b16e.3mf`, was replayed after the fix. Orca showed its matching filename, one blue PETG cube, the second PLA material, Textured PEI, and 0.21 mm layer height. Repeating the handoff bypassed the geometry-choice dialog and retained the unsaved-preset protection; after loading, there was still one cube. A fresh phone PETG repeat after this correction remains pending. The user currently has no physical spool or printer, so outstanding hands-on checks are software handoffs only; hardware validation is deferred.

## Online Siraya TPU Air software-only test

The catalog's Siraya test record, `test-siraya-air-black-001`, points to the online SirayaTech Flex TPU Air Black 1 kg product listing. The test preset `TEST Siraya TPU Air 260C (uncalibrated) @BBL X2D 0.4 nozzle` derives from Orca 2.4.2 Generic TPU and selectively ports values from Siraya's X2D TPU Air85A materials. It is not a full manufacturer profile import, harmonized source interpretation, calibration, or print-ready recommendation. The source examples differ on density; see [the provenance and mapping](ONLINE-MATERIAL-TEST.md).

The generated copy `.local/pilot/outputs/native-baseline-TPU-26ca45.3mf` was opened in Orca. The visible result showed the selected custom preset as TPU/SirayaTech, 260 °C initial and normal temperature, 0.57 flow, 9 mm³/s maximum flow, 1.15 density, and Textured PEI at 35 °C; the project retained its one black cube, second PLA-orange material, and 0.21 mm layer height. The custom-preset notice was acknowledged for this project only. This demonstrates a software handoff and GUI display only. It makes no claim about owning the material, AMS compatibility, physical printer acceptance, calibration, extrusion, or printing. Re-registering the custom-output project is currently unsupported; the adapter input remains a native Orca 2.4.2 X2D 0.4 mm two-material project with factory Bambu preset labels; GUI preservation is demonstrated only for the disposable baseline.

## Actual iPhone TPU handoff and recovery follow-up

On October 20, 2026, the actual iPhone at `192.168.1.82` fetched the spool page, paired, prepared a job, and requested opening it; all four requests returned HTTP 200 for job `f5dea155af3f4c58bfa80f416f3f370f`. Orca’s isolated log shows the prepared `native-baseline-TPU-f5dea1.3mf` loaded twice, then a temporary recovery artifact whose origin was the older `native-baseline-TPU-26ca45.3mf`. This is evidence of the sequence and origin, not the recovery dialog’s wording or the exact user choice.

The current Orca state was saved as `.local/pilot/outputs/phone-startup-recovery-20261020.3mf`, after which the exact phone-created job was explicitly reopened. The GUI showed title `native-baseline-TPU-f5dea1`, one black cube, second PLA-orange material, Textured PEI, 0.21 mm layer height, and TPU/SirayaTech material values of 260 °C initial and normal temperature and 0.57 flow. This was a manual GUI check; the agent left user confirmation untouched. The job was subsequently marked **User confirmed** through the app. No slicing, heating, or printing occurred.

The CF job has been confirmed by the user in the app. The next checks are fresh iPhone PLA and PETG handoffs, phone-side spool creation/archive/restore, and a repeat TPU handoff after improving cold-start recovery instructions. The user has no physical spool or printer, so physical validation is postponed until hardware is available.

## Actual iPhone Voxel PLA-CF handoff

On October 21, 2026, the actual iPhone at `192.168.1.82` fetched the Voxel spool label, paired, edited the existing spool, prepared a job, and requested opening it. All five requests returned HTTP 200. Spool `spool-5ec191a3db4944c680fc82997eb6745a` advanced to revision 2 and selected `Generic PLA-CF @BBL X2D 0.4 nozzle`. The resulting job is `10d45b64319441d6ba3a39b921550ad7`, filename `native-baseline-PLA-CF-10d45b.3mf`.

Manual inspection in Orca verified that exact title and showed a blue material 1 with Generic vendor, PLA-CF material type, 1.75 mm diameter, 0.95 flow, 220 °C initial and normal nozzle temperatures, 12 mm³/s maximum volumetric speed, and Textured PEI at 55 °C. Material 2 remained Bambu PLA Basic/orange. The project showed X2D 0.4 mm, no AMS, and 0.21 mm layer height. A sliced preview and G-code/time estimates were already present at inspection; the agent did not slice, save, export, or print during this check. No recovery prompt or older project appeared during this CF check; the separate TPU recovery caveat above remains and is not considered globally resolved.

The source project SHA-256 was `369e309e29dd275a849c2ec7b86454c05bfccede1a66d7ab1ed3aa86538d5bfb`; the prepared output SHA-256 was `f71e312f6f1ac10acbef7d1acf3b9561bf699454bee990adf3dfe460ab66941a`. The archive has 14 ZIP members; only `Metadata/project_settings.config` differed, while the other 13 members matched byte-for-byte. Nonmaterial settings and the second material were preserved. This is a bounded software handoff proof, not calibration or a Voxel-specific profile endorsement: the selected preset is an uncalibrated Generic starting point. No physical spool or printer validation occurred. After manual GUI verification, the user recorded confirmation in the app. A read-only state check returned `confirmed` for job `10d45b64319441d6ba3a39b921550ad7`. The agent did not click confirmation.

Remaining hands-on checks are fresh phone PLA/PETG handoffs, phone-side creation and archive/restore, and cold-start recovery. Stable hostname/export-import work remains future work.
