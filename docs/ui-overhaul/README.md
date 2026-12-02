# UI overhaul design package

October 31, 2026. Design exploration is complete for review; no direction has been selected or implemented in the production app.

## Read in this order

1. [Current UI inventory](UI-INVENTORY.md): the complete source-based account of visible elements, dynamic behavior, fields, labels, device rules, errors and hidden scaffolds. Descriptions separate function from appearance.
2. [Functional design brief](DESIGN-BRIEF.md): 24 requirement groups, shared object/state meanings, a state matrix, device roles and design freedom.
3. [Concept directions](CONCEPT-DIRECTIONS.md): detailed screen/interaction descriptions, phone and Mac treatment, tradeoffs, coverage and proposed next decisions.
4. Explore **Relay**, **Workbench**, and **Fieldnotes** in the concept carousel. Navigation, selection, editing and handoff actions are local demonstrations with simulated data.
5. Review the [imagegen concept boards](image-concepts/README.md) for detailed raster visual directions based on the same inventory. Their exact generation and refinement prompts are saved alongside the images.
6. November 2: review [three fresh imagegen directions](image-concepts/round-2/README.md)—Switchboard, Passport, and Mosaic. These completed, visually reviewed boards explore new relationship, identity-document, and task-tray organisations while retaining the same workflow. Their prompts and file manifest are included.
7. Latest user feedback: focus on mobile, with a modern, high-end aesthetic and fewer generic cards. [Mobile round 3](image-concepts/mobile-round-3/README.md) is complete: Index, Nightfall and Offset use complete phone pages, typography and a focused handoff flow. Selected images, exact prompts and visual review notes are included.
8. Subsequent feedback found round 3 boring, simple and too alike. [Mobile round 4](image-concepts/mobile-round-4/README.md) is complete and visually reviewed, with materially different composition and interaction structures: Tangent, Vector and Cut. Exact prompts and a file manifest are included.
9. The user found Tangent and Cut's styling more interesting. These are the preferred visual directions for refinement and hybrid exploration; navigation and production implementation remain undecided.
10. The authorized [round-5 refinement](image-concepts/mobile-round-5/README.md) is complete and visually reviewed: Tangent refined, Cut refined and a Tangent × Cut hybrid. Exact prompts, ordered references, selected images and a file manifest are included.
11. The user favors the hybrid and asks for less oversized text and more illustrative communication. [Round 6](image-concepts/mobile-round-6/README.md) is complete and visually reviewed: smaller display text and compact labeled mapping, copy and Mac-check graphics, with exact requests and a file manifest.

## Concept source

The three editable sources are `concepts/relay.fragment.html`, `concepts/workbench.fragment.html`, and `concepts/library.fragment.html`. `concepts/gallery.template.html` supplies the variant wrapper. From the project root, rebuild the combined fragment with:

```sh
.venv/bin/python scripts/build_ui_concepts.py
```

The result is `concepts/index.fragment.html`. It expects the visualization host's carousel, optional Lucide icons and optional Tweak design controls. It is a fragment, not a standalone production page. The host supplies navigation between variants; each concept implements its own local mock interactions.

## Verification and limits

- Extracted scripts for all three concepts pass the bundled Node syntax check.
- Chrome native UI review verified Relay's review → prepared copy → open request → checklist → user-confirmed sequence.
- Chrome review verified Workbench's distinct prepared, open-request and user-confirmed states, with exact demo-copy identity.
- Chrome review verified Fieldnotes' review → prepared copy → open request → activity record → user-confirmed sequence.
- Chrome's iPhone 16 device preview (393 × 852 CSS pixels, with the preview wrapper's own inset) was used to inspect the phone compositions. Fieldnotes' selected material opens its detail surface on the phone. Desktop review used the docked Chrome viewport at approximately 1155 CSS pixels.
- Small-screen wrapping and the catalog's column containment were refined after review. The walkthrough checks are representative, not an exhaustive browser/accessibility or server-error test suite.
- Console messages observed during review concerned preview/extension resource policies and development source maps; no concept-script exception was observed in the inspected console state.

No live spool edits, pairing, 3MF generation, Orca launch, label printing, or printer actions were performed by these concepts. Labels are illustrative layout previews. Data validation, persistence, concurrency, real downloads and service failures still require implementation/testing after choosing a production design. The existing 31-test application baseline is prior evidence, not a fresh application test run for this design-only work.

## Next

Review the hybrid's compact illustrative refinement, then resolve the phone's navigation/workflow composition, unresolved states and component map before implementing the overhaul. [PLAN.md](../../PLAN.md) remains the overall project plan.
