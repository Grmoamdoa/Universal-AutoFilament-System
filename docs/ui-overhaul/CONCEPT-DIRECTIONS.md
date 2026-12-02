# Three concept directions for AutoFilament

Prepared October 31, 2026. These are alternative design studies using [a common functional brief](DESIGN-BRIEF.md), grounded in [the current UI inventory](UI-INVENTORY.md). They are intentionally different in organisation and interaction, not only in color.

The interactive studies use simulated records and local demonstration actions. They do not pair a real phone, alter the running catalog, prepare a real 3MF, launch Orca, print a label, or operate a printer. The current production web interface is still the existing app. The label graphics in the studies are illustrative layout previews.

The user subsequently requested imagegen concepts grounded in the actual feature inventory and workflow. The [raster concept-board package](image-concepts/README.md) presents the same three directions with detailed desktop/iPhone screens, using separately authored image-generation prompts. It is a visual proposal layer; the functional brief and source inventory remain the implementation reference.

November 2: [three fresh imagegen directions](image-concepts/round-2/README.md) extend the alternatives. **Switchboard** makes the source/spool/preset/output relationship visible in a dark recipe surface. **Passport** uses durable spool identity and explicit copy receipts with bold typography. **Mosaic** groups preparation and supporting tasks into colorful trays, with a compact phone composer. All three include Mac and iPhone views, retain the existing saved-project semantics, and remain design proposals. Their exact requests, selected images and visual review notes are linked in the round-2 package.

Subsequent user feedback prioritizes mobile and a more modern, high-end visual result with fewer generic cards. [Mobile round 3](image-concepts/mobile-round-3/README.md) responds with three large phone screens per direction: Index, Nightfall, and Offset. It uses typography, full-page compositions and secondary routes for supporting features; earlier boards remain exploration history rather than an approved production direction.

The user then rejected round 3 as boring, simple and too alike. [Mobile round 4](image-concepts/mobile-round-4/README.md) uses less-prescriptive shared truths and deliberately different structures: Tangent's material-led page and review sheet, Vector's project-first canvas/inspector, and Cut's bold material-color and stage compositions. None is an approved production design.

Latest feedback favors **Tangent and Cut's styling**. Focus refinement on those two and a deliberate hybrid, carrying forward material-led imagery, expressive type and strong action areas as design hypotheses. This is a visual preference, not a selected navigation or final implementation.

The user authorized the proposed [round-5 refinement](image-concepts/mobile-round-5/README.md): reference-guided Tangent and Cut refinements, plus a synthesis borrowing Tangent's imagery/review model and Cut's type/actions. The round extends Tangent to prepared-copy results and refines Cut's readability and swatches; the hybrid remains an alternative rather than a selected implementation.

The user subsequently likes the hybrid and asks for less space devoted to large text, with some information conveyed illustratively. [Round 6](image-concepts/mobile-round-6/README.md) refines the hybrid with compact labeled mapping/copy/check graphics and smaller display type, preserving critical filenames, preset notes and status text. This is the favored visual base; detailed navigation and production implementation remain open.

## What is common, and what may vary

All directions retain the spool → mapped preset → source project → prepared copy relationship, the single current X2D setup, the Material 1 boundary, and the distinction between a launch request and a human confirmation. Each provides a route to record editing, reversible archiving, labels, workspace access, and handoff history.

None fixes a final brand, palette, font, radius, logo, component placement, or navigation label. The proposed visual treatments make the alternatives concrete enough to evaluate. They can change without changing the requirements. New search/filter patterns and verification checklists are proposals; they are not claims about today's implementation.

## Workbench — organise the app around the destination project

**Central idea:** keep the material choice, saved project, and resulting copy visible together. This is a practical Mac application that can also give the phone a compact task surface.

### Overall character

A quiet technical workspace: structured neutral surfaces, a narrow navigation rail, blue emphasis for the current action, carefully aligned facts, and small monospace treatments for filenames or versions. Material swatches carry the spool's own color; the rest of the system remains restrained. Dense information earns its space by helping the user decide what will change.

The main view avoids a large introductory marketing area. It answers three questions in parallel: which spool, which destination, and what happens next. After setup, the project identity is persistent context rather than something a person must rediscover each time.

### Preparation surface

The material collection occupies one part of the workspace. Each choice exposes record identity and mapping status; selected state changes the adjacent review. The project/material review makes Material 1's update explicit and shows the second material as preserved. A context region holds the setup and the latest relevant copy, rather than a mixture of unrelated historical jobs.

The primary action changes with the handoff state: prepare a copy, request opening, or check the opened copy. Status remains attached to an exact output filename. The interface can expand to show more detail without making every record fact permanently dominant.

### Supporting screens

- **Spools:** an efficient collection and editor, with reversible archive access. Search and filters are proposed conveniences for a larger collection. Test records remain distinguishable from physical spool records; they never become a performance or calibration claim.
- **Handoffs:** an activity table with snapshot identity, output filename and status. Default scope is the current spool and target; a wider history view is explicit. The design must preserve usable filenames on small screens and avoid ellipsising the only way to distinguish two copies.
- **Workspace:** destination setup, Mac/phone relationship, pairing, and current constraints. The Mac connection is the only connection represented as real; there is no printer-health indicator.
- **Labels:** a selected record's human-readable identity with an illustrative code area and route to sheet-level review. The implemented label route will use real generated QR data.

### Phone translation

The rail becomes compact navigation, and the three preparation regions become a deliberate sequence of sections. The selected spool and project summary precede the action. Secondary collection editing and label tasks remain reachable without being forced into the scan-to-handoff path. Dense metadata should unfold rather than compress into tiny text.

### Recovery and longer-term fit

Workbench is strong when a user repeatedly changes materials for an established project, or wants to inspect details before acting. Explicit workspace conditions illustrate an unavailable Mac, a missing mapping, and a restored/different project. A future set of targets could occupy the destination context without redesigning the basic object model, but the current concept uses one real target.

The tradeoff is visible complexity. Three regions are useful on a Mac but can overburden the first phone scan if all are exposed at equal weight. Its implementation should prioritise the active task rather than adopt every panel just because space exists.

## Relay — organise the app around the next action after a scan

**Central idea:** the phone tells a short, continuous story: this is your spool, this is the project copy you will make, and this is the final check on your Mac.

### Overall character

An approachable utility with open space, clear large type, a simple blue action language, and a physical spool-color cue. The visual hierarchy is intentionally stronger than the data density. The scanned record is recognisable before the user reads a long preset string. Short factual summaries provide reassurance without suggesting printer automation.

### Scanned spool stage

The landing view names the spool, brand, material, diameter, nominal weight, and mapped starting preset. Software-test status and the uncalibrated nature of a mapping are available in the same context. The major action is to review the destination. Editing and switching spools are secondary but visible.

An unmapped record still has a useful identity page; it leads to mapping rather than a dead-end disabled control. An archived record retains its identity and offers restore. An unknown scan would get a distinct resolution state, not an automatically substituted record.

### Project review stage

The review confirms the actual saved project and target, the incoming material/color, the second material that stays as saved, and the fact that a separate unsliced copy will be created. The user does not need to interpret a machine configuration dump. The copy action is clearly separate from opening the result.

Mac project registration remains a Mac task. The proposed connection view can demonstrate choosing a filename, but the actual implementation must keep its current trusted loopback registration rules and native-project validation.

### Result and verification stage

A prepared result is identified by filename. Opening changes the state to **Open requested**, with a request to inspect Orca. The concept adds an explicit filename/material checklist before recording **User confirmed**. That checklist is a proposed interaction improvement over the current one-click acknowledgement; it does not perform automated readback.

If Orca restores another project, the same result context supplies a retry route and guidance to preserve existing work. An unavailable Mac retains the selected spool. Reconnection returns the user to a useful place instead of making them start over. A completed handoff offers the next spool and an activity record.

### Supporting screens

- **Spools:** a small collection with a complete record editor, explicit compatible mapping choices, and active/archive views.
- **Handoffs:** current-spool results by default, with wider history available deliberately. Older names and presets come from each handoff's snapshot.
- **Labels:** a focused selected-record label preview and sheet-level context. A real product version would open the printable label route.
- **Connection:** pairing, local service context, source-project registration guidance, and recovery examples. Pairing retains the selected spool.

### Desktop translation and tradeoff

On a Mac, navigation and persistent target context flank the guided task. The design can show a preview of the next stage without turning into a second dashboard. The same stage language connects the phone and desktop.

Relay is the strongest starting point if frequent use begins with an iPhone scan. Its tradeoff is the number of deliberate transitions for an experienced desktop user. A later quick path can compress review after the fundamentals are proven; that should not erase filename, target or status distinctions.

## Fieldnotes — organise the app around the material collection

**Central idea:** the spool is the primary object. Make the collection a useful reference, then initiate a project handoff from a chosen material.

### Overall character

A calm material reference: editorial hierarchy, warm paper-like surfaces, ink text, restrained rust accents, and strong color identities. Serif display text lends a physical, collected quality while ordinary controls and specifications remain readable sans serif. The result should feel more like a well-kept workshop library than a machine-monitoring dashboard.

### Catalog and selected record

The catalog uses consistent material rows, meaningful filtering and a selected-record inspector. A person can compare name, family, brand, color, mapping and archive state without opening every record. Search and mapping filters are proposed collection tools. Actual remaining-weight or consumption indicators are excluded.

The inspector is a small material dossier: the descriptive facts, record identity/revision, explicit preset relationship, and available provenance. Test labeling refers to the existence of a software-test record, not successful material testing. Uncalibrated status belongs to the mapping. A compact project context leads from the record to a handoff.

### Use in a project

The chosen material stays identifiable while a review reveals the destination and source project. Preparing, opening and confirming remain separate events, even if represented in a sheet rather than a full-screen flow. A copy's filename must remain accessible throughout. The collection returns to the same record after the handoff, making continued catalog work efficient.

### Supporting screens

- **Activity:** a record of generated copies, including spool snapshot, source project, target and status. Current-record versus wider activity scope is explicit.
- **Labels:** the collection's physical bridge, with selected-spool scope, human-readable identity, and printable-sheet thinking. The style can be carried onto the label without changing its code contents.
- **Connection:** a quiet utility area for the local service and phone pairing, with a useful unavailable-Mac state. It must not become an account or printer-monitoring area.
- **Editing and archive:** record updates preserve label identity; archive removes a record from ordinary selection while preserving its history and reversible restore path.

### Phone translation and tradeoff

The collection becomes a readable list; a scan opens a material detail surface directly. The inspector and project tray become task-focused detail/review steps instead of narrow sidebars. Touch access to use, edit and label actions remains explicit.

Fieldnotes is strongest for a growing collection and people who value material records as a reference. It is less direct when the user only wants to scan and prepare immediately. Its physical-library metaphor also requires careful language so unowned software-test examples never look like confirmed inventory.

## How to compare the alternatives

| Question | Workbench | Relay | Fieldnotes |
|---|---|---|---|
| What is the main organising object? | Destination/project workspace | Current scan and next action | Spool/material record |
| What is easiest at first glance? | Compare spool, project and result | Know what to do next | Recognise and browse materials |
| Where do details live? | Adjacent review/context regions | Progressive stages and edit views | Record inspector and review surface |
| Best natural Mac role | Repeated preparation and inspection | Setup plus continuation of phone flow | Collection maintenance and label work |
| Best natural phone role | Compact workspace task | Primary scan-to-handoff interface | Scanned material detail and use action |
| Main design risk | Too much visible context | Too many transitions for frequent users | Collection work eclipses the immediate scan |
| Useful future expansion | Explicit destination contexts | Per-target guided handoffs | Provider-independent material relationships |

These are qualitative fit judgments, not usability-test scores. There is no evidence yet that one visual treatment is faster or preferred by the user.

## Coverage and deliberate omissions

Each concept includes an initial preparation or material view, record selection, add/edit, mapping/unmapped behavior, archive/restore, prepared result, open-request state, confirmation, activity, labels, and connection/pairing examples. Interaction paths are local simulations. The record editor's visual arrangement is exploratory; production field rules remain defined by the audited service.

Not every server rejection is a separate clickable scene. The complete specification must still include rate limiting, session expiry mid-operation, stale edits and project replacement, duplicate requests, archive changes during review, invalid project/ZIP constraints, empty collections, and long historical filenames. Those are listed in the inventory and brief, not claimed as fully implemented behavior in these studies.

Search, filters beyond current/all handoffs, guided acknowledgement checklists, consolidated navigation, and richer recovery are proposed presentation/interaction improvements. They need a production design and implementation pass. Multi-printer operation, live slicer updates, telemetry, weight tracking, NFC, and AMS mapping are neither implemented nor simulated as working current features.

## Suggested direction for the next decision

Start by evaluating **Relay for the phone** and **Workbench for the Mac** against the same sample handoff. They fit the already demonstrated device roles: scan and choose on the phone, register and inspect on the Mac. Use Fieldnotes to judge how much collection depth the product should expose and whether its quieter material presentation is preferable.

A hybrid should inherit clear object/state meanings, not all the visible chrome of every concept. The next step is to choose a dominant organisation, retain useful patterns from the alternatives, and specify the unresolved states before changing the production interface.
