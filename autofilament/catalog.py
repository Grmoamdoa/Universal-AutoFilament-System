"""Small, project-owned test catalog; not physical inventory or calibration."""
import json
from pathlib import Path

_AIR = json.loads((Path(__file__).resolve().parent.parent / 'catalog/siraya-tpu-air-test.json').read_text())
TEST_PROFILES = {_AIR['profile']['name']: _AIR['profile']}
SPOOLS = [
    _AIR['spool'],
    {'id': 'demo-pla-001', 'name': 'Sample orange PLA', 'material': 'PLA',
     'color': '#F2754E', 'preset_name': 'Bambu PLA Basic @BBL X2D 0.4 nozzle', 'demo': True},
    {'id': 'demo-petg-001', 'name': 'Sample blue PETG', 'material': 'PETG',
     'color': '#3788AE', 'preset_name': 'Bambu PETG HF @BBL X2D 0.4 nozzle', 'demo': True},
]

# Deliberate, version-specific mapping choices. These are starting presets,
# not evidence that a physical spool has been calibrated or loaded.
PROFILES = [
    {'name': 'Bambu PLA Basic @BBL X2D 0.4 nozzle', 'material': 'PLA',
     'diameter_mm': 1.75, 'target_id': 'x2d',
     'status': 'Factory starting preset · uncalibrated',
     'summary': 'Bambu PLA Basic · X2D 0.4 mm',
     'note': 'An explicit starting preset for this spool. Scanning does not calibrate filament.'},
    {'name': 'Generic PLA-CF @BBL X2D 0.4 nozzle', 'material': 'PLA-CF',
     'diameter_mm': 1.75, 'target_id': 'x2d',
     'status': 'Factory starting preset · uncalibrated',
     'summary': 'Generic PLA-CF · X2D 0.4 mm',
     'note': 'Orca factory generic starting preset, not a Voxel-specific profile. No physical spool, nozzle setup, or print has been validated.'},
    {'name': 'Bambu PETG HF @BBL X2D 0.4 nozzle', 'material': 'PETG',
     'diameter_mm': 1.75, 'target_id': 'x2d',
     'status': 'Factory starting preset · uncalibrated',
     'summary': 'Bambu PETG HF · X2D 0.4 mm',
     'note': 'An explicit starting preset for this spool. Scanning does not calibrate filament.'},
    {'name': 'Generic TPU @BBL X2D 0.4 nozzle', 'material': 'TPU',
     'diameter_mm': 1.75, 'target_id': 'x2d',
     'status': 'Factory starting preset · uncalibrated',
     'summary': 'Generic TPU · X2D 0.4 mm',
     'note': 'Generic TPU starting preset. It does not describe TPU Air foaming behavior.'},
    {'name': _AIR['profile']['name'], 'material': 'TPU',
     'diameter_mm': 1.75, 'target_id': 'x2d',
     'status': _AIR['spool']['profile_status'],
     'summary': _AIR['spool']['profile_summary'],
     'note': _AIR['spool']['profile_note'],
     'source_url': _AIR['profile']['source_index_url'],
     'guide_url': _AIR['spool']['guide_url']},
]


def with_profile_details(spool):
    """Derive mapping labels from trusted catalog entries, not HTTP input."""
    result = dict(spool)
    profile = next((p for p in PROFILES if p['name'] == result.get('preset_name')), None)
    result.update(profile_status=profile['status'] if profile else 'No preset mapped',
                  profile_summary=profile['summary'] if profile else '',
                  profile_note=profile['note'] if profile else '')
    # Product provenance remains on the record; mapping provenance follows the
    # chosen mapping, so editing it cannot retain another profile's source link.
    result.pop('profile_source_url', None)
    result.pop('guide_url', None)
    if profile and profile.get('source_url'):
        result['profile_source_url'] = profile['source_url']
    if profile and profile.get('guide_url'):
        result['guide_url'] = profile['guide_url']
    return result
