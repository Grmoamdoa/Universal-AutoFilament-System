# UI overhaul: functional brief and design freedom

Prepared October 31, 2026. Read alongside [the complete current UI inventory](UI-INVENTORY.md) and [the concept directions](CONCEPT-DIRECTIONS.md). This is a design brief, not a claim that the proposed layouts or improvements have been implemented.

## The product in one sentence

Identify a filament spool from its label, choose a saved project and destination, prepare a separate project copy using an explicitly mapped material preset, and help the user check that copy in the slicer.

The first real context is an iPhone and a Mac, with one X2D configuration and OrcaSlicer. The longer-term intention is to work across printers, slicers, and spool brands. The current prototype proves a narrower saved-project workflow; a design should leave room for that intention without presenting future integrations as available today.

## Three objects, three different kinds of truth

**Spool record.** A persistent identity for a particular record, with descriptive material facts and a stable label. Its name and other details can change without changing the identity. Software-test labeling is user-entered metadata; it does not mean the material has been tested. Nominal weight describes the record, not measured remaining filament.

**Preset mapping.** A deliberate relationship between that record and one supported material preset for a particular setup. A product link, a material-family name, and a color are insufficient to infer calibrated print settings. A starting preset can be available and mapped while still being uncalibrated. An unmapped record remains useful for recording details and labeling.

**Handoff.** A particular prepared copy of a particular saved project, for a particular target, using a snapshot of a particular spool revision. Preparation, requesting that Orca open it, and a person confirming its appearance are different events. None establishes that the physical spool is loaded or that a print is underway.

These distinctions should survive changes to terminology and information architecture. The interface does not need to display internal IDs everywhere to make them understandable.

## Requirements expressed without prescribing components

| ID | User need / behavior to retain | Content that makes it understandable | What remains open |
|---|---|---|---|
| R01 | Recognise where the user is and return to a useful starting point. | Product identity, current task/context, local-workspace scope. | Name treatment, navigation, hierarchy, whether a home view exists. |
| R02 | Understand whether the phone can access the Mac service. | Pairing, unavailable service, retry guidance, local-network context. | Connection hub, inline guidance, dedicated screen, compact persistent status. |
| R03 | Pair without losing the scanned spool context. | Eight hexadecimal characters, code source, expiry on service restart, invalid/limited attempts. | Single field versus grouped appearance, sequencing, contextual instructions. |
| R04 | Recognise the target and registered source project before preparation. | Target name/setup, actual saved filename, project availability, supported input constraints. | Target summary, workspace view, picker when there are actual alternatives, review stage. |
| R05 | Register or replace a supported project from the Mac. | Native unsliced `.3mf`, Mac-only availability, busy/success/error, destination association. | File-input treatment, dedicated desktop setup, replacement presentation. |
| R06 | Arrive at the intended spool after scanning. | Record name, material, color in text and swatch, test/archive/mapping state. | Single detail view, highlighted collection item, contextual inspector, guided journey. |
| R07 | Select a different spool deliberately. | Enough identity to distinguish similar records; visible current selection. | Lists, tables, tiles, searchable library, recent selections. Search is a proposal, not current capability. |
| R08 | Read the spool's descriptive facts and relevant provenance. | Brand, color name/hex, diameter, nominal weight, optional product/reference links. | Progressive disclosure, inline facts, detail panel, separate record page. |
| R09 | Create and edit records using the current fields. | Name, brand, material, color, color name, diameter, nominal weight, product link, software-test flag, explicit preset. | Grouping, stepwise form, sheet, page, inline editor. No additional business facts are required. |
| R10 | Choose an eligible preset and understand its status. | Exact supported option, material/diameter compatibility, uncalibrated starting-point note, optional source/guide. | Mapping embedded in edit, separate mapping task, comparison/inspector treatment. |
| R11 | Save an unmapped record, but avoid preparing from it. | Clear missing relationship and an available next action to map it. | Blocking treatment, inline explanation, resolution path. Do not make unmapped records look corrupt. |
| R12 | Archive and restore without destroying label identity. | Active/archive state and reversible action; old handoffs retain their snapshot. | Archive view, filter, collection section, record-level action. Permanent deletion is outside current scope. |
| R13 | Resolve an archived or unknown scan clearly. | Which record/link was scanned; whether restore or manual selection is appropriate. | Recovery page, record state, inline guidance. Never silently substitute another spool. |
| R14 | Understand what preparation will change. | Source project, target, selected spool/preset, Material 1 change, Material 2 preserved, separate output copy. | Dedicated review, compact job summary, persistent context, comparison language. |
| R15 | Prepare once and receive a discoverable result. | In-progress state, prepared-copy filename, completion/error, duplicate/retry semantics. | Action hierarchy, transition, result view, activity entry. No fake real-time percentages. |
| R16 | Request opening the exact prepared copy. | Filename, slicer destination, open requested versus launch failure. | Result panel, activity action, guided next step. Do not say "Applied" on launch alone. |
| R17 | Recover if the wrong project or no project appears in Orca. | Exact expected filename, preservation of existing work, explicit retry, download alternative. | Checklist, contextual help, recovery path. Current failed-launch UI needs improvement. |
| R18 | Record the user's own check of the result. | Expected material/color and filename; a distinct user-confirmed event. | Explicit acknowledgement, optional checklist, review page. A checklist is a concept proposal. |
| R19 | Find and understand previous copies without confusing their destination. | Filename, spool snapshot, source project, target, status, relevant actions. Default selected-spool/target scope and a clear wider history option. | Timeline, rows, cards, activity view, inspector. "All" currently means the latest 20 returned jobs. |
| R20 | Retrieve a prepared copy independently of launching Orca. | Download affordance and actual output filename. | Primary/secondary action and placement. Concepts simulate this; live output remains a 3MF. |
| R21 | Create a usable physical label and recognise its lifetime. | Scannable record URL, human-readable identity, test/material context, host-change dependency. | Label geometry, print layout, typography and density. QR needs an appropriate quiet zone in implementation. |
| R22 | Access all active labels and a selected record's label. | All-label versus single-label scope; archived direct-label behavior; route back to app. | Printable sheet, individual preview, contextual label access. Current printing uses the browser command. |
| R23 | Recover from invalid inputs and stale state without losing work. | Field-specific error, changed-record/project explanation, preserved draft where possible, next resolution action. | Inline validation, summary, recovery view; unify inconsistent limits before implementation. |
| R24 | Use the app on a phone, a desktop, and with assistive input. | Labels, focus, keyboard operation, adequate targets, text alternatives, meaningful status announcements, reduced motion. | All layout and styling; the task should adapt to the device rather than merely shrink. |

## Important state families

The mockups illustrate representative states. The production overhaul should cover the full matrix in [the inventory](UI-INVENTORY.md), including conditions that are difficult to reach in a short interactive concept.

| Family | States that need distinct meaning | Useful resolution |
|---|---|---|
| Workspace access | Loading; paired/loopback-authorised; pairing needed; invalid code; too many attempts; Mac/service unavailable. | Retry access or pair; retain scan context. |
| Source project | None registered; supported ready input; registering; invalid/sliced/incompatible/oversized input; source changed. | Register from Mac, correct the source, refresh the destination. |
| Spool identity | Active mapped; active unmapped; test record; archived scan; unknown scan; no active spools. | Edit/map, restore, create, or deliberately choose another record. |
| Editing | New draft; existing revision; saving; saved; field error; concurrent edit; uncertain response/retry. | Preserve draft and committed identity; never silently duplicate or overwrite. |
| Preparation | Blocked; ready; preparing; copy prepared; rejected stale selection; failed preparation. | Explain the blocker and resolve it without presenting success prematurely. |
| Opening | Not requested; requesting; open requested; open failed; different project/recovery; user confirmed. | Check expected copy, retry deliberately, download, record a human check. |
| History | Selected scope empty; selected scope populated; all returned jobs; historical snapshot differs from current record. | Clear scope and identity; continuity without rewriting the past. |
| Labels | All active; one selected; archived direct label; unavailable host; changed host. | Accurate print scope, service availability guidance, host migration/reprint when required. |

## Device roles

On the **iPhone**, scanning should land at a recognisable spool, preserve that identity through pairing, and lead quickly to an appropriate target/project review. A person standing near a printer benefits from a clear next action, readable material identity, and a route back from connection or mapping problems. Long technical setup and the entire inventory do not need equal prominence at that moment.

On the **Mac**, registration, comparing project/spool context, editing records, reviewing outputs, and printing labels deserve efficient access. The Mac experience may be a workspace rather than a larger phone flow. The same record and handoff meanings should connect the two experiences.

A future multi-printer design should make the target explicit and preserve per-target job identity. Multiple targets, actual printer status, AMS slots, remaining-weight data, NFC, and additional slicer integrations are future capabilities. They should not appear as operational features in the current redesign. A disabled placeholder for every imagined capability would add clutter without helping the present task.

## Boundaries of this design round

### Mobile direction after user feedback — November 2

Prioritize the mobile experience in the next concepts. The user wants a more modern, high-end result and rejected the generic card-heavy treatment. Use complete pages, deliberate typography, strong spacing and alignment, restrained color and separators, and one dominant action at each handoff stage. This is a visual and hierarchy preference, not a request to remove functions. Supporting record management, labels, history and setup should be reachable through secondary routes rather than compressed into the active scan-to-copy page. [Mobile round 3](image-concepts/mobile-round-3/README.md) explores this direction.

Further feedback rejected round 3 as boring, simple and too similar. Restraint alone is insufficient: the alternatives must vary in composition, navigation, information architecture and visual personality. The [round-4 exploration](image-concepts/mobile-round-4/README.md) loosens the shared screen structure and uses material-led imagery, a project instrument, and bold graphic typography as distinct approaches. Do not interpret the earlier dislike of generic cards as a ban on purposeful imagery, sheets, color or visual ambition. Keep behavioral truth shared, not the exact layout.

The user subsequently found **Tangent and Cut's styling more interesting**. Concentrate visual refinement on those directions and a deliberate hybrid. Material imagery, expressive typography and strong action areas are useful design hypotheses from those boards. This feedback favors styling; it does not select the navigation, approve every component, or establish a production implementation choice.

The user authorized the proposed next visual round: [Tangent refined, Cut refined and Tangent × Cut](image-concepts/mobile-round-5/README.md), using the preferred boards as image references. Preserve their recognizable visual strengths while checking representative saved-project stages. This authorization covers concept refinement; final navigation and production implementation remain separate next steps.

The user now favors the **hybrid** and questions space spent on oversized text. [Round 6](image-concepts/mobile-round-6/README.md) explores a compact illustrative refinement. Reduce heading/action-text and photo footprint while retaining readable body text and touch targets. Use labeled graphics for material mapping, separate-copy creation and the expected Mac check. Keep exact filenames, preset identity, uncalibrated status and handoff state in readable text. Graphics must not imply AMS routing, physical loading or automatic Orca readback. Navigation and secondary/error routes still require specification.

- Retain a complete route through the existing workflow. Reorganisation, clearer copy, search/filter proposals, progressive disclosure, and more explicit recovery are fair design exploration.
- Use the known sample materials to compare concepts. Colors identify material records; they do not imply user ownership or physical validation.
- Treat profile names, filenames, material types, and status distinctions as real information. Treat new names, spacing, typefaces, themes, navigation and component composition as choices.
- Resolve the nominal-weight limit mismatch, backend-only material variant, long labels, draft preservation, failed-open actions, and host migration during implementation planning. The inventory records what exists; the concepts do not silently make those backend changes.
- No remaining-filament meters, print progress, success rates, online-printer indicators, calibrated checkboxes, or inferred physical loading should be added without a real underlying feature and evidence source.

## Review and implementation exit criteria

The design exploration is ready for review when the functional inventory and distinct concepts can be assessed together. Following the mobile-focused feedback, the next decision is the phone's page composition, primary-action hierarchy and handoff transitions; supporting Mac setup should follow the same selected visual system. A deliberate hybrid remains possible.

The deliverables include interactive studies and the user's requested [imagegen raster boards](image-concepts/README.md). The boards make visual direction concrete; generated microcopy, illustrative label graphics and fictional sample timestamps are not new product functionality or runtime evidence.

November 2: a [fresh second imagegen round](image-concepts/round-2/README.md) adds Switchboard, Passport, and Mosaic. The same R01–R24 requirements apply; this is additional visual exploration, not an expansion of backend capabilities or a selected production design.

Before coding the production overhaul, choose the navigation and mobile landing pattern; resolve the small data/validation decisions above; specify empty, error and recovery states; and create a component/state map back to R01–R24. Then implement against the existing service contracts and recheck scan identity, draft/concurrency protection, project preservation, handoff status, labels, and accessibility.
