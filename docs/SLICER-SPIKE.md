# Orca 2.4.2 prepared-project experiment

Run October 20, 2026, after the authorized Orca update. This establishes a headless project-file workflow. A separate partial GUI experiment is recorded in [SLICER-GUI-PROOF.md](SLICER-GUI-PROOF.md).

## Reproduce

Run from this project directory on the Mac with Orca 2.4.2 installed:

```sh
python3 scripts/probe_slicer_cli.py
```

The script reads factory preset files from /Applications/OrcaSlicer.app and writes only under .local/slicer-spike/cli-proof. It uses a separate --datadir and explicit CLI slicing/export actions. It does not launch the GUI, use personal models, contact a printer, or change the ordinary Orca user data directory.

## Experiment

1. Generate a self-authored 20 mm cube STL.
2. Resolve bundled X2D 0.4 mm machine, 0.20 mm Standard process, and PLA Basic/PETG HF filament configurations.
3. Add nondefault 17% infill and 3-wall process values as preservation sentinels. Use a Textured PEI Plate for this fixture.
4. Slice/export the cube with PLA settings to pla.3mf.
5. Reopen that generated project through CLI with only the PETG material override, then reslice/export petg.3mf. The second call does not reload machine or process configuration.
6. Inspect the archives to verify the material change, preserved mesh and effective placement, retained representative printer/process/plate values, and nonempty generated G-code.

## Result: passed

Both real Orca CLI calls exited 0 and produced sliced projects. The mesh remains 8 vertices/12 triangles with matching mesh digest and effective world coordinates. Printer, process, plate, layer height, 17% infill, and 3 walls match across exports. The embedded filament IDs and types match the intended PLA and PETG factory presets.

| Embedded setting | PLA Basic | PETG HF |
| --- | --- | --- |
| Nozzle temperature array | 220, 220, 220, 220 | 245, 245, 245, 245 |
| Initial-layer nozzle temperature array | 220, 220, 220, 220 | 230, 230, 230, 230 |

These are observed preset values, not recommended settings for an arbitrary spool. The arrays reflect this X2D preset's variants and must not be mistaken for four physical nozzles.

Orca redistributes translation between component and build-item transforms on re-export. Raw placement XML therefore differs, while effective model position matches. The probe explicitly checks the translation-only fixture; it is not a general 3MF transformation validator.

See [the compact evidence](slicer-cli-proof.json). Full logs, resolved configurations, isolated test data, STL, and generated 3MFs remain under .local/slicer-spike/cli-proof.

## Development observations

An initial attempt inherited a Cool Plate and was rejected as incompatible with the chosen material. Selecting a common compatible fixture plate resolved that failure. A stronger rerun removed the second call's machine/process reload and verified the nondefault process sentinels survive. No validation checks were disabled.

## GUI follow-up and current limits

The generated files were subsequently opened through the running-instance GUI handoff. The initial isolated GUI lacked Bambu vendor context and changed the plate; installing the matching BBL vendor bundle resolved the warning and plate context. However, the generated CLI project’s process sentinels reset to factory values in that GUI context. This CLI-to-CLI pass must not be interpreted as reliable native GUI preservation.

The implemented prototype therefore uses a separate, bounded material-only adapter on native GUI-saved, unsliced Orca 2.4.2 X2D projects. It preserves other archive member contents exactly and was visibly checked in Orca. See [GUI results](SLICER-GUI-PROOF.md) and [the prototype runbook](PROTOTYPE.md).

- Direct mutation of a currently open arbitrary project is not implemented; the saved-copy route is the accepted first version.
- The CLI probe remains a controlled cube experiment, not a general 3MF validator.
- A local service and responsive phone UI now exist. The actual iPhone PETG scan/pair/prepare/open request is verified, and the same phone-created copy was replayed after fixing the GUI geometry-import default. An actual iPhone TPU handoff is also recorded in [ONLINE-MATERIAL-TEST.md](ONLINE-MATERIAL-TEST.md); after the job loaded, Orca loaded an older-origin recovery artifact, and the exact phone-created job was then reopened and visually checked. Fresh phone PLA and PETG repetitions remain pending, as does a smoother cold-start recovery/confirmation experience. The TPU profile exercise is software-only and uncalibrated.
- The user currently has no spool or printer. No physical nozzle/plate/filament setup, printer connection, calibration, or print was verified; physical validation waits until hardware is available.
