# Universal AutoFilament System

A local Mac and phone prototype for preparing an OrcaSlicer project copy with a selected filament. The first pilot is one Bambu Lab X2D using OrcaSlicer 2.4.2 and its factory 0.4 mm profiles. The prototype does not connect to a printer or start a print.

## Current result

The Mac service stores an uploaded copy of a native, unsliced two-material X2D project and a persistent SQLite spool catalog. The catalog supports adding and editing records, stable QR labels, archive and restore, and PLA, PETG, Siraya TPU Air, and Voxel PLA-CF examples. The user's Voxel PLA-CF blue (1.75 mm, 1000 g) software-test record is revision 2 and mapped to the installed Generic PLA-CF @BBL X2D 0.4 nozzle choice. The actual iPhone prepared and requested opening a fresh copy; manual Orca inspection verified the CF material, color, preset details, second PLA slot, plate, and layer height. This is an uncalibrated generic starting preset, not a Voxel-specific profile.

The adapter changes only `Metadata/project_settings.config` in the new 3MF. Other ZIP member contents are preserved byte-for-byte, the source hash is checked, and unsupported archives, duplicate entries, sliced/G-code projects, and existing output paths fail closed. Material slot 2 is left as it was. The demonstrated copy retained the Textured PEI plate and 0.21 mm layer height, showed the requested PLA/PETG material and color, and opened in the isolated Bambu vendor context without the relative-E warning.

This is a bounded prototype, not a print-ready workflow. Five explicit preset choices are available: factory PLA Basic, factory PETG HF, factory Generic TPU, the uncalibrated Siraya TPU Air test preset, and installed factory Generic PLA-CF. The Generic PLA-CF choice is a generic starting point, not a Voxel-specific or calibrated profile. Records may use bounded material values without a preset mapping, but unmapped, archived, incompatible, or stale records cannot prepare a project. Product URLs are references entered by the user; the app does not fetch them or infer a preset. SQLite is the provisional local store; Spoolman is not installed and provider ownership remains open. Physical printer validation and printing remain outstanding. A GUI open request is not proof that Orca applied or accepted the project; the interface records that separately as **Open requested** and **User confirmed**.

See [the prototype runbook](docs/PROTOTYPE.md) for setup, use, storage, and limits. [PLAN.md](PLAN.md) tracks completed work and the next checks.

## UI overhaul studies

The October 31 design round includes a [complete current UI inventory](docs/ui-overhaul/UI-INVENTORY.md), a [functional brief with open presentation choices](docs/ui-overhaul/DESIGN-BRIEF.md), and [three detailed concept directions](docs/ui-overhaul/CONCEPT-DIRECTIONS.md): Relay, Workbench, and Fieldnotes. Their interactive studies are design-only simulations under `docs/ui-overhaul/concepts/`; the running application is still the existing interface. Choose a direction before implementing the overhaul.

The requested [imagegen concept boards](docs/ui-overhaul/image-concepts/README.md) add detailed desktop/iPhone visual studies grounded in those features and workflows, with exact prompts and refinements saved in the project.

The November 2 [fresh imagegen round](docs/ui-overhaul/image-concepts/round-2/README.md) adds Switchboard, Passport, and Mosaic: three new, visually reviewed directions with Mac/iPhone screens, saved prompts and a file manifest. The earlier concepts are retained; no production direction has been selected or implemented.

Latest design feedback prioritizes mobile and a more modern, high-end interface with fewer generic cards. [Mobile round 3](docs/ui-overhaul/image-concepts/mobile-round-3/README.md) explores that direction through focused, typography-led phone screens. Design selection and implementation remain next steps.

After feedback that those designs were too simple and similar, [mobile round 4](docs/ui-overhaul/image-concepts/mobile-round-4/README.md) explores more distinct material-led, project-instrument and bold graphic compositions. It retains the same saved-project capabilities; selection and implementation remain open.

The user preferred Tangent and Cut. The authorized [round 5](docs/ui-overhaul/image-concepts/mobile-round-5/README.md) is complete and visually reviewed: focused refinements of each and a deliberate hybrid using the preferred boards as references. Exact prompts, references and selected images are saved. Final design selection and production implementation remain open.

The hybrid is now the favored visual base. [Round 6](docs/ui-overhaul/image-concepts/mobile-round-6/README.md) is complete and visually reviewed, exploring less oversized text and more compact illustrative communication. Exact requests, the selected board and a file manifest are saved; navigation, remaining states and production implementation remain open.

## Project notes

- [Prototype runbook](docs/PROTOTYPE.md)
- [Editable spool catalog guide](docs/SPOOL-EDITOR.md)
- [Current plan and next steps](PLAN.md)
- [Slicer GUI proof and follow-up](docs/SLICER-GUI-PROOF.md)
- [Slicer CLI experiment and its limits](docs/SLICER-SPIKE.md)
- [macOS slicer compatibility](docs/SLICER-COMPATIBILITY.md)
- [Architecture and feasibility research](docs/FEASIBILITY.md)
- [Phone workflow and later multi-printer direction](docs/MULTI-PRINTER-WORKFLOW.md)
- [Inventory options; no provider selected](docs/INVENTORY-OPTIONS.md)
- [Orca update record](docs/ORCA-UPDATE.md)
- [Online Siraya TPU Air software test](docs/ONLINE-MATERIAL-TEST.md)

Updated: October 21, 2026. The iPhone completed the Voxel PLA-CF edit, prepare, and open request (HTTP 200 each); Orca manually showed the exact blue CF copy with preserved PLA slot, plate, and layer height. Only project_settings.config differed from the source; 13 of 14 archive members were byte-identical. The user subsequently confirmed the inspected CF job in the app; its saved status is **User confirmed**. No physical spool calibration or print is established. Thirty-one checks pass (9 adapter, 14 service, 8 spool store), and JavaScript syntax passes.
