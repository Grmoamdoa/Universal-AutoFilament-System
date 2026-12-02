# Mobile concepts — round 4

November 2, 2026. User feedback on round 3: the designs were boring, simple and too alike. The shared three-screen/table composition constrained the alternatives too much. This round changes visual composition, navigation, information hierarchy and representative screen coverage, rather than producing light/dark/type variants.

## Directions

- **Tangent:** material-led imagery and an integrated project-review sheet. Explores identification and review, without forcing every later state onto the board.
- **Vector:** destination-first mobile instrument with Source / Material / Copy segments, a relationship canvas and a focused inspector.
- **Cut:** bold material-color typography, a material index and dramatically different preparation/result/check compositions.

The [shared truths](common-truths.txt) constrain behavior only. Each complete request combines those truths (trailing whitespace removed), two newline characters, and its direction: [Tangent](tangent-direction.txt), [Vector](vector-direction.txt), [Cut](cut-direction.txt). All three boards were generated and visually reviewed using built-in imagegen, without image references or CLI fallback.

The [inventory](../../UI-INVENTORY.md) remains authoritative. Secondary routes hold editing, archive/restore, mapping, labels, pairing and wider history; they need not dominate every concept screen. The common saved-project and handoff state distinctions still apply.

## Selected images and exact requests

| Direction | Image | Complete exact request | Structural difference |
|---|---|---|---|
| Tangent | [Board v1](tangent-board-v1.png) | [Prompt](tangent-request.txt) | Material-led landing, compact action dock and a focused project-review sheet. |
| Vector | [Board v1](vector-board-v1.png) | [Prompt](vector-request.txt) | Project-first segments, transformation canvas, attached inspector and event rail. |
| Cut | [Board v1](cut-board-v1.png) | [Prompt](cut-request.txt) | Material index, oversized typographic action zones and stage-specific compositions. |

## Review scope

All three selected boards were visually inspected for mobile composition, structural diversity and saved-project semantics. Tangent intentionally explores only identification and review; later preparation/open/check routes require additional screens. Vector shows preparation and open request as sequential events while the user's check remains pending. Cut distinguishes a prepared file, requesting its opening, and manual confirmation. The selected preset and untouched Material 2 remain explicit in relevant reviews.

These are static concepts, not functional UI. Material imagery, secondary selector swatches, sample workspace names and event times are illustrative. Use authoritative record colors and real service state in implementation. [manifest.json](manifest.json) records dimensions, hashes, exact prompt references, tool mode and limits. No app code, live spool data, user projects or printer state changed. Supporting screens, error/recovery states, device behavior and accessibility still need specification and verification after selection.

## Next

The user found **Tangent and Cut's styling more interesting**. Focus subsequent visual development on these two and a deliberate hybrid. Tangent offers material-led imagery and a focused review sheet; Cut offers strong typography and decisive action areas. Those strengths are a design interpretation of the feedback, not approval of every component or navigation choice. Vector remains exploration history.

The user authorized the proposed [round-5 refinement](../mobile-round-5/README.md): Tangent refined, Cut refined and a deliberate hybrid, using these preferred boards as references. Review that round before selecting navigation and specifying the remaining production states. Production implementation remains undecided.
