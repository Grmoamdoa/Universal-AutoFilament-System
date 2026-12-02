# Image-generated UI concepts

October 31, 2026. The user requested imagegen concepts grounded in the actual app, necessary controls, and saved-project workflow. These boards complement the earlier interactive studies and are created with the built-in imagegen tool.

November 2 update: a [fresh second round](round-2/README.md) is complete: Switchboard, Passport, and Mosaic, with visually reviewed boards, exact prompts and a file manifest. The original boards below are retained.

Latest feedback asks for mobile-first, more modern, high-end concepts with fewer generic cards. [Mobile round 3](mobile-round-3/README.md) is complete with Index, Nightfall and Offset, and supersedes the earlier presentation emphasis.

The user found round 3 boring, simple and too alike. [Mobile round 4](mobile-round-4/README.md) is complete and visually reviewed: Tangent, Vector and Cut change architecture, composition and screen coverage. Exact prompts and a file manifest are included.

The user subsequently favored Tangent and Cut's styling. Further visual work should refine those directions and a deliberate hybrid; production navigation and implementation remain open.

The authorized [round 5](mobile-round-5/README.md) is complete and visually reviewed. It uses the preferred boards as image references for Tangent refined, Cut refined and a Tangent × Cut hybrid; exact prompts, references and selected images are saved.

The user now likes the hybrid and asks for smaller text footprint and more illustration. [Round 6](mobile-round-6/README.md) is complete and visually reviewed, refining that base with compact labeled graphics and explicit critical data/status text. The selected board, exact requests and a file manifest are saved.

## Source of truth

The [UI inventory](../UI-INVENTORY.md) describes current functionality. The [functional brief](../DESIGN-BRIEF.md) separates required behavior from visual choices. The three directions retain those requirements but use different information architectures and visual treatments.

| Direction | Organising idea | Main screen coverage |
|---|---|---|
| Fieldnotes | Material collection and selected record | Desktop catalog/record/project context; phone scan identity and project review; label preview. |
| Workbench | Saved project, mapped material, resulting copy | Desktop preparation/result context; phone open-request confirmation; full spool editor detail. |
| Relay | The next action after a scan | Phone scan, destination review, and explicit Orca check; Mac setup, project registration and handoff history. |

## Exact generation prompts

Every image request uses [common-brief.txt](common-brief.txt), followed by the matching direction file, verbatim:

- [Fieldnotes direction](fieldnotes-direction.txt)
- [Workbench direction](workbench-direction.txt)
- [Relay direction](relay-direction.txt)

Targeted edits preserve the original design and correct specific workflow details: [Fieldnotes refinement](fieldnotes-refinement.txt) and [Relay refinement](relay-refinement.txt). Workbench retains its first pass. All requests used the built-in tool; no CLI/API fallback was used.

The common brief specifies product boundaries, actual sample material data, the X2D/Orca pilot context, existing field/action vocabulary, and the distinct states **Copy prepared**, **Open requested**, and **User confirmed**. It excludes printer telemetry, remaining-weight claims, calibration-complete controls, AMS assignment and print-start controls.

## Review scope

The images are static design studies, not screenshots of an implemented replacement. Text, field arrangement, branding, palette, navigation and information hierarchy are proposals. Generated QR graphics are illustrative label layouts, not usable spool labels. The source inventory remains authoritative for implementation and validation details.

## Selected images

- [Fieldnotes — material-first workspace](fieldnotes-board-v2.png): desktop library, selected-record facts and mapping, project preparation, scanned-record phone view, destination review and label preview.
- [Workbench — project, material, copy](workbench-board-v1.png): source/output identity, prepared-copy result, phone open-request check, full spool editor and handoff history.
- [Relay — scan, review, check](relay-board-v2.png): three phone stages, Mac project registration, code display for pairing another phone, and handoff history.

All three selected boards were visually inspected. Fieldnotes v2 corrects historical filenames and an invented product-link value. Relay v2 corrects the direction of pairing-code entry, separates historical jobs, and removes the suggestion of an implemented in-app camera scanner. Workbench deliberately shows two successive screen states for the same job: prepared on desktop, then open-requested on the phone. It does not claim that the phone has automatically verified Orca.

The first-pass Fieldnotes and Relay images are retained as siblings for traceability. [manifest.json](manifest.json) records selected files, dimensions, hashes, exact prompt references and review scope. Generated microcopy and sample timestamps are illustrative; the inventory remains the feature/validation reference. No application UI or live data was changed.

## Next

Review the compact illustrative hybrid refinement. Resolve navigation and interaction/state details against the inventory before implementing the production overhaul.
