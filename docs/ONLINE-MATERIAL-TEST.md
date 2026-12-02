# Online material record: Siraya TPU Air

Updated October 20, 2026. This is a software-only profile exercise using an online product listing; no spool or printer is currently available. It does not claim a calibrated, print-ready, or complete manufacturer profile.

## Product and source evidence

The catalog is seeded with test record `test-siraya-air-black-001`: SirayaTech Flex TPU Air Black, 1 kg, 1.75 mm, with the [Amazon.ca listing](https://www.amazon.ca/dp/B0DZCD4Z9M) as its product source. This record is for exercising the app and is not an owned spool.

Siraya's [print-settings download page](https://siraya.tech/pages/print-settings-download) links the [X2D.4 TPU Air85A download](https://drive.google.com/uc?export=download&id=18Ovw7r6OaqzIH6uS67U9gK5htwjwNeea). The downloaded ZIP SHA-256 is `166a4658da4f89d31779e95f512544e93440b78d3208d5ed2d0446f909a8bc5e`; it contains Bambu Studio 3MF examples at 250, 260, and 270 °C. The [TPU Air user manual](https://siraya.tech/pages/siraya-tech-tpu-air-user-manual) is also recorded as a source.

## Deliberately limited profile mapping

`TEST Siraya TPU Air 260C (uncalibrated) @BBL X2D 0.4 nozzle` is a derived test preset, not a full manufacturer import. It starts from installed OrcaSlicer 2.4.2 `Generic TPU @BBL X2D 0.4 nozzle`. Only the Direct Drive Standard variant ports the 260 °C example and its 0.57 flow ratio, 9 mm³/s maximum volumetric speed, and 0 retraction. Other extruder variants retain the Generic TPU defaults. Fan 60% and Textured PEI 35 °C come from Siraya's source material; density 1.15 comes from the guide. A source example reports density 1.24, so values have not been harmonized and no calibration is claimed.

The preset is labeled `TEST` and `uncalibrated`, with vendor SirayaTech and filament type TPU (not TPU-AMS). This is only a candidate software mapping for the record. It makes no AMS compatibility claim.

## Software-only evidence and limits

The catalog and adapter expose this as a test record that can now be edited or archived. The current suite reports 29 passing checks (8 adapter, 14 service, 7 spool store); the JavaScript syntax check passes. A generated project copy at `.local/pilot/outputs/native-baseline-TPU-26ca45.3mf` was opened in the isolated Orca GUI. The visible project retained one black cube, a second PLA orange material, and 0.21 mm layer height. The selected custom preset showed TPU, SirayaTech, 260 °C initial and normal nozzle values, 0.57 flow ratio, 9 mm³/s maximum flow, 1.15 density, and Textured PEI at 35 °C.

The notice that a custom preset was selected was acknowledged for this project only; Orca's notice was not disabled. The prototype accepted a factory X2D two-entry native GUI baseline as input. Re-registering this custom-output project is currently unsupported. A GUI opening and visible preset values do not establish printer acceptance, reliable slicing, filament calibration, successful extrusion, or a print. Nothing was connected, heated, moved, or printed.

The web flow now shows the record's QR and product details, disclaimer, product source, and a distinct **Manufacturer settings source** link to Siraya's official settings index. The label image is [`test-siraya-air-black-001.png`](../.local/pilot/labels/test-siraya-air-black-001.png) when generated locally. The current Mac service uses port 8766 and was reachable at `http://192.168.1.88:8766` during this check; use the address printed by the running service because LAN addresses may change. Do not save or document the pairing code.

## Actual iPhone handoff

On October 20, 2026, the actual iPhone at `192.168.1.82` fetched the spool page, paired, prepared the job, and requested opening it; all four requests returned HTTP 200. The resulting job was `f5dea155af3f4c58bfa80f416f3f370f`, producing `native-baseline-TPU-f5dea1.3mf`. Orca’s isolated log records that this job loaded twice, followed by a temporary recovery artifact with origin `native-baseline-TPU-26ca45.3mf`. This establishes the load sequence and older-project origin, but not the recovery dialog’s wording or which option was selected.

During Mac verification, the current Orca state was saved as `.local/pilot/outputs/phone-startup-recovery-20261020.3mf`, then the exact phone-created job was explicitly reopened. The GUI showed title `native-baseline-TPU-f5dea1`, one black cube, second PLA-orange material, Textured PEI, 0.21 mm layer height, and TPU/SirayaTech values of 260 °C initial and normal nozzle temperature and 0.57 flow. The manual GUI readback did not alter user confirmation; the job was subsequently marked **User confirmed** through the app. No slicing, heating, or printing occurred.

## Next checks

Perform fresh iPhone PLA and PETG handoffs, then repeat TPU after improving the cold-start recovery and confirmation experience. The user has no physical spool or printer, so these are software handoff checks only. Later work includes fresh phone-based catalog add/edit/label checks, an inventory-provider decision, and simulated multi-printer routing. Hardware calibration and physical validation wait until equipment is available. The TPU profile remains uncalibrated and is not a print-ready recommendation.

See [the prototype runbook](PROTOTYPE.md), [the project plan](../PLAN.md), and [the slicer GUI proof](SLICER-GUI-PROOF.md).
