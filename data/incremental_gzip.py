"""Reuse generated gzip files when their source content has not changed."""

import gzip
import hashlib
import io
import json
import os
import re
import subprocess
from pathlib import Path


def _load_set_names(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _load_hotfix_names(path):
    try:
        records = json.loads(path.read_text(encoding="utf-8"))["replacements"]
        if not isinstance(records, list):
            return {}
        by_key = {}
        for record in records:
            if (not isinstance(record, dict) or not isinstance(record.get("key"), str)
                    or not isinstance(record.get("namespace"), str)
                    or not isinstance(record.get("category"), str)
                    or not isinstance(record.get("localizedStrings"), dict)):
                return {}
            by_key.setdefault(record["key"], []).append(record)
        return by_key
    except (OSError, ValueError, TypeError, KeyError):
        return {}


def _hotfixed_name(field, hotfixes):
    key = field.get("Key")
    if not key:
        return None
    matches = [record for record in hotfixes.get(key, [])
               if ("Namespace" not in field or record["namespace"] == field["Namespace"])
               and ("Category" not in field or record["category"] == field["Category"])]
    signatures = {(record["namespace"], record["category"],
                   json.dumps(record["localizedStrings"], sort_keys=True)) for record in matches}
    if len(signatures) != 1:
        return None
    name = matches[0]["localizedStrings"].get("en")
    return name if isinstance(name, str) and name.strip() else None


def _report_label(path):
    parts = path.split(" > ")
    if parts[-1] in ("LocalizedString", "SourceString"):
        parent = next((part for part in reversed(parts[:-1])
                       if part != "Properties" and not part.startswith("item ")), "Text")
        return f"{parent} {parts[-1]}"
    return path


TEXT_FIELDS = {"LocalizedString", "SourceString", "CultureInvariantString"}
BLANK_BYTES = re.compile(rb'"blank"', re.IGNORECASE)


def _is_blank(value):
    return isinstance(value, str) and value.strip().casefold() == "blank"


def _has_blank_text(data):
    if isinstance(data, dict):
        return any((_is_blank(value) if key in TEXT_FIELDS else _has_blank_text(value))
                   for key, value in data.items())
    if isinstance(data, list):
        return any(_has_blank_text(value) for value in data)
    return False


def _preserve_text(data, previous):
    changed = 0
    if isinstance(data, dict) and isinstance(previous, dict):
        for key, value in data.items():
            old = previous.get(key)
            if key in TEXT_FIELDS and _is_blank(value) and isinstance(old, str) and old and not _is_blank(old):
                data[key] = old
                changed += 1
            else:
                changed += _preserve_text(value, old)
    elif isinstance(data, list) and isinstance(previous, list):
        named = {(item.get("Type"), item.get("Name")): item for item in previous
                 if isinstance(item, dict) and item.get("Name")}
        for index, item in enumerate(data):
            old = None
            if isinstance(item, dict) and item.get("Name"):
                old = named.get((item.get("Type"), item.get("Name")))
            if old is None and index < len(previous):
                old = previous[index]
            changed += _preserve_text(item, old)
    return changed


RARITY_SERIES_FIELDS = {"Rarity", "Series"}


def _json_key(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _without_rarity_series(value):
    """Build a stable identity for DataList entries, ignoring fields being reported."""
    if isinstance(value, dict):
        return {key: _without_rarity_series(child)
                for key, child in value.items() if key not in RARITY_SERIES_FIELDS}
    if isinstance(value, list):
        return [_without_rarity_series(child) for child in value]
    return value


def _report_special_field(report, path, before, after):
    """Report rarity and series values, including object-valued Series fields."""
    field = path.rsplit(" > ", 1)[-1]
    if field not in RARITY_SERIES_FIELDS or before == after:
        return False
    action = "Added" if before is None else "Removed" if after is None else "Changed"
    report.write(f"  {action} {field}:\n")
    report.write(f"    Before: {json.dumps(before, ensure_ascii=False, sort_keys=True)}\n")
    report.write(f"    After:  {json.dumps(after, ensure_ascii=False, sort_keys=True)}\n")
    return True


def _write_json_changes(report, before, after, path="", set_names=None, skip_blank=False):
    if isinstance(before, dict) and isinstance(after, dict):
        for key in sorted(before.keys() | after.keys()):
            if key == "GeneratedTagsIndexes":
                continue
            child = f"{path} > {key}" if path else str(key)
            old_exists, new_exists = key in before, key in after
            old_value = before.get(key)
            new_value = after.get(key)
            if key in RARITY_SERIES_FIELDS:
                _report_special_field(report, child, old_value if old_exists else None,
                                      new_value if new_exists else None)
                continue
            if old_exists and new_exists:
                if old_value != new_value:
                    _write_json_changes(report, old_value, new_value, child, set_names, skip_blank)
            else:
                value = old_value if old_exists else new_value
                empty = {} if isinstance(value, dict) else [] if isinstance(value, list) else None
                if old_exists:
                    _write_json_changes(report, value, empty, child, set_names, skip_blank)
                else:
                    _write_json_changes(report, empty, value, child, set_names, skip_blank)
    elif isinstance(before, list) and isinstance(after, list):
        if path.endswith(" > Tags") or path == "Tags":
            old_sets = {value for value in before if isinstance(value, str) and value.startswith("Cosmetics.Set.")}
            new_sets = {value for value in after if isinstance(value, str) and value.startswith("Cosmetics.Set.")}
            for set_id in sorted(old_sets - new_sets):
                name = set_names[0].get(set_id, set_id) if set_names else set_id
                report.write(f"  Removed set: {json.dumps(name, ensure_ascii=False)}\n")
            for set_id in sorted(new_sets - old_sets):
                name = set_names[1].get(set_id, set_id) if set_names else set_id
                report.write(f"  Added set: {json.dumps(name, ensure_ascii=False)}\n")
        elif path.endswith(" > DataList"):
            # DataList order can change between exports. Match entries by their
            # non-rarity/non-series content before comparing the fields of interest.
            old_groups = {}
            new_groups = {}
            for item in before:
                old_groups.setdefault(_json_key(_without_rarity_series(item)), []).append(item)
            for item in after:
                new_groups.setdefault(_json_key(_without_rarity_series(item)), []).append(item)
            for identity in sorted(old_groups.keys() | new_groups.keys()):
                old_items = old_groups.get(identity, [])
                new_items = new_groups.get(identity, [])
                # Stable ordering makes duplicate identities deterministic.
                old_items.sort(key=lambda item: _json_key({k: v for k, v in item.items()
                                                           if k in RARITY_SERIES_FIELDS}) if isinstance(item, dict) else _json_key(item))
                new_items.sort(key=lambda item: _json_key({k: v for k, v in item.items()
                                                           if k in RARITY_SERIES_FIELDS}) if isinstance(item, dict) else _json_key(item))
                for index in range(max(len(old_items), len(new_items))):
                    child = f"{path} > entry {index + 1}"
                    old_item = old_items[index] if index < len(old_items) else {}
                    new_item = new_items[index] if index < len(new_items) else {}
                    _write_json_changes(report, old_item, new_item, child, set_names, skip_blank)
        else:
            for index in range(max(len(before), len(after))):
                child = f"{path} > item {index + 1}" if path else f"item {index + 1}"
                if index >= len(before):
                    value = after[index]
                    _write_json_changes(report, {} if isinstance(value, dict) else [] if isinstance(value, list) else None,
                                        value, child, set_names, skip_blank)
                elif index >= len(after):
                    value = before[index]
                    _write_json_changes(report, value,
                                        {} if isinstance(value, dict) else [] if isinstance(value, list) else None,
                                        child, set_names, skip_blank)
                elif before[index] != after[index]:
                    _write_json_changes(report, before[index], after[index], child, set_names, skip_blank)
    else:
        field = path.rsplit(" > ", 1)[-1]
        if field in RARITY_SERIES_FIELDS:
            _report_special_field(report, path, before, after)
            return
        if (field not in TEXT_FIELDS or "UnlockRequirements" in path
                or (skip_blank and (_is_blank(before) or _is_blank(after)))):
            return
        if not any(isinstance(value, str) and value for value in (before, after)):
            return
        if before is None or after is None:
            action = "Added" if before is None else "Removed"
            report.write(f"  {action} {_report_label(path)}: {json.dumps(after if before is None else before, ensure_ascii=False)}\n")
            return
        report.write(f"  Changed {_report_label(path)}:\n")
        report.write(f"    Before: {json.dumps(before, ensure_ascii=False)}\n")
        report.write(f"    After:  {json.dumps(after, ensure_ascii=False)}\n")


def _changed_heading(key, data, hotfixes=None):
    item_id = Path(key).name.removesuffix(".json.gz")
    if key.startswith("cosmetics/") and isinstance(data, list):
        # Racing exports place property/colour variants before the cosmetic
        # itself. Use the entry that actually owns ItemName, rather than the
        # first internal variant object.
        item = next((entry for entry in data if isinstance(entry, dict)
                     and isinstance((entry.get("Properties") or {}).get("ItemName"), dict)), None)
        if item is None:
            return item_id
        item_id = item.get("Name") or item_id
        properties = item.get("Properties") or {}
        name_field = properties.get("ItemName") or {}
        name = _hotfixed_name(name_field, hotfixes or {}) or name_field.get("LocalizedString") or name_field.get("SourceString")
        if name:
            return f"{item_id} ({name})"
    return item_id


class IncrementalGzip:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.cache_path = self.root / ".datasetup-gzip-cache.json"
        try:
            cached = json.loads(self.cache_path.read_text(encoding="utf-8"))
            self.entries = (
                cached["entries"]
                if isinstance(cached, dict)
                and cached.get("version") == 1
                and isinstance(cached.get("entries"), dict)
                else {}
            )
        except (OSError, ValueError):
            self.entries = {}
        self.written = 0
        self.reused = 0
        self.originals = {}
        self.previous_set_names = _load_set_names(self.root / "CosmeticSets.json")
        self._baseline_json = {}

    def _key(self, destination):
        return Path(destination).resolve().relative_to(self.root).as_posix()

    def compress(self, source, destination, *, equivalent_json=True):
        return self.compress_bytes(Path(source).read_bytes(), destination, equivalent_json=equivalent_json)

    def compress_bytes(self, raw, destination, *, equivalent_json=True):
        destination = Path(destination)
        key = self._key(destination)
        if key.startswith("cosmetics/") and BLANK_BYTES.search(raw):
            try:
                data = json.loads(raw)
                if self.preserve_blank_text(data, destination):
                    raw = json.dumps(data, indent=2, ensure_ascii=False).encode("utf-8")
            except ValueError:
                pass
        digest = hashlib.sha256(raw).hexdigest()
        previous = self.entries.get(key)

        existed = destination.is_file()
        existing = None
        if existed:
            stat = destination.stat()
            if (previous and previous.get("sha256") == digest and
                    previous.get("size") == stat.st_size and
                    previous.get("mtime_ns") == stat.st_mtime_ns):
                self.reused += 1
                return False

            # Bootstrap the cache against existing outputs on the first run.
            try:
                with gzip.open(destination, "rb") as existing_file:
                    existing = existing_file.read()
                matches = existing == raw
                if equivalent_json and not matches:
                    matches = json.loads(existing) == json.loads(raw)
                if matches:
                    self.entries[key] = {
                        "sha256": digest,
                        "size": stat.st_size,
                        "mtime_ns": stat.st_mtime_ns,
                    }
                    self.reused += 1
                    return False
            except (OSError, EOFError, ValueError):
                pass

        self.originals.setdefault(key, (existed, existing))
        destination.parent.mkdir(parents=True, exist_ok=True)
        compressed = gzip.compress(raw, mtime=0)
        temp_path = destination.with_name(destination.name + ".datasetup-tmp")
        try:
            temp_path.write_bytes(compressed)
            os.replace(temp_path, destination)
        finally:
            if temp_path.exists():
                temp_path.unlink()
        stat = destination.stat()
        self.entries[key] = {
            "sha256": digest,
            "size": stat.st_size,
            "mtime_ns": stat.st_mtime_ns,
        }
        self.written += 1
        return True

    def preserve_blank_text(self, data, destination):
        if not _has_blank_text(data):
            return 0
        destination = Path(destination)
        try:
            with gzip.open(destination, "rb") as source:
                previous = json.load(source)
        except (OSError, EOFError, ValueError):
            previous = None
        changed = _preserve_text(data, previous)
        if destination.is_file() and _has_blank_text(data):
            key = self._key(destination)
            if key not in self._baseline_json:
                try:
                    result = subprocess.run(
                        ["git", "show", f"HEAD:data/{key}"],
                        cwd=self.root.parent, capture_output=True, check=False
                    )
                except OSError:
                    result = None
                try:
                    self._baseline_json[key] = json.loads(gzip.decompress(result.stdout)) if result and result.returncode == 0 else None
                except (OSError, EOFError, ValueError):
                    self._baseline_json[key] = None
            changed += _preserve_text(data, self._baseline_json[key])
        return changed

    def remove(self, destination):
        key = self._key(destination)
        if key not in self.originals:
            try:
                with gzip.open(destination, "rb") as existing_file:
                    existing = existing_file.read()
            except (OSError, EOFError):
                existing = None
            self.originals[key] = (True, existing)
        Path(destination).unlink()
        self.entries.pop(key, None)

    def write_report(self, report_path):
        report_path = Path(report_path)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = report_path.with_name(report_path.name + ".tmp")
        counts = {"ADDED": 0, "CHANGED": 0, "REMOVED": 0, "REPLACED": 0}
        set_names = (self.previous_set_names, _load_set_names(self.root / "CosmeticSets.json"))
        hotfixes = _load_hotfix_names(self.root / "hotfixes/current.json")

        with temp_path.open("w", encoding="utf-8", newline="\n") as report:
            report.write("Data setup compressed JSON changes\n\n")
            # `originals` is recorded as each output changes. Re-scanning every
            # modified data file through Git here can take minutes after setup
            # has otherwise completed, and includes changes from older runs.
            for key, (existed, original) in sorted(self.originals.items()):
                if key == "index.json.gz":
                    continue
                destination = self.root / key
                current = None
                if destination.is_file():
                    with gzip.open(destination, "rb") as current_file:
                        current = current_file.read()
                try:
                    current_json = json.loads(current) if current is not None else None
                    original_json = json.loads(original) if original is not None else None
                except (ValueError, TypeError):
                    current_json = original_json = None

                if current is None:
                    status = "REMOVED"
                elif existed and original is not None:
                    if current == original or (current_json is not None and current_json == original_json):
                        continue
                    status = "CHANGED"
                else:
                    status = "REPLACED" if existed else "ADDED"

                if original_json is None and current_json is None:
                    continue
                details = io.StringIO()
                before = original_json if original_json is not None else type(current_json)()
                after = current_json if current_json is not None else type(original_json)()
                _write_json_changes(details, before, after, set_names=set_names, skip_blank=key.startswith("cosmetics/"))
                if not details.getvalue():
                    continue

                counts[status] += 1
                heading = _changed_heading(key, current_json if current_json is not None else original_json, hotfixes)
                report.write(f"{status} {heading}\n")
                if status != "ADDED":
                    report.write(details.getvalue())
                report.write("\n")

            if not any(counts.values()):
                report.write("No compressed JSON files changed.\n\n")
            report.write("Summary: " + ", ".join(f"{count} {status.lower()}" for status, count in counts.items()) + "\n")

        os.replace(temp_path, report_path)
        return counts

    def save(self):
        payload = {"version": 1, "entries": self.entries}
        temp_path = self.cache_path.with_name(self.cache_path.name + ".tmp")
        temp_path.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
        os.replace(temp_path, self.cache_path)
