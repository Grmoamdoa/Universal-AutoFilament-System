# Local prototype runbook

Updated October 21, 2026. This is a local-only prototype for one X2D and OrcaSlicer 2.4.2. It prepares unsliced project copies; it does not connect to, heat, move, or print on a machine. The Voxel PLA-CF record and Generic PLA-CF handoff are software-only; the record is not a confirmed physical spool and no calibration or physical print is evidenced.

## Start the service

From Terminal on the Mac:

```sh
cd "~/Downloads/Universal-AutoFilament-System"
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python server.py --lan --port 8766
```

The virtual environment and dependency install are needed once. On later runs, use the same project directory and start the last command. Port 8765 is occupied on the current Mac, so this prototype uses 8766. The service prints a Mac loopback URL, a phone URL, and a fresh 8-character pairing code at startup. Do not copy the pairing code into notes or documents. The code changes whenever the service restarts; keep the Terminal window running while using the prototype, and press Ctrl+C to stop it.

On the Mac, open `http://127.0.0.1:8766`. The phone link is also shown in the page and in the Terminal output; the Mac's current LAN address is `http://192.168.1.88:8766`, but LAN addresses can change. Use the address shown by the running service. Both devices must be on the same trusted local network.

If pairing or the service is unavailable, restart the process and use its newly printed code. Pairing sessions are held in memory and end when the service stops.

## Prepare a project copy

1. In OrcaSlicer 2.4.2, open or create an X2D 0.4 mm project with its two material entries, then save it as a native, unsliced `.3mf`. The reusable disposable baseline is `.local/slicer-spike/bbl-context/native-baseline.3mf`; it uses the Textured PEI plate and a 0.21 mm layer height.
2. In the web app on the Mac loopback page, register that saved project for **X2D · first pilot**. Project upload is intentionally available only from the Mac loopback page. The original remains where it was saved; the service stores its own copy under `.local/pilot/projects/`.
3. Use **Spools** to add or edit a record, then open its QR label or display/print labels from **Print labels** at `/labels`. Examples include orange PLA, blue PETG, online Siraya TPU Air, and the user's blue Voxel PLA-CF software-test record (`spool-5ec191a3db4944c680fc82997eb6745a`, now revision 2). It is mapped to Generic PLA-CF. Five choices are available; Generic PLA-CF @BBL X2D 0.4 nozzle is an installed factory profile and an uncalibrated generic starting point, not a Voxel-specific profile. See [the spool editor guide](SPOOL-EDITOR.md).
4. On the phone page, enter the current code from the Mac Terminal, choose the spool if needed, and prepare an updated copy. The local service changes material slot 1 only; the second material entry remains as supplied by the project.
5. From either paired phone or Mac page, choose **Open in Orca** for the prepared copy. This records an open request; it does not mean the GUI accepted the project. The pilot’s app-owned Orca profile uses **Load All**, so forwarded files open as complete projects instead of offering geometry-only import. Acknowledge a custom-preset warning if one appears. Orca may also ask about existing unsaved work; save anything you need or cancel. Inspect the result, then use **I opened it** in the app to record your confirmation.

The established PETG output is `.local/pilot/outputs/native-baseline-PETG-af7755.3mf`. The software-only Siraya test output is `.local/pilot/outputs/native-baseline-TPU-26ca45.3mf`; its GUI showed one black cube, second PLA-orange material, and 0.21 mm layer height. The selected custom profile showed TPU, SirayaTech, 260 °C initial and normal nozzle values, 0.57 flow, 9 mm³/s maximum flow, 1.15 density, and Textured PEI at 35 °C. The test profile is derived from Orca Generic TPU with selected manufacturer values, not a full profile import or calibration. See [the test record](ONLINE-MATERIAL-TEST.md).

The adapter only supports native Orca 2.4.2 X2D 0.4 mm projects with two filament entries and no G-code. It changes `Metadata/project_settings.config`; it does not use the separate CLI export path. The CLI-generated one-material fixture expanded to two GUI entries, and its nondefault process sentinels reset when opened in the GUI, so it is not the input to this adapter. The GUI project saved with Bambu vendor context avoids the relative-extrusion warning and retains the plate.

## Test and syntax-check commands

From the project directory:

```sh
.venv/bin/python -m unittest discover -s tests -v
```

Local-network pairing and the label page were exercised in Chrome, and a 390 × 844 CSS-pixel responsive preview was checked. Current suite: 31 passing tests (9 adapter, 14 service, 8 spool store); the JavaScript syntax check passes using the bundled Node runtime:

```sh
~/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node --check web/app.js
```

## Data and security

All application data is under `.local/pilot/`: the SQLite database, uploaded project copies, generated output copies, isolated Orca configuration, and logs. A pre-migration SQLite backup is at `.local/pilot/backups/pre-spool-editor-1792537769.sqlite3`; back up the entire `.local/pilot/` directory for a complete recovery set. Spool inventory export/import is not implemented.

Remote phones must pair. The prototype uses an 8-character startup code, a session cookie marked HttpOnly and SameSite=Strict, and Host/Origin checks. It uses plain HTTP and is intended only for the trusted home LAN; it is not deployed to the internet. Project upload is restricted to loopback on the Mac. The service does not expose a file picker on a phone.

The app has one configured X2D target and an editable persistent SQLite catalog. The schema stores name, brand, material, color and color name, 1.75/2.85 mm diameter, nominal weight, product link, test-record flag, and explicit preset choice. Five choices exist: factory PLA Basic, factory PETG HF, factory Generic TPU, Siraya TEST, and installed Generic PLA-CF @BBL X2D 0.4 nozzle. Generic PLA-CF is not calibrated or Voxel-specific. The record is mapped to this generic starting preset. Product URLs are references only and are neither fetched nor converted into presets. Spools can be archived and restored; hard delete is absent. Spoolman is not installed and inventory-provider ownership remains open. Phone-side editing is verified for the existing CF record; phone-side creation, archive/restore, multi-printer routing, NFC support, and printer telemetry remain unverified or future work.

## Next hands-on check

The earlier iPhone PETG scan, pairing, preparation, and open request reached the service. The initial GUI imported geometry into the previous project; the pilot now uses Load All and the same phone-created job opens correctly, including on repeat handoff. A recovery of the initial duplicated-model state is saved at `.local/pilot/outputs/phone-test-before-handoff-fix-20261020.3mf`.

On October 21, the actual iPhone at `192.168.1.82` fetched the CF label, paired, edited spool `spool-5ec191a3db4944c680fc82997eb6745a`, prepared a job, and requested opening it; all five requests returned HTTP 200. The spool is now revision 2 and mapped to `Generic PLA-CF @BBL X2D 0.4 nozzle`. The new job is `10d45b64319441d6ba3a39b921550ad7`, titled `native-baseline-PLA-CF-10d45b.3mf`. Manual Orca inspection showed blue material 1 with Generic vendor, PLA-CF type, 1.75 mm, 0.95 flow, 220 °C initial/normal temperatures, 12 mm³/s maximum flow, and Textured PEI at 55 °C; material 2 stayed PLA Basic/orange, with X2D 0.4 mm, no AMS, and 0.21 mm layer height. A sliced preview was already visible when inspected; the agent did not slice, save, export, or print. No recovery prompt or older project appeared during this CF check. The separate October 20 TPU recovery caveat remains documented in [the GUI proof](SLICER-GUI-PROOF.md) and is not established as globally resolved.

The adapter audit found source SHA-256 `369e309e29dd275a849c2ec7b86454c05bfccede1a66d7ab1ed3aa86538d5bfb` and output SHA-256 `f71e312f6f1ac10acbef7d1acf3b9561bf699454bee990adf3dfe460ab66941a`. Of 14 ZIP members, only `Metadata/project_settings.config` changed; the other 13 matched byte-for-byte, and nonmaterial settings plus the second material were preserved. The profile is an uncalibrated generic starting point, not Voxel-specific. The user subsequently recorded confirmation in the app; its saved status is **User confirmed**. The agent did not click confirmation. The earlier discarded dry-prepare is separate evidence and is not the GUI-verified phone job.

The inspected CF job is confirmed in the app. Phone-side creation and archive/restore, fresh PLA/PETG handoffs, and cold-start recovery remain pending. No physical print or calibration evidence exists.
