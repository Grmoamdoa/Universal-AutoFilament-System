# Mobile concepts — round 3

November 2, 2026. User feedback: focus on mobile; make the design more modern and high end; avoid generic card-heavy interfaces. This round uses three new built-in imagegen requests, without image references, to change the composition rather than restyle the previous boards.

## Revised visual brief

- Design complete iPhone pages with deliberate typography, alignment, whitespace and restrained separators.
- Make the active task clear with one dominant bottom action. Use progressive disclosure and secondary navigation for supporting features.
- Avoid floating cards, nested rounded containers, dashboard grids, decorative gradients, glass, 3D spool illustrations, oversized success icons and rows of status pills.
- Show the same three representative stages in each direction: scanned spool with project review; copy prepared; open requested with a pending personal check. Treat preparation, launch request and confirmation as different events.
- Keep setup, full editing, archive/restore, all-label printing and wider history reachable rather than cramming them into the scan-to-copy page. The [inventory](../../UI-INVENTORY.md) and [functional brief](../../DESIGN-BRIEF.md) remain authoritative.

## Directions

1. **Index** — exacting light utility; large sans-serif material identity, rules and aligned text.
2. **Nightfall** — composed dark instrument; quiet surface, disciplined type and restrained material-blue accent.
3. **Offset** — contemporary editorial direction; warm neutral ground, expressive type and a strong color edge, still a practical tool.

Each board contains only three large mobile screens. The prepared copy and open-request state remain separate; confirmation is pending on the last screen.

## Selected images and exact prompts

| Direction | Selected image | Complete generation request |
|---|---|---|
| Index | [Board v1](index-board-v1.png) | [Exact prompt](index-request.txt) |
| Nightfall | [Board v2](nightfall-board-v2.png) | [Exact prompt](nightfall-request.txt) · [Targeted refinement](nightfall-refinement.txt) |
| Offset | [Board v1](offset-board-v1.png) | [Exact prompt](offset-request.txt) |

Each complete request is [common-brief.txt](common-brief.txt), with trailing whitespace removed, followed by two newline characters and the corresponding direction file: [Index](index-direction.txt), [Nightfall](nightfall-direction.txt), [Offset](offset-direction.txt). All requests used built-in imagegen; no CLI fallback or raster editing in code was used.

## Visual review

All three selected boards were visually inspected. They emphasize the phone, remove the earlier dashboard/card composition, retain explicit uncalibrated mapping and source/output identity, and show Material 1 changing while Material 2 is preserved. Nightfall v2 replaces a misleading “has been opened in Orca” sentence with “Opening was requested on your Mac.” Its [first pass](nightfall-board-v1.png) is retained for traceability. Copy preparation does not imply launch, and launch does not imply the person's check.

[manifest.json](manifest.json) records dimensions, hashes, prompt references and review scope. These are static design studies. The overflow and navigation imply supporting routes; full editing, pairing, archived/unknown scans, errors and accessibility still need detailed state specifications and implementation testing. No production UI, live spool data or user project was changed.

## Next

The user rejected this round as boring, simple and too alike. Continue with [round 4](../mobile-round-4/README.md), which varies composition, navigation and screen coverage rather than applying three visual skins to the same structure. This round is retained as exploration history; no direction was approved.
