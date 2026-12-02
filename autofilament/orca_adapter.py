"""Fail-closed material-only adapter for native OrcaSlicer 2.4.2 X2D projects.

The adapter edits only ``Metadata/project_settings.config`` in an unsliced 3MF.
It uses bundled factory profiles and one audited manufacturer-derived test
mapping. It does not modify machine settings or any user profile.
"""

from __future__ import annotations

import hashlib
import json
import os
import plistlib
import re
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from copy import copy, deepcopy
from pathlib import Path, PurePosixPath
from typing import Any

from .catalog import TEST_PROFILES


ORCA_VERSION = "2.4.2"
PRINTER_MODEL = "Bambu Lab X2D"
PRINTER_NAME = "Bambu Lab X2D 0.4 nozzle"
ORCA_PROFILES_DIR = Path("/Applications/OrcaSlicer.app/Contents/Resources/profiles")
ORCA_INFO_PLIST = Path("/Applications/OrcaSlicer.app/Contents/Info.plist")
PROJECT_SETTINGS = "Metadata/project_settings.config"
SLICE_INFO = "Metadata/slice_info.config"
MAX_ARCHIVE_UNCOMPRESSED = 256 * 1024 * 1024
MAX_SETTINGS_BYTES = 5 * 1024 * 1024
ALLOWED_FILAMENTS = {
    "Bambu PLA Basic @BBL X2D 0.4 nozzle",
    "Generic PLA-CF @BBL X2D 0.4 nozzle",
    "Bambu PETG HF @BBL X2D 0.4 nozzle",
    "Generic TPU @BBL X2D 0.4 nozzle",
}
_COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
_PRESET_BOOKKEEPING_KEYS = {
    "type", "name", "inherits", "from", "version", "setting_id",
    "instantiation", "filament_id", "filament_settings_id",
    "compatible_printers", "compatible_printers_condition",
    "compatible_prints", "compatible_prints_condition",
    "compatible_machine_expression_group", "compatible_process_expression_group",
}


class AdapterError(ValueError):
    """Input, profile, or output failed an adapter safety check."""


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _read_archive(path: Path) -> tuple[zipfile.ZipFile, dict[str, zipfile.ZipInfo]]:
    try:
        archive = zipfile.ZipFile(path, "r")
    except (OSError, zipfile.BadZipFile) as exc:
        raise AdapterError(f"Not a readable 3MF/ZIP archive: {path}") from exc
    infos = archive.infolist()
    names = [item.filename for item in infos]
    if len(names) != len(set(names)):
        archive.close()
        raise AdapterError("Archive contains duplicate member names")
    total_size = 0
    by_name: dict[str, zipfile.ZipInfo] = {}
    for info in infos:
        name = info.filename
        member_path = PurePosixPath(name)
        if "\x00" in name or member_path.is_absolute() or ".." in member_path.parts or "\\" in name:
            archive.close()
            raise AdapterError(f"Unsafe archive member path: {name!r}")
        total_size += info.file_size
        if total_size > MAX_ARCHIVE_UNCOMPRESSED:
            archive.close()
            raise AdapterError("Archive exceeds the 256 MiB uncompressed size limit")
        if name.lower().endswith(".gcode") or ".gcode." in name.lower():
            archive.close()
            raise AdapterError("Sliced/G-code 3MFs are unsupported; use a native unsliced project")
        by_name[name] = info
    required = {PROJECT_SETTINGS, SLICE_INFO}
    if not required.issubset(by_name):
        archive.close()
        raise AdapterError("3MF is missing Orca project settings or slice metadata")
    if by_name[PROJECT_SETTINGS].file_size > MAX_SETTINGS_BYTES:
        archive.close()
        raise AdapterError("Project settings exceed the 5 MiB size limit")
    return archive, by_name


def _read_settings(archive: zipfile.ZipFile, by_name: dict[str, zipfile.ZipInfo]) -> dict[str, Any]:
    try:
        payload = archive.read(PROJECT_SETTINGS)
        data = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, KeyError, OSError) as exc:
        raise AdapterError("Project settings are not valid UTF-8 JSON") from exc
    if not isinstance(data, dict):
        raise AdapterError("Project settings root must be a JSON object")
    return data


def _headers(archive: zipfile.ZipFile) -> dict[str, str]:
    try:
        root = ET.fromstring(archive.read(SLICE_INFO))
    except (ET.ParseError, KeyError) as exc:
        raise AdapterError("Slice metadata is not valid XML") from exc
    result: dict[str, str] = {}
    for item in root.findall(".//header_item"):
        key, value = item.get("key"), item.get("value")
        if key and value is not None:
            result[key] = value
    return result


def _slot_values(data: dict[str, Any], key: str, count: int) -> list[Any]:
    value = data.get(key)
    if isinstance(value, list) and len(value) == count:
        return value
    return [None] * count


def _metadata(path: Path) -> dict[str, Any]:
    archive, by_name = _read_archive(path)
    try:
        data = _read_settings(archive, by_name)
        headers = _headers(archive)
        names = data.get("filament_settings_id")
        if not isinstance(names, list) or not all(isinstance(item, str) for item in names):
            names = []
        count = len(names)
        ids = _slot_values(data, "filament_ids", count)
        types = _slot_values(data, "filament_type", count)
        vendors = _slot_values(data, "filament_vendor", count)
        colors = _slot_values(data, "filament_colour", count)
        nozzles = data.get("nozzle_diameter")
        return {
            "filename": path.name,
            "sha256": _sha256_file(path),
            "orca_version": headers.get("OrcaSlicer-Version"),
            "client_type": headers.get("X-BBL-Client-Type"),
            "printer_model": data.get("printer_model"),
            "printer_settings_id": data.get("printer_settings_id"),
            "nozzle_diameter": nozzles if isinstance(nozzles, list) else [],
            "filament_slots": [
                {
                    "slot": i,
                    "preset_name": names[i],
                    "filament_id": ids[i],
                    "filament_type": types[i],
                    "filament_vendor": vendors[i],
                    "color": colors[i],
                }
                for i in range(count)
            ],
            "sliced": False,
            "supported_native_project": _is_supported_native(data, headers, by_name),
        }
    finally:
        archive.close()


def _is_supported_native(data: dict[str, Any], headers: dict[str, str], by_name: dict[str, zipfile.ZipInfo]) -> bool:
    slots = data.get("filament_settings_id")
    nozzles = data.get("nozzle_diameter")
    return (
        headers.get("OrcaSlicer-Version") == ORCA_VERSION
        and headers.get("X-BBL-Client-Type") == "slicer"
        and data.get("from") == "project"
        and data.get("printer_model") == PRINTER_MODEL
        and isinstance(nozzles, list)
        and bool(nozzles)
        and all(str(value) == "0.4" for value in nozzles)
        and isinstance(slots, list)
        and len(slots) == 2
        and all(isinstance(value, str) and value.startswith("Bambu ") and "@BBL X2D 0.4 nozzle" in value for value in slots)
        and not any(info.filename.lower().endswith(".gcode") for info in by_name.values())
    )


def inspect_project(path: str | Path) -> dict[str, Any]:
    """Return public project metadata and support status without changing files."""
    return _metadata(Path(path))


def _resolve_factory_profile(preset_name: str) -> tuple[dict[str, Any], str]:
    if preset_name not in ALLOWED_FILAMENTS:
        raise AdapterError(f"Filament preset is not whitelisted: {preset_name!r}")
    roots = [
        ORCA_PROFILES_DIR / "BBL" / "filament",
        ORCA_PROFILES_DIR / "OrcaFilamentLibrary" / "filament" / "base",
    ]
    files: dict[str, Path] = {}
    for root in roots:
        if root.is_dir():
            for candidate in root.rglob("*.json"):
                files.setdefault(candidate.stem, candidate)

    def load(name: str, visiting: set[str]) -> dict[str, Any]:
        if name in visiting:
            raise AdapterError(f"Factory preset inheritance cycle at {name!r}")
        source = files.get(name)
        if source is None:
            raise AdapterError(f"Factory preset parent is missing: {name!r}")
        try:
            current = json.loads(source.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise AdapterError(f"Factory preset cannot be read: {source}") from exc
        if not isinstance(current, dict) or current.get("type") != "filament":
            raise AdapterError(f"Factory preset has invalid shape: {source}")
        parent = current.get("inherits")
        inherited = load(parent, visiting | {name}) if isinstance(parent, str) and parent else {}
        inherited.update(current)
        return inherited

    resolved = load(preset_name, set())
    compatible = resolved.get("compatible_printers")
    if not isinstance(compatible, list) or PRINTER_NAME not in compatible:
        raise AdapterError(f"Factory preset is not compatible with {PRINTER_NAME}")
    if not all(key in resolved for key in ("filament_type", "filament_vendor", "nozzle_temperature", "filament_flow_ratio")):
        raise AdapterError(f"Factory preset is missing required material settings: {preset_name}")
    return resolved, str(resolved.get("filament_id", ""))


def _require_app_version() -> None:
    try:
        with ORCA_INFO_PLIST.open("rb") as stream:
            info = plistlib.load(stream)
    except (OSError, plistlib.InvalidFileException, ValueError) as exc:
        raise AdapterError(f"Cannot verify OrcaSlicer app version from {ORCA_INFO_PLIST}") from exc
    if info.get("CFBundleShortVersionString") != ORCA_VERSION:
        raise AdapterError(f"OrcaSlicer app bundle must be version {ORCA_VERSION}")


def _resolve_material_profile(preset_name: str) -> tuple[dict[str, Any], str]:
    test = TEST_PROFILES.get(preset_name)
    if test is None:
        return _resolve_factory_profile(preset_name)
    # Only this reviewed mapping can extend factory material values. The HTTP
    # API accepts a spool ID, never uploaded settings or arbitrary override keys.
    allowed = {
        'filament_vendor', 'filament_density', 'filament_notes',
        'nozzle_temperature', 'nozzle_temperature_initial_layer',
        'nozzle_temperature_range_low', 'nozzle_temperature_range_high',
        'filament_flow_ratio', 'filament_max_volumetric_speed',
        'filament_retraction_length', 'fan_min_speed', 'fan_max_speed',
        'overhang_fan_threshold', 'slow_down_layer_time',
        'textured_plate_temp', 'textured_plate_temp_initial_layer',
    }
    overrides = test['overrides']
    if set(overrides) - allowed or any(not isinstance(v, list) or not v or
                                        not all(isinstance(x, str) for x in v)
                                        for v in overrides.values()):
        raise AdapterError('Test profile contains unsupported material overrides')
    profile, _ = _resolve_factory_profile(test['base_name'])
    profile.update(deepcopy(overrides))
    profile['name'] = preset_name
    profile['inherits'] = test['base_name']
    return profile, test['filament_id']


def _block_for_slot(leaf: list[Any], width: int, key: str) -> list[Any]:
    if len(leaf) == width:
        return list(leaf)
    if len(leaf) == 1:
        return leaf * width
    if leaf and all(item == leaf[0] for item in leaf):
        return [leaf[0]] * width
    raise AdapterError(f"Factory setting {key!r} has {len(leaf)} values; expected 1 or {width}")


def _apply_profile(data: dict[str, Any], profile: dict[str, Any], slot: int, slot_count: int) -> tuple[dict[str, Any], set[str]]:
    # Nested arrays must be independent: color updates below modify one in place.
    updated = deepcopy(data)
    touched: set[str] = set()
    for key, leaf_value in profile.items():
        if key in _PRESET_BOOKKEEPING_KEYS or key in {"filament_colour", "filament_multi_colour"}:
            continue
        if key not in data:
            continue
        if not isinstance(leaf_value, list):
            # Some Orca settings are scalar; they are global and cannot be safely
            # assigned to one filament slot. Reject instead of silently widening.
            raise AdapterError(f"Factory setting {key!r} is scalar and cannot be mapped to a filament slot")
        existing = data[key]
        if not isinstance(existing, list) or not existing or len(existing) % slot_count:
            raise AdapterError(f"Project setting {key!r} is not an array evenly partitioned by filament slots")
        width = len(existing) // slot_count
        block = _block_for_slot(leaf_value, width, key)
        start = slot * width
        current = list(existing)
        current[start:start + width] = block
        if current != existing:
            updated[key] = current
            touched.add(key)
    return updated, touched


def _set_slot_color(data: dict[str, Any], slot: int, slot_count: int, color: str) -> None:
    value = data.get("filament_colour")
    if not isinstance(value, list) or not value:
        raise AdapterError("Project has no filament_colour array to update")
    if len(value) == slot_count:
        value[slot] = color
    elif len(value) == 1 and slot_count > 1:
        names = data["filament_settings_id"]
        if len(set(names)) != 1:
            raise AdapterError("Cannot map a shared single color entry onto distinct filament slots")
        expanded = value * slot_count
        expanded[slot] = color
        data["filament_colour"] = expanded
        return
    elif len(value) % slot_count == 0:
        width = len(value) // slot_count
        for index in range(slot * width, (slot + 1) * width):
            value[index] = color
    else:
        raise AdapterError("Project filament_colour array is not evenly partitioned by filament slots")
    data["filament_colour"] = value


def _validate_input(path: Path, data: dict[str, Any], headers: dict[str, str], by_name: dict[str, zipfile.ZipInfo], slot: int) -> int:
    if not _is_supported_native(data, headers, by_name):
        raise AdapterError("Input must be an unsliced native OrcaSlicer 2.4.2 Bambu Lab X2D 0.4 mm two-filament project")
    names = data["filament_settings_id"]
    for key in ("filament_type", "filament_vendor", "filament_flow_ratio", "nozzle_temperature"):
        value = data.get(key)
        if not isinstance(value, list) or not value:
            raise AdapterError(f"Project is missing required material setting array: {key}")
    if not isinstance(slot, int) or isinstance(slot, bool) or slot < 0 or slot >= len(names):
        raise AdapterError(f"Filament slot must be 0 or 1, got {slot!r}")
    if data.get("printer_settings_id") not in (PRINTER_NAME, f"{PRINTER_NAME}(native-baseline.3mf)"):
        # Accept a project-suffixed preset label only for its ordinary project filename.
        if not isinstance(data.get("printer_settings_id"), str) or not data["printer_settings_id"].startswith(PRINTER_NAME + "("):
            raise AdapterError("Project printer preset is not the X2D 0.4 mm factory preset")
    return len(names)


def prepare_project(
    source: str | Path,
    destination: str | Path,
    preset_name: str,
    color: str,
    slot: int = 0,
    expected_sha256: str | None = None,
) -> dict[str, Any]:
    """Create an adapted unsliced 3MF, changing only one material slot.

    Existing destinations are never overwritten. ``expected_sha256`` can bind
    preparation to the exact inspected source file.
    """
    source_path = Path(source)
    destination_path = Path(destination)
    if not source_path.is_file():
        raise AdapterError(f"Source project does not exist: {source_path}")
    source_resolved = source_path.resolve()
    destination_resolved = destination_path.resolve(strict=False)
    if source_resolved == destination_resolved:
        raise AdapterError("Destination must not be the source project")
    if os.path.lexists(destination_path):
        raise AdapterError(f"Destination already exists: {destination_path}")
    if not destination_path.parent.is_dir():
        raise AdapterError(f"Destination directory does not exist: {destination_path.parent}")
    if not _COLOR_RE.fullmatch(color):
        raise AdapterError("Color must be a six-digit RGB value such as #22AA66")
    source_hash = _sha256_file(source_path)
    if expected_sha256 is not None and source_hash.lower() != expected_sha256.lower():
        raise AdapterError("Source SHA-256 changed since inspection")

    _require_app_version()

    archive, by_name = _read_archive(source_path)
    temporary_path: Path | None = None
    try:
        settings_bytes = archive.read(PROJECT_SETTINGS)
        data = _read_settings(archive, by_name)
        headers = _headers(archive)
        slot_count = _validate_input(source_path, data, headers, by_name, slot)
        profile, filament_id = _resolve_material_profile(preset_name)
        updated, material_keys_changed = _apply_profile(data, profile, slot, slot_count)
        _set_slot_color(updated, slot, slot_count, color.upper())
        updated["filament_settings_id"] = list(data["filament_settings_id"])
        updated["filament_settings_id"][slot] = preset_name
        ids = data.get("filament_ids")
        if not isinstance(ids, list) or len(ids) != slot_count:
            raise AdapterError("Project filament_ids array does not match the filament slots")
        updated["filament_ids"] = list(ids)
        updated["filament_ids"][slot] = filament_id

        changed_keys = {key for key in set(data) | set(updated) if data.get(key) != updated.get(key)}
        allowed_changes = material_keys_changed | {"filament_settings_id", "filament_ids", "filament_colour"}
        unexpected = changed_keys - allowed_changes
        if unexpected:
            raise AdapterError(f"Adapter attempted non-material changes: {sorted(unexpected)}")
        untouched_slot_checks: dict[str, bool] = {}
        for key in material_keys_changed:
            old, new = data[key], updated[key]
            width = len(old) // slot_count
            untouched_slot_checks[key] = (
                new[:slot * width] == old[:slot * width]
                and new[(slot + 1) * width:] == old[(slot + 1) * width:]
            )
        unchanged_settings = {key: data[key] == updated[key] for key in data if key not in allowed_changes and key not in material_keys_changed}
        if not all(untouched_slot_checks.values()) or not all(unchanged_settings.values()):
            raise AdapterError("Internal verification found an unintended settings change")

        serialized = (json.dumps(updated, ensure_ascii=False, indent="\t") + "\n").encode("utf-8")
        if len(serialized) > MAX_SETTINGS_BYTES:
            raise AdapterError("Adapted project settings exceed the 5 MiB size limit")
        fd, temp_name = tempfile.mkstemp(prefix=".orca-adapter-", suffix=".tmp", dir=destination_path.parent)
        temporary_path = Path(temp_name)
        os.close(fd)
        with zipfile.ZipFile(temporary_path, "w") as output_archive:
            output_archive.comment = archive.comment
            for info in archive.infolist():
                content = serialized if info.filename == PROJECT_SETTINGS else archive.read(info.filename)
                # ZipFile updates header_offset on ZipInfo instances while writing.
                # Keep the source archive's directory entries intact for verification.
                output_archive.writestr(copy(info), content)

        # Read the temporary result back and compare every unchanged member.
        with zipfile.ZipFile(temporary_path, "r") as verified:
            if verified.namelist() != archive.namelist():
                raise AdapterError("Output archive member order changed unexpectedly")
            for info in archive.infolist():
                if info.filename != PROJECT_SETTINGS and verified.read(info.filename) != archive.read(info.filename):
                    raise AdapterError(f"Archive member changed unexpectedly: {info.filename}")
            verified_settings = json.loads(verified.read(PROJECT_SETTINGS).decode("utf-8"))
            if verified_settings != updated:
                raise AdapterError("Serialized material settings did not round-trip")
        output_hash = _sha256_file(temporary_path)
        if _sha256_file(source_path) != source_hash:
            raise AdapterError("Source project changed while adaptation was in progress")
        try:
            os.link(temporary_path, destination_path)
        except FileExistsError as exc:
            raise AdapterError(f"Destination already exists: {destination_path}") from exc
        temporary_path.unlink()
        temporary_path = None
        return {
            "status": "prepared",
            "source": str(source_path),
            "source_sha256": source_hash,
            "destination": str(destination_path),
            "destination_sha256": output_hash,
            "orca_version": ORCA_VERSION,
            "printer_model": PRINTER_MODEL,
            "preset_name": preset_name,
            "filament_id": filament_id,
            "slot": slot,
            "color": color.upper(),
            "changed_material_keys": sorted(material_keys_changed),
            "unchanged_nonmaterial_settings": all(unchanged_settings.values()),
            "untouched_slots_preserved": all(untouched_slot_checks.values()),
            "other_archive_members_preserved": True,
            "requires_reslice": True,
        }
    finally:
        archive.close()
        if temporary_path is not None:
            try:
                temporary_path.unlink()
            except FileNotFoundError:
                pass
