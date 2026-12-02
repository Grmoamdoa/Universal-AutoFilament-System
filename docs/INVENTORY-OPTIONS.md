# Spoolman or project-specific storage

Tradeoff discussion: October 20, 2026. The user asked for reasons to build an alternative specific to this project. This is an evaluation, not a decision to adopt, fork, or replace Spoolman. The prototype now has a local SQLite spool catalog; Spoolman has not been installed.

## The actual choice

The project needs custom logic for scan delivery, printer/project/material-slot targeting, compatible slicer presets, and confirmation that a Mac applied the selection. Spoolman could supply spool inventory underneath that logic. A custom web interface can use either inventory store.

Spoolman's own [architecture description](https://github.com/Donkie/Spoolman/wiki/Automatic-Filament-Usage-Tracking) separates its database/API/web client from printer software that connects to it. Multi-printer usage tracking is supported through integrations; that is distinct from this project's concurrent next-job and active slicer-project workflow.

## Reasons a purpose-built store could fit better

| Reason | Benefit for this project | Cost or limit |
| --- | --- | --- |
| Explicit workflow model | Represent scans, paired desktops, projects, material slots, pending selections, and verified application directly | We must implement and maintain these in either design; replacing inventory alone does not solve them |
| Profile and calibration relationships | Treat spool/product-to-preset mappings for printer/nozzle/extruder/slicer versions as validated records | Spoolman's custom fields can hold metadata; a separate mapping table can also coexist with it |
| Integrated Mac setup | Potentially bundle a small database, service, and companion in one installation | We still need a running service, packaging, backups, upgrades, and phone reachability |
| Narrow initial scope | Include only material records, labels, mappings, and job targets needed for scan-to-slicer | Broader inventory features must be added or integrated if later required |
| Control over releases | Change our schema and workflows without coordinating an external inventory-service upgrade | All compatibility and migration work becomes ours |
| Future accounts/pairing | Design permissions around phone-to-desktop pairing if shared or remote access becomes a requirement | Custom software does not gain correct access control automatically; this is not required to reject Spoolman for a local pilot |

These benefits are design inferences, not claims that Spoolman cannot be extended. Its [extra-field API](https://github.com/Donkie/Spoolman/blob/master/spoolman/api/v1/field.py) and [filament implementation](https://github.com/Donkie/Spoolman/blob/master/spoolman/database/filament.py) support extra metadata and ordinary material properties. The distinction is whether project/preset relationships should be first-class validated records in our app rather than encoded as inventory extras.

Mac packaging is a concrete consideration: official [installation instructions](https://github.com/Donkie/Spoolman/wiki/Installation) recommend Docker and provide automated standalone installation for Linux. Manual source installation on other operating systems is possible. Spoolman is not impossible to run on macOS; it adds deployment work unless packaged for the user.

Its [security documentation](https://github.com/Donkie/Spoolman/wiki/Security) states that it has no built-in authentication and assumes a trusted network. An authenticated gateway is an available solution if broader access is wanted, so this is an integration consideration, not an automatic reason to rewrite the application.

## Reasons to keep Spoolman

The [existing project](https://github.com/Donkie/Spoolman) supplies spool and filament management, QR labels, an API, custom fields, catalog assistance, and established usage integrations. Reusing that work is valuable if inventory and consumption tracking become important. A custom-only implementation needs its own import/export, validation, migrations, backups, and error recovery to the extent those features are needed; basic CRUD, stable identifiers, and label generation now exist in the pilot.

Disliking the existing interface alone is not a reason to discard the server: our phone web app could use its API and present a completely different workflow. Spoolman's support for multiple printers is not itself a blocker either. The question is the amount of inventory functionality we will actually reuse.

## Options

| Option | Appropriate when |
| --- | --- |
| Custom app plus Spoolman inventory | Existing inventory/usage integrations matter enough to justify another service |
| Custom app plus a bundled local store | Focused scan-to-slicer workflow and simple Mac installation take priority over inventory breadth |
| Bundled store with an optional Spoolman adapter later | Standalone use matters, while retaining a path for existing Spoolman users; synchronization adds work and should have a single owner for each kind of data |

## Recommendation at this stage

Make the application own printer/project/profile decisions, keep inventory behind a small boundary, and prove the slicer handoff with a few disposable records. Then choose whether Spoolman provides enough reused functionality to justify the deployment cost. A bundled store is a credible option, not a commitment to recreate Spoolman's entire feature set.

Keep label URLs and app spool identities independent of provider-specific IDs, with explicit references if Spoolman is connected. This would allow inventory migration without automatically requiring replacement labels. Retaining IDs, reachability, and import/export still requires deliberate implementation.

The local prototype now uses SQLite for copied-project, request, and editable spool records. Spools support add/edit, stable IDs and QR labels, archive/restore, bounded material fields, and explicit preset choice. Four mapping choices are currently available: factory PLA Basic, factory PETG HF, factory Generic TPU, and Siraya TEST for X2D 0.4/1.75. User-entered product URLs are references only; no product page is fetched and no preset is inferred. Unmapped materials can be stored but not used to prepare a job. Edits keep job-history snapshots intact, stale concurrent revisions are rejected, and duplicate create requests are idempotent. A pre-migration SQLite backup exists; the full `.local/pilot/` folder remains the best recovery unit. The phone UI itself has not yet been exercised for CRUD. SQLite is provisional, not a final provider decision. The Siraya TPU Air record points to an online product listing and is explicitly not owned physical inventory; its custom preset is a software-only uncalibrated test, not a full manufacturer import. This remains a temporary implementation choice, not a full inventory replacement or a decision against Spoolman. A native saved-project adapter and one custom-profile GUI handoff are visibly verified; live in-place selection remains unimplemented. Actual iPhone PETG and TPU requests have reached the Mac; the TPU phone-created job was visually checked after an older-origin recovery project appeared and the exact job was explicitly reopened. Fresh phone PLA and PETG checks and a smoother cold-start recovery/confirmation experience remain. Next: test add/edit/label on a phone and alternate PLA/PETG, improve recovery/confirmation guidance, then assess import/export and stable-host migration. Revisit inventory ownership after these software checks. Physical validation waits until a spool and printer are available. See [the test record](ONLINE-MATERIAL-TEST.md) and [PLAN.md](../PLAN.md).
