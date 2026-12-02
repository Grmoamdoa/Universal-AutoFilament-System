# Current UI and behavior inventory

**Audit date:** 2026-10-31. This is a source audit of the current rendered interface and its behavior, using `web/index.html`, `web/app.js`, `web/style.css`, `server.py`, `autofilament/catalog.py`, `autofilament/spools.py`, and the project test suite as supporting evidence. It describes the UI as implemented, not a target design. IDs below are stable HTML IDs where available; generated elements are identified by class or role. Line references use repository-relative paths and refer to the audited source version.

This inventory is intended to support a broad design overhaul. It describes content, behavior, states, constraints, and open design latitude without prescribing a visual system, palette, navigation model, or component placement.

## 1. Product boundary and actual capability

The interface is a local prototype for selecting a saved OrcaSlicer project and a spool record, then generating a fresh unsliced project copy with a mapped filament preset. It may request the Mac to open that copy in OrcaSlicer, and it can download the generated file. It does not connect to a printer, start a print, read back the live Orca GUI, or know whether a spool is physically loaded. A user confirmation is an explicit user action, not telemetry. Do not describe the UI as having printer telemetry, verified loaded-spool state, measured remaining spool weight, usage tracking, or live slicer readback.

There is one configured target: **X2D · first pilot**. Supported native project registration is constrained to an unsliced OrcaSlicer 2.4.2 project for the factory X2D 0.4 mm profile with two material entries. Only **Material 1** is selectable/changeable; Material 2 remains as saved. The interface has a target selector and a hidden material-slot selector scaffold, but the slot selector is always hidden and backend preparation rejects anything other than target `x2d`, slot `0` (`server.py:185-207, 209-217`; `web/app.js:147-207, 520-522`).

There are five preset mappings in `autofilament/catalog.py`: Bambu PLA Basic, Generic PLA-CF, Bambu PETG HF, Generic TPU, and the TPU Air software test mapping. The initial catalog seeds three spool records: TPU Air test, sample orange PLA, and sample blue PETG (`autofilament/catalog.py`). The TPU Air test uses manufacturer-derived settings and is explicitly uncalibrated. All mappings are starting software presets, not physical spool validation. `material_variant` is accepted and preserved by the backend, but there is no corresponding form field or rendered value today (`autofilament/spools.py`; `web/app.js:72-84, 486-496`). A project report exists in backend preparation metadata, but `/api/state` omits it from the UI payload; it is not a user-facing print validation report.

## 2. Global shell, identity, decorative elements, accessibility

| Stable element | Purpose and information | Action, states, and context | Design latitude |
|---|---|---|---|
| `body`, `.shell` | Shared page canvas, centered content boundary; current background is warm cream. | Used on desktop and phone; shell contracts at 780/620/380 px CSS breakpoints. | All visual treatment, density, and responsive structure can vary while preserving readable access to the same functions. |
| `.topbar`, `.brand`, `.brand-mark`, `.brand-name` | Brand “spool&studio”; geometric spool-like SVG mark. Brand link has accessible name “Spool and Studio home” and returns to `/`. | Mark is decorative to assistive tech; brand link remains actionable. | Brand identity treatment can be revised; keep an understandable home affordance and accessible name if retained. |
| `.local-pill`, `.status-dot` | “Local to this Mac” context marker and green dot. | Static status styling, not a live connection/health sensor. | Wording/representation can vary; it must not imply printer connection or online cloud service. |
| Header `/labels` link | “Print labels” shortcut. | Opens label page; arrow is aria-hidden. | Label access may be represented differently. |
| `.hero`, `#hero-title`, `.hero-lede` | Eyebrow “YOUR NEXT SPOOL, READY TO SLICE”; heading “Match a spool. Prepare a project.”; copy says scan spool and prepare a fresh copy. | Static introduction. | Content hierarchy and illustration can change; avoid implying slicing/printing happens automatically. |
| `.hero-illustration` and descendants | CSS-built spool, orbit rings, sparks, “Made for your next job” note; `aria-hidden=true`. | Purely decorative, pointer-inert on narrow phone layout. | Entire decorative treatment is free to replace/remove. |
| `.hero-badges`, `.pilot-badge`, `#prototype-badge` | Workspace shows “X2D · FIRST PILOT” and “PROTOTYPE”. | Prototype badge is a visible status marker, not a toggle. | Exact presentation can change, but prototype and target scope should remain legible. |
| `#phone-address`, `#lan-link`, `#loopback-note` | Conditional Mac-browser helper to open the workspace on an iPhone at the local LAN URL. | Shown only if API state includes a LAN URL and page is on Mac loopback host. If LAN is enabled, link text/href is the service URL; note explains the current page uses a Mac-only loopback address. Hidden for phone clients, non-loopback host, or no LAN URL. Link should be opened on same local network. | Format and placement are open; keep URL copyable/usable and distinguish Mac loopback from the phone-reachable host. Never present a LAN URL as internet-accessible. |
| `.site-footer` | “AutoFilament · local prototype” and “Saved-project pilot.” | Static footer appears regardless of auth/workspace state. | Decoration and text styling can change; local/prototype context is relevant. |
| `#toast` `.toast` | Transient success/error/action feedback; `role=status`, `aria-live=polite`. | Text is replaced and shown for about 3.2 seconds. It does not accept pointer events. | Motion/placement/visual style may vary; important errors also appear inline or in state where applicable. |
| `.skip-link` | “Skip to content” jumps to `#main`; visually moved offscreen until focus. | Keyboard focus reveals it. | Styling is free; preserve keyboard discoverability and destination. |
| Focus rules / reduced motion | `:focus-visible` outline covers buttons, inputs, selects, links and summaries; hidden file input has a focus-visible label outline. `prefers-reduced-motion` reduces animation and transitions. | Keyboard and reduced-motion contexts. | Focus contrast and reduced-motion support are requirements; exact styling is open. |
| Live/status semantics | Pair, upload, spool form and prepare messages use live status regions; scan warning and global error use alert semantics; spool details/selection summary are live regions; loading is polite live region. | DOM is dynamically refreshed as state changes. | Preserve meaningful announcements and label/control associations if the UI is reorganized. |

The CSS currently uses cream/paper backgrounds, deep green ink/actions, coral accents, muted gray-green text, gold status accents, serif display headings, rounded bordered surfaces and soft shadows. This is descriptive only; a redesign is free to change palette, type, surfaces, geometry and placement. The current compact phone layout stacks workflow sections under 620 px and changes job cards to a single column; this responsive behavior is part of the current interface, not an architectural requirement (`web/style.css`).

## 3. Connection and top-level UI states

### `#loading-state`
Initially visible while `GET /api/state` resolves: spinner and “Connecting to your local workspace…”. It is hidden after success or failure. Spinner is decorative; section is polite live region.

### `#pair-panel`, `#pair-form`, `#pair-code`, `#pair-message`
Shown if the service responds with `authenticated:false`. Copy asks the phone user to enter the code displayed in the Mac server window, and says the code stays valid until service restart. Field is required, maximum 8, text input mode, uppercase autocapitalization, no autocomplete/spellcheck, and browser pattern `[A-Fa-f0-9]{8}`. Thus the displayed eight-character code is hexadecimal, not arbitrary alphanumeric. Submit button is “Connect”; it disables while submitting and inline message changes to “Connecting…”, “Connected to your Mac.”, or server/client error.

Backend creates an uppercase eight-hex code at service startup. Pair endpoint allows at most 10 attempts per client IP in a rolling minute; comparisons are case-insensitive after trim. Successful pairing sets an HttpOnly, SameSite=Strict cookie; session tokens live in process memory, so service restart invalidates phone sessions and creates a new pairing code (`server.py:61-68, 325-332, 408-423`). There is no separate sign-out/session management control. A LAN phone must use the local address and pair. Loopback clients are treated as authenticated without pairing.

**Validation gap:** HTML enforces the hex pattern and length on ordinary form submit, but the JS/API path does not add a custom code validator or format-specific error; server comparison produces the mismatch error. Do not imply an account/password flow.

### `#error-state`, `#error-copy`, `#retry-button`
Shown when state fetch fails. Heading “Can’t reach this Mac”; copy either suggests checking local service and refreshing for fetch failure or shows the returned error. “Try again” reruns state loading. This error view is separate from the pairing view and main workspace. It does not expose diagnostics beyond the message.

### `#workspace`
Shown only when state says authenticated. Contains target/project and spool workflow, prepared-copy history, and local footer. It is hidden while refreshing. `render()` rebuilds target/project/spool/jobs content and readiness based on latest state.

## 4. Step 01 — saved project and destination

| Stable element | Purpose and information | Action, states, validation/gating | Context and latitude |
|---|---|---|---|
| `.project-card`, `#project-title` | Step 01, “Choose your project”; says original stays as-is. | Static workflow heading and explanation. | Can be restructured while keeping project registration understandable. |
| `#target-select` | Label “Printer & project target”; populated from state. Current sole option is `X2D · first pilot`. | Selection change re-renders project and readiness/history. Current backend has one target, so no practical alternate. | Preserve target identity/compatibility constraints if more targets appear. |
| `#project-state` | Shows either ready row with filename, printer model (fallback X2D), “saved project ready” or empty “No project registered for this target yet.” | There is one registered project per target; registering another replaces target’s saved project. | Surface the actual selected saved project and readiness. Avoid suggesting the project has been printed or sliced. |
| `#upload-row`, `#project-file`, `.upload-button` | Mac-local file input styled as “Choose .3mf on this Mac”. Accepts `.3mf` and 3MF MIME. | Entire row hidden on non-loopback clients; phones are told to register from Mac. On Mac, choose file sends bytes to `/api/projects` with target id and filename, then refreshes state. Busy state uses `aria-busy`, loading message names file, success message/toast confirms registration; error shown inline. Input is cleared after attempt. | Local Mac browser context only. UI can change, but upload capability remains Mac-only. |
| `#upload-note`, `#upload-message` | Explains target association; tells phone client to use Mac local page. | Note differs if project exists vs absent and by Mac/phone context. | Wording can vary, but context/next action must be clear. |
| Upload constraints | Backend accepts max 128 MiB. Filename must end `.3mf`; inspection must report supported native unsliced project saved by Orca 2.4.2, factory X2D 0.4 mm profile, two material entries. Project inspection errors surface through server error response. | A successful file is saved locally and project metadata returned without internal path. Existing registered project is replaced. | These are substantive product limitations; the file picker’s accept attribute is only a convenience, not full validation. |
| `.setup-details` | Expandable “Orca setup notes”. Explains native unsliced 3MF, OrcaSlicer 2.4.2 profiles, complete project copy, check filename/material before slicing, choose “Open as project” if offered, and TPU Air is uncalibrated software test with manufacturer-derived settings. | Native `<details>` disclosure with keyboard-focusable summary; default closed. | Content is useful safety/context; exact disclosure format is open. |
| Material slot controls `#slot-wrap`, `#slot-select`, `#aux-slot-note` | Slot selector is scaffolded and can display slot 0 from project’s slot list, but `#slot-wrap` is always hidden. If project reports two+ slots, visible note says only Material 1 selectable and second material stays as saved. | JS sets selected slot to zero on project change; backend rejects nonzero slot. | Do not expose a misleading active choice. A future multi-slot capability would need explicit implementation; it is not current behavior. |

State consistency: preparation includes current project ID and SHA-256 plus selected spool revision. If the project changes after the UI has loaded, the backend rejects stale project ID/hash with “destination project changed. Refresh and choose it again.” The page does not poll continuously; refresh/state update is triggered by relevant actions, not live file monitoring (`web/app.js:570-595`; `server.py:232-237`).

## 5. Step 02 — spool selection, details, mapping and management

### Active spool selector and details

| Stable element | Purpose and information | Action, states, validation/gating | Context and latitude |
|---|---|---|---|
| `.spool-card`, `#spool-title` | Step 02, “Choose a filament”; says open a spool QR link or choose an active spool below. | Static workflow heading. | Keep scan and manual selection paths discoverable. |
| `#spool-list` / `.spool-option` | Group of active spool buttons. Each shows color swatch, name, material, mapped preset (or “Preset not mapped”), TEST or SPOOL badge, and selected radio-like mark. | Buttons use `aria-pressed`; choosing one updates selected state, details, label URL, summary, readiness, and filtered handoff history. Active only; archived records are excluded. If no active spools, “No spools are available yet.” | Color is supplemental; name/material/mapping and status need text. Device-independent. |
| Initial selection | With no scan path, first active spool is selected. On first render of `/s/{id}`, matching active spool is selected. | Selection survives re-render unless missing/inactive. Unknown or archived scan does not silently select a different spool. | Important QR-specific behavior. |
| QR scan warning / archived detail | Unknown ID: alert says label does not match current local list and suggests choosing active spool. Archived ID: alert says restore from Manage spools. Archived details include name + archived status, “cannot be prepared” and “Restore this spool” action. | Unknown scan can proceed if user manually selects a valid active spool. Archived scanned spool remains unselectable until restored; restore action updates revision and refreshes state. | Show identifier/record context without making an archived or unknown record look ready. |
| `#spool-details` | For selected active spool, detail line shows brand, color name, diameter, nominal weight; second line shows material, profile status, profile summary and profile note. Safe HTTP(S) links can appear for Product listing, Manufacturer guide and Preset source. | Hidden when neither selected spool nor archived scan. Links open new tab with `noopener noreferrer`; invalid/non-HTTP(S) URLs omitted. | All values are local record/preset metadata, not sensors or validation. Keep provenance distinctions. |
| `#spool-label-link` | “View / print label”. | Points to selected spool-specific `/labels?spool_id=…`, otherwise all labels. | Same function also exists globally/footer. |
| `#selection-summary` | Live summary: scanned spool selected, selected spool and preset, archived scan recovery, or unrecognized link guidance. | Changes as selection changes. | Can be restated/combined if the choice and gating remain clear. |
| `#prepare-button`, `#prepare-note`, `#prepare-message` | Primary action “Prepare updated copy”; note explains whether ready and what is missing. | Disabled unless project exists, active spool selected, spool has known compatible preset, and spool is not archived. Note priority: missing project; archived; unmapped; otherwise choose compatible spool. Submit creates fresh output; while running button disables and inline message says preparing. On success refreshes, announces copy prepared, shows toast, scrolls to history. On stale/bad request error, inline message appears and readiness recalculates. | Keep readiness and blockers explicit. Do not imply printer readiness or print start. |

### Spool manager and fields

The manager is expanded inline below selector actions, opened by “Add spool” or “Edit selected”; `#spool-manager` is initially hidden. It contains close button, optional edit/create form and “All spool records” list. Form opening scrolls it into view and focuses spool name. All records include archived records. Each row shows name, material and Active/Archived. Active rows have Edit and Archive; archived rows have Restore. There is no delete action.

| Field / ID | Current UI behavior and constraints | Backend behavior and mismatches |
|---|---|---|
| `#spool-name` | Required text, max 100 chars. | Trimmed, required, max 100. |
| `#spool-brand` | Optional text, max 80. | Trimmed, max 80. |
| `#spool-material` | Required text, max 32, datalist suggestions PLA, PETG, TPU, ABS, ASA, PA. | Uppercases; regex permits uppercase letters/digits and ` +./_-` with first char alphanumeric. Displayed validation example mentions PLA/PETG/TPU/ABS/ASA, but arbitrary syntactically valid values can be entered; preset compatibility still limits mapped presets. |
| `material_variant` | **Not rendered as a field.** | Backend editable/preserved up to 80 characters, omitted by form payload. Existing variant remains if update keeps same material; changing material without variant clears effectively via supplied details default. |
| `#spool-color` | Required native color input, default `#e99a50`. | Must be exact six-digit hex; normalized uppercase. |
| `#spool-color-name` | Optional text max 40. | Trimmed max 40. |
| `#spool-diameter` | Select 1.75 or 2.85 mm; default 1.75. | Exact numeric 1.75 or 2.85. Current five known profiles all use 1.75, so 2.85 cannot be mapped to any present profile. |
| `#spool-weight` | Required number, min 1, max 10,000 g, default 1000. Label says “Nominal weight (g)”. | Requires finite positive number, max **100,000** g. Frontend max is stricter than backend by factor 10. This is nominal record metadata; there is no remaining-weight field or consumption tracking. |
| `#spool-source` | Optional `type=url`, placeholder `https://…`; browser may enforce URL syntax. | Empty or HTTP/HTTPS URL with host, no username/password, no whitespace/control chars; validates malformed port. |
| `#spool-preset` | Select starts “No preset mapped yet”; options filtered by entered material and diameter; profile note says not validated for spool, unmapped spool cannot be prepared. | Backend accepts only listed profile and requires profile material and diameter to match. Known profile note and status are derived from trusted catalog; mapping itself is not calibration. |
| `#spool-test` | Checkbox checked for new record: “Software test record (no physical spool registered)”. Editing reflects saved `test_record`. | Boolean required if supplied; `physical_spool_registered` is inverse. Badge displays TEST when `test_record`, otherwise SPOOL. This is user-entered record labeling, not detection. |
| Hidden `#spool-id`, `#spool-revision` | Identify edit target/version. | Required exact revision on edits/archive; stale edit returns 409 and preserves current form with message. |
| `#spool-profile-note` | Live note explains preset summary and warns it is not validated for this spool, or says only known compatible mapping can be selected and unmapped spools cannot be prepared. | Based on trusted current profile list. |
| `#spool-form-message` | Save progress/success/error/conflict messages. | On successful create/update refreshes list, selects saved record, keeps form open for further edits; toast says saved. Duplicate create request conflict has special “previous save” message; stale edit says record changed elsewhere and directs to current list. |
| Form actions | Save spool; Cancel resets/closes form and clears create request identity. Close hides whole manager. | New create uses stable request ID for retry/idempotence. Backend validates and revision-bumps updates. No unsaved-changes confirmation. |

Archive/restore requires current revision and toggles archived flag while incrementing revision. Manager row action and scanned-record detail action both use it. Archiving removes a spool from active selector; a selected normal spool may fall back to another active one. Restoring makes it available again. A restored archived QR scan can be selected. Existing prepared jobs hold a spool snapshot so labels/history can still identify the historical choice after record edits/archive.

## 6. Handoff history and prepared copies

`#jobs-title` (“Your prepared copies”), `#jobs-scope`, `#jobs-history-toggle`, `#jobs-count`, `#jobs-list`, and `#jobs-empty` make up the history area. Backend state returns at most the latest 20 jobs total, ordered newest first. There is no pagination or way to retrieve older than those 20 via this interface. Default view filters those available jobs to current selected spool and target; “Show all handoffs” toggles to all returned jobs, and `aria-pressed` reflects mode. Scope sentence and count update. Changing spool or target re-filters. Empty messages differ between all-history and current selection; current empty copy suggests mapping a compatible preset if missing, otherwise preparing a copy.

Each generated `.job-card` contains output filename (fallback project name), selected spool snapshot/current fallback, project name and profile status. It shows a status label and action set:

| Backend status | Visible label / actions | Meaning and limitation |
|---|---|---|
| `prepared` | “Copy prepared”; “Open in Orca”; “Download copy”. | Copy exists locally. Open requests launch; download sends 3MF. |
| `open_requested` | “Open requested · check Orca”; “Open project again”; “I opened it”; “Download copy”; explanatory note. | OS process launch was requested; this does **not** confirm visible GUI/readback. User note says check Orca title filename, handle recovery prompt and choose Open project, check material, then confirm. Retry uses explicit retry flag. |
| `confirmed` | “User confirmed”; “Download copy”. | User clicked “I opened it”; it is not machine-verified. |
| `open_failed` / other | Generic status text styled as error, no action buttons under current renderer. Error is only attached as `title` on status element (hover tooltip). | Backend marks nonzero Orca exit (except 0 and 255) as open_failed and says saved copy remains. Current UI offers no retry or download on this state because action branching handles only prepared/open_requested/confirmed. This is a visible recovery gap. |

Open action disables button and changes it to “Requesting…”. API success refreshes state and toast says open requested/check title and material. API error restores button and shows toast. Backend can return “OrcaSlicer was not found in Applications” or a requirement to set Preferences → General → Project → Load behaviour to Load All; when error occurs the toast is the feedback path. Backend runs Orca with app-owned config, sets `open_requested` on process launch request, observes process exit asynchronously, and only detects process return code, not whether a window opened or project was loaded (`server.py:265-311`). A status can remain `open_requested` if the process exits with accepted return code 0/255, so it is not proof of GUI readiness.

“I opened it” disables and changes to “Saving…”; server permits confirmation only from open_requested; success refreshes and toasts “Your confirmation was recorded.” Failure restores button and shows toast. The control is a user assertion and should retain that meaning.

Download links directly fetch prepared 3MF output. Job metadata is retained in backend and state; state strips internal output path/report. Files are local to the Mac service. There is no delete/archive/history cleanup control.

## 7. Labels and QR routes

Label page is a separate HTML response at `/labels`, not the main application shell. It includes “Back to app”, a note that labels point to the current host URL, the browser Print instruction, and reminder that Mac service must be running and labels should be reprinted if network address changes. Default `/labels` renders active spools only. `/labels?spool_id=…` renders one requested spool, including archived if ID resolves. Each label displays generated QR SVG, escaped spool name, material, spool ID, and type line: Archived record; Test record · no physical spool; or Spool record, plus AutoFilament pilot. Print CSS hides nav and formats labels at nominal 55mm width, QR 38mm, dashed border; labels avoid breaking inside. QR SVG route `/qr/{id}.svg` generates QR for `{base_url}/s/{id}`. A scan route `/s/{id}` serves the app page; JS resolves ID against local records and handles active, archived, or unknown ID as above. Label HTML itself has no app CSS, no account/network sync, and instructs standard browser print. Direct SVG route requires authentication and known spool. There is no special print-dialog UI or label editor.

## 8. Errors, loading, disabled/hidden controls and recovery inventory

- Global initial fetch: loading view; fetch error: error view and retry.
- Unauthenticated: pair panel; successful pair reloads state; expired/restarted service session returns to pairing.
- Project upload: hidden off Mac loopback; busy state; inline error/success plus success toast; server-side file constraints may reject.
- Prepare: disabled until project + active spool + compatible known preset; selection changes recalculate; backend independently checks archive/revision/project hash/request id.
- Stale spool revision on preparation: server 409; UI displays returned error inline and recalculates. It does not auto-overwrite or silently retry.
- Spool edit/archive conflict: stale revision; form preserved and current data refreshed; archive toast may report error and refresh on 409.
- Preset select is dependent on material + diameter; changing material/diameter resets mapping to none. This is an intentional safety gate.
- Scan invalid/archived: warning/restore path; no auto-substitution.
- Job open API failures: toast only; process-level open failure can leave a history row with no actionable recovery controls.
- All async action controls generally disable during their own request; only upload uses explicit `aria-busy`; no global progress indicator for action requests.
- Hidden controls: upload row on phone; slot wrapper always; manager, form, details unless relevant; phone address unless LAN/Mac-local context; pair/workspace/error/loading mutually selected by refresh flow; native input itself visually hidden but label remains visible.
- Toast auto-dismisses; no persistent notification center.

## 9. Current capability/state matrix

| Dimension | Current supported states/values | What the interface actually conveys |
|---|---|---|
| Target | One: X2D first pilot | Only supported destination. |
| Project | None / one registered project per target | Saved filename and model readiness; no live change detection. |
| Project type | Unsliced native Orca 2.4.2, X2D factory 0.4mm, two material entries | Registration constraints and setup caveats. |
| Slot | Material 1 only; second entry stays saved | Slot picker hidden; note appears when multiple slots are detected. |
| Spool | Active, archived, unknown QR, software test vs physical record flag | Local editable records; no inventory sensor. |
| Preset | Five catalog mappings; unmapped or incompatible records block prepare | Mapping is a starting preset, not calibration. |
| Pair/session | Local auto-auth or paired phone session; process restart expires token and code | Eight hex code and same-network URL; no account. |
| Job | Prepared, open requested, user confirmed, open failed/other | Local file and handoff steps; no print status. |
| History | Selected spool+target or all; at most 20 returned jobs | No pagination or old-job search. |
| Weight | Nominal spool weight field only | No remaining weight or usage data. |
| Network | Local Mac loopback; optional same-LAN phone URL | LAN link helper only on Mac page; not a remote/cloud service. |

## 10. Neutral design requirements and gaps to keep visible

1. Keep the central task legible: select a registered saved project, select a spool, understand the preset mapping, prepare a fresh copy, then optionally hand it to Orca or download it.
2. Keep project and spool readiness blockers explicit; preserve server-side revision/hash conflict semantics and communicate refresh/reselection when state is stale.
3. Distinguish record facts, preset metadata, software test records, user-entered physical-spool flag, and user-confirmed handoff from anything measured or live. There is no printer telemetry, loaded spool readback, remaining spool weight, usage tracking, or live GUI confirmation.
4. Communicate single-target X2D and Material 1-only scope. Never make hidden slot scaffolding appear to be available multi-material routing.
5. Keep the Mac-only project upload restriction and phone pairing/LAN context understandable. The eight-character pairing code is hexadecimal and expires with service restart; phone session also expires on restart.
6. Make QR scan outcomes distinct: active match selected; archived match needs restoration; unknown ID needs a manual active selection. Do not silently substitute a different spool.
7. Preserve spool management: create/edit/archive/restore, revision conflicts, preset compatibility, and product/source links. Current nominal-weight HTML/backend limits differ (10,000 vs 100,000 g); material variant is backend-only; 2.85 mm has no currently compatible preset.
8. Explain the handoff boundary. “Open requested” is not verified GUI loading; “I opened it” is user confirmation. Open failure currently leaves no retry/download action despite backend retaining the copy. This is a useful recovery gap for product/design review.
9. Preserve all-label and selected-label routes, QR identity, host-change instruction, and printable output. Active-only default list and single archived label behavior should remain intentional and clear.
10. History is a filtered view of only the latest 20 jobs. “Show all” means all returned jobs, not unlimited archive. Snapshot labels preserve the historical spool identity.
11. Accessibility needs include keyboard operation, visible focus, skip link, field labels, status announcements, warning/error semantics, and reduced-motion support. Color swatches alone are insufficient identification.
12. Design is otherwise open: branding execution, color, typography, illustration, surface style, information grouping, hierarchy, and responsive composition may all vary. This inventory makes no placement or visual-system recommendation.

## 11. Source coverage and audit notes

Reviewed all of `web/index.html` (157 lines), `web/app.js` (633), `web/style.css` (24 dense CSS lines), `server.py` (508), `autofilament/catalog.py` (63), and `autofilament/spools.py` (77). Supporting evidence from tests is available in `tests/test_server.py`, `tests/test_spool_store.py`, and `tests/test_orca_adapter.py`; this document does not claim a fresh runtime test or live application observation. **Coverage count:** 11 major UI/state groups, 8 top-level application states, 4 primary workflow areas (project, spool, jobs, labels), 10 spool form controls/metadata fields, and 4 principal job statuses. Audit is as of 2026-10-31; earlier test evidence dated 2026-10-21 should be treated as prior evidence, not a new verification.
