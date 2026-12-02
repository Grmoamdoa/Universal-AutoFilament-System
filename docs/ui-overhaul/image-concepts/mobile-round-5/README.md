# Tangent, Cut and hybrid refinement — round 5

November 2, 2026. The user preferred Tangent and Cut's styling and authorized the proposed next round: refine each and explore a deliberate hybrid. Production navigation and implementation remain undecided.

## Deliverables

- **Tangent refined:** retain material imagery, condensed type and focused review sheet; extend the design to the prepared-copy result.
- **Cut refined:** retain bold material typography and stage-specific compositions; improve readability, control ergonomics and secondary swatch accuracy.
- **Tangent × Cut hybrid:** combine Tangent's material imagery/review approach with Cut's typography/action strips in a coherent blue, ink and bone-white system.

Generation and visual review are complete using built-in imagegen. Each request is [common-truths.txt](common-truths.txt) (trailing whitespace removed), two newline characters, then the direction file. Complete exact request files are saved alongside these sources: [Tangent](tangent-direction.txt), [Cut](cut-direction.txt), [Hybrid](hybrid-direction.txt).

## Reference images

The source images were visually inspected before use. Tangent refinement uses [round-4 Tangent](../mobile-round-4/tangent-board-v1.png); Cut refinement uses [round-4 Cut](../mobile-round-4/cut-board-v1.png). The hybrid uses both in that order, with their roles stated explicitly in its prompt. These are reference-guided refinements/synthesis, not unrelated new directions or raster edits made in code.

The [functional inventory](../../UI-INVENTORY.md) remains authoritative. Saved-project source/output identity, explicit uncalibrated mapping, Material 1 versus preserved Material 2, and preparation/open-request/manual-check distinctions remain required. Representative boards need not show every secondary or intermediate state.

## Selected boards and exact prompts

| Direction | Selected image | Complete request | Coverage |
|---|---|---|---|
| Tangent refined | [Final v2](tangent-refined-v2.png) | [Prompt](tangent-request.txt) · [Result-page refinement](tangent-result-refinement.txt) | Material identity, focused review/Prepare action, flat prepared-copy result/Open action. |
| Cut refined | [Final v1](cut-refined-v1.png) | [Prompt](cut-request.txt) | Material/review, prepared copy, later open-request/manual-check state; clearer source/target and corrected swatches. |
| Tangent × Cut | [Hybrid v1](hybrid-v1.png) | [Prompt](hybrid-request.txt) | Blue material identity and Review entry; prepared result; later Open requested/manual-check state. |

## Visual review and limits

All selected boards were visually inspected. Tangent's [first refinement](tangent-refined-v1.png) is retained; a targeted edit removed unnecessary result-page containers and the decorative file icon, preserving the first two screens. Its final page remains Copy prepared with Open in Orca as the next action. Cut and the hybrid distinguish prepared output from a later open request and leave the person's check pending. The hybrid intentionally omits its intermediate project-review/Prepare screen; Review copy leads to that step before the depicted result.

[manifest.json](manifest.json) records dimensions, byte counts, hashes, exact prompts and ordered reference files/roles. Imagery is illustrative, and these are static concepts. Final fonts, long-content behavior, responsive spacing, contrast/accessibility, secondary routes and recovery states require implementation specification and verification. No application code, live record, user project or printer state changed.

## Next

The user likes the hybrid and asks for less space spent on oversized text, with more illustrative communication. Continue with [round 6](../mobile-round-6/README.md), which refines that visual base rather than introducing unrelated styles. Phone navigation, supporting routes and remaining states still need specification before production implementation. No live app, user data or printer behavior is changed by this design round.
