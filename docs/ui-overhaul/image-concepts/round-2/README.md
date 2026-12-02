# Fresh imagegen concepts — round 2

November 2, 2026. Three new directions requested by the user. Built-in imagegen generation, without image references or CLI fallback. This round preserves the original concepts and does not replace the production UI.

## Grounding

The [functional brief](../../DESIGN-BRIEF.md) and [source inventory](../../UI-INVENTORY.md) remain authoritative. These static design proposals use the actual one-target X2D/Orca saved-project workflow, local spool records, explicit mapping, Mac-only project registration, physical QR label links, and separate preparation/open-request/user-confirmation states. Generated QR artwork is illustrative.

## Directions and exact prompts

Each generation request combines [common-brief.txt](common-brief.txt) (trailing whitespace removed), two newline characters, then its direction file. The complete exact requests are saved separately:

- **Switchboard:** spatial recipe/relationship map, dark surfaces, acid-yellow emphasis. [Direction](switchboard-direction.txt) · [Full request](switchboard-request.txt).
- **Passport:** durable spool identity and handoff receipts, crisp oversized typography and bold ink/red accents. [Direction](passport-direction.txt) · [Full request](passport-request.txt).
- **Mosaic:** approachable task trays and a compact phone composer, soft lilac, peach and deep plum. [Direction](mosaic-direction.txt) · [Full request](mosaic-request.txt).

## Selected boards

| Direction | Image | UI coverage |
|---|---|---|
| Switchboard | [Final v2](switchboard-board-v2.png) | Dark source/spool/preset/output relationship recipe; phone identity and open-request check; full editor, pairing and label. |
| Passport | [Final v1](passport-board-v1.png) | Bold spool identity, prepared-copy receipt, phone record and later manual check; archive, labels, project registration, pairing and editor. |
| Mosaic | [Final v1](mosaic-board-v1.png) | Colorful preparation trays, phone composer and prepared-copy result; editor, connection recovery, labels and pairing roles. |

## Visual review and limits

All selected images were visually inspected against the actual workflow. Switchboard's [targeted refinement](switchboard-refinement.txt) changes the previous copy's Stage cell from Open requested to User confirmed, matching that historical job's confirmation. Its [first pass](switchboard-board-v1.png) remains available. The current phone job is a separate filename and still awaits the person's check. Passport and Mosaic retain their first passes.

Mosaic's small “After requesting open” panel is a separately labelled later-state example, not an assertion that opening was already requested on the prepared-copy screen. The boards preserve explicit uncalibrated mapping, separate source/output filenames, Material 1's update, and Material 2's preservation. Pairing identifies the Mac workspace; the code is displayed on Mac and entered on iPhone.

[manifest.json](manifest.json) records selected files, dimensions, byte counts, hashes, tool mode and prompt references. These are static visual proposals. Generated timestamps, local URLs, QR artwork and decorative imagery are illustrative; use actual service routes and generated labels during implementation. This review does not establish functional behavior, accessibility conformance or additional printer support. No application code, live spool data or user project was changed.

## Next

User feedback after this round prioritizes mobile and rejects generic card-heavy styling. Review the subsequent [mobile round 3](../mobile-round-3/README.md) before choosing a design or deliberate hybrid, then map all production states before implementation. This design-only round does not change app code, live records, or printer compatibility.
