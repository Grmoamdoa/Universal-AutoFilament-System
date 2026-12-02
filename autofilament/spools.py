"""Validation for local spool records, separate from printer calibration."""
import math
import re
from urllib.parse import urlsplit

from .catalog import PROFILES

EDITABLE = {
    'name', 'brand', 'material', 'material_variant', 'color', 'color_name',
    'diameter_mm', 'nominal_weight_g', 'source_url', 'test_record', 'preset_name',
}


def validate_spool(payload):
    if not isinstance(payload, dict):
        raise ValueError('Expected a spool record.')
    if set(payload) - EDITABLE - {'request_id', 'revision'}:
        raise ValueError('Only spool details and a listed preset mapping can be changed.')

    def text(key, limit, default='', required=False):
        value = payload.get(key, default)
        if not isinstance(value, str) or len(value.strip()) > limit:
            raise ValueError(f'{key.replace("_", " ").capitalize()} must be text of at most {limit} characters.')
        value = value.strip()
        if required and not value:
            raise ValueError(f'{key.replace("_", " ").capitalize()} is required.')
        return value

    result = {key: text(key, limit, required=key in ('name', 'material'))
              for key, limit in [('name', 100), ('brand', 80), ('material', 32),
                                 ('material_variant', 80), ('color_name', 40), ('source_url', 2048)]}
    result['material'] = result['material'].upper()
    if not re.fullmatch(r'[A-Z0-9][A-Z0-9 +./_-]{0,31}', result['material']):
        raise ValueError('Use a material name such as PLA, PETG, TPU, ABS, or ASA.')
    color = payload.get('color')
    if not isinstance(color, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', color):
        raise ValueError('Color must be a six-digit RGB value such as #22AA66.')
    result['color'] = color.upper()
    diameter = payload.get('diameter_mm', 1.75)
    if type(diameter) not in (int, float) or diameter not in (1.75, 2.85):
        raise ValueError('Choose a filament diameter of 1.75 or 2.85 mm.')
    result['diameter_mm'] = float(diameter)
    weight = payload.get('nominal_weight_g', 1000)
    if type(weight) not in (int, float) or not math.isfinite(weight) or not 0 < weight <= 100000:
        raise ValueError('Nominal weight must be a positive number up to 100000 grams.')
    result['nominal_weight_g'] = weight
    test_record = payload.get('test_record', True)
    if type(test_record) is not bool:
        raise ValueError('Test record must be true or false.')
    result['test_record'] = test_record
    result['physical_spool_registered'] = not test_record
    url = result['source_url']
    if url:
        try:
            parsed = urlsplit(url)
            valid = (parsed.scheme in ('http', 'https') and parsed.hostname and
                     not parsed.username and not parsed.password and
                     not any(c.isspace() or ord(c) < 32 for c in url))
            # Trigger validation of malformed numeric ports as well.
            parsed.port
        except ValueError:
            valid = False
        if not valid:
            raise ValueError('Product link must be an HTTP or HTTPS URL with a host and no login information.')
    preset = payload.get('preset_name')
    if preset == '':
        preset = None
    if preset is not None and not isinstance(preset, str):
        raise ValueError('Choose a listed preset or leave the spool unmapped.')
    if preset:
        profile = next((p for p in PROFILES if p['name'] == preset), None)
        if not profile:
            raise ValueError('Unknown preset mapping. Choose a listed preset.')
        if profile['material'] != result['material'] or profile['diameter_mm'] != result['diameter_mm']:
            raise ValueError('Preset mapping must match the spool material and diameter for this X2D target.')
    result['preset_name'] = preset
    return result
