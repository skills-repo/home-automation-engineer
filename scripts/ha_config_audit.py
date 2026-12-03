#!/usr/bin/env python3
"""Offline audit of Home Assistant YAML for known anti-patterns.

Deterministic, stdlib only, read-only. Does not contact an HA instance.
Exit codes: 0 = clean (or warnings without --strict), 1 = findings with --strict,
2 = usage/IO error.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass


@dataclass
class Finding:
    file: str
    line: int
    rule: str
    severity: str
    message: str


RULES = {
    "HA001": ("error", "top-level enabled: false is not a valid automations.yaml key"),
    "HA002": ("error", "color_temp (mireds) was removed in 2026.3; use color_temp_kelvin"),
    "HA003": ("error", "template numeric comparison; prefer native numeric_state condition"),
    "HA004": ("warning", "state trigger on motion/occupancy/door sensor; check purpose-specific trigger"),
    "HA005": ("warning", "device_id present; triggers should use entity_id or device_ieee"),
    "HA006": ("error", "user-configurable polling interval; HA integrations must not expose it"),
    "HA007": ("error", "!input inside a Jinja expression; bind it to variables: first"),
    "HA008": ("error", "vacuum.send_command uses vendor room IDs; use vacuum.clean_area"),
    "HA009": ("warning", "removed/legacy presence trigger or condition; use state trigger to home/not_home"),
    "HA010": ("warning", "wait_for_trigger can hang when the condition already holds; review wait_template + timeout"),
}

ENTITY_HINT = re.compile(r"binary_sensor\.[A-Za-z0-9_.-]*(motion|occupancy|door)", re.I)
TEMPLATE_INPUT = re.compile(r"\{\{[^}]*!input[^}]*\}\}|\{%[^%]*!input[^%]*%\}")
NUMERIC_IN_TEMPLATE = re.compile(r"\b(float|int)\b[^%\n]*[<>]=?")


def collect_files(paths: list[str]) -> list[str]:
    out: list[str] = []
    for p in paths:
        if os.path.isdir(p):
            for root, dirs, files in os.walk(p):
                dirs[:] = [d for d in dirs if d not in {".git", "__pycache__"}]
                for f in sorted(files):
                    if f.endswith((".yaml", ".yml")):
                        out.append(os.path.join(root, f))
        elif os.path.isfile(p):
            out.append(p)
        else:
            raise OSError(f"path not found: {p}")
    return out


def audit_file(path: str) -> list[Finding]:
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        raw = fh.readlines()
    findings: list[Finding] = []
    active = [i for i, line in enumerate(raw) if line.strip() and not line.lstrip().startswith("#")]
    active_pos = {orig: pos for pos, orig in enumerate(active)}

    def lookahead(idx: int, count: int) -> list[int]:
        pos = active_pos.get(idx)
        if pos is None:
            return []
        return active[pos + 1: pos + 1 + count]

    for idx, line in enumerate(raw):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(line) - len(line.lstrip())
        add = lambda rule, msg: findings.append(
            Finding(os.path.normpath(path), idx + 1, rule, RULES[rule][0], msg)
        )

        if indent == 0 and re.match(r"^enabled\s*:\s*false\s*$", stripped):
            add("HA001", RULES["HA001"][1])
        if re.search(r"\bcolor_temp\s*:", stripped):
            add("HA002", RULES["HA002"][1])
        if re.match(r"^-?\s*condition\s*:\s*template\s*$", stripped):
            window = lookahead(idx, 5)
            if any(NUMERIC_IN_TEMPLATE.search(raw[j]) for j in window):
                add("HA003", RULES["HA003"][1])
        if re.search(r"\b(trigger|platform)\s*:\s*state\s*$", stripped):
            window = lookahead(idx, 4)
            if ENTITY_HINT.search(stripped) or any(ENTITY_HINT.search(raw[j]) for j in window):
                add("HA004", RULES["HA004"][1])
        if re.search(r"\bdevice_id\s*:", stripped):
            add("HA005", RULES["HA005"][1])
        if re.search(r"\b(scan_interval|update_interval)\s*:", stripped):
            add("HA006", RULES["HA006"][1])
        if TEMPLATE_INPUT.search(stripped):
            add("HA007", RULES["HA007"][1])
        if "vacuum.send_command" in stripped:
            add("HA008", RULES["HA008"][1])
        if re.search(r"\b(entered_home|left_home|is_home|is_not_home)\b", stripped):
            add("HA009", RULES["HA009"][1])
        if "wait_for_trigger:" in stripped:
            add("HA010", RULES["HA010"][1])
    return findings


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Audit Home Assistant YAML for known anti-patterns (offline, read-only)."
    )
    ap.add_argument("paths", nargs="+", help="YAML file(s) or directory to scan")
    ap.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    ap.add_argument("--strict", action="store_true", help="exit 1 when any finding exists")
    args = ap.parse_args()

    try:
        files = collect_files(args.paths)
    except OSError as exc:
        print(f"ha_config_audit: {exc}", file=sys.stderr)
        return 2

    findings: list[Finding] = []
    for f in files:
        findings.extend(audit_file(f))

    errors = sum(1 for f in findings if f.severity == "error")
    warnings = len(findings) - errors
    if args.json:
        print(json.dumps({
            "files_scanned": len(files),
            "summary": {"errors": errors, "warnings": warnings},
            "findings": [asdict(f) for f in findings],
        }, ensure_ascii=False, indent=2))
    else:
        print(f"scanned {len(files)} file(s): {errors} error(s), {warnings} warning(s)")
        for f in findings:
            print(f"{f.file}:{f.line}: {f.severity.upper()} {f.rule} {f.message}")
    return 1 if args.strict and findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
