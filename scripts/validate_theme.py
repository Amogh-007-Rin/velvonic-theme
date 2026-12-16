#!/usr/bin/env python3
"""Validate Velvonic Theme Zed extension metadata, color formatting, keys, and WCAG contrast."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:  # pragma: no cover
    tomllib = None

HEX8_RE = re.compile(r"^#[0-9a-fA-F]{8}$")

REQUIRED_TERMINAL_ANSI_KEYS = [
    "terminal.ansi.background",
    "terminal.ansi.black",
    "terminal.ansi.red",
    "terminal.ansi.green",
    "terminal.ansi.yellow",
    "terminal.ansi.blue",
    "terminal.ansi.magenta",
    "terminal.ansi.cyan",
    "terminal.ansi.white",
    "terminal.ansi.bright_black",
    "terminal.ansi.bright_red",
    "terminal.ansi.bright_green",
    "terminal.ansi.bright_yellow",
    "terminal.ansi.bright_blue",
    "terminal.ansi.bright_magenta",
    "terminal.ansi.bright_cyan",
    "terminal.ansi.bright_white",
]

REQUIRED_SYNTAX_KEYS = [
    "attribute",
    "boolean",
    "comment",
    "comment.doc",
    "constant",
    "constructor",
    "embedded",
    "emphasis",
    "emphasis.strong",
    "enum",
    "function",
    "hint",
    "keyword",
    "label",
    "link_text",
    "link_uri",
    "namespace",
    "number",
    "operator",
    "predictive",
    "preproc",
    "primary",
    "property",
    "punctuation",
    "punctuation.bracket",
    "punctuation.delimiter",
    "punctuation.list_marker",
    "punctuation.special",
    "selector",
    "selector.pseudo",
    "string",
    "string.escape",
    "string.regex",
    "string.special",
    "string.special.symbol",
    "tag",
    "text.literal",
    "title",
    "type",
    "variable",
    "variable.special",
    "variant",
]

REQUIRED_STATUS_AND_VCS_KEYS = [
    "created",
    "created.background",
    "created.border",
    "modified",
    "modified.background",
    "modified.border",
    "deleted",
    "deleted.background",
    "deleted.border",
    "conflict",
    "renamed",
    "ignored",
    "hidden",
    "unreachable",
    "error",
    "error.background",
    "error.border",
    "warning",
    "warning.background",
    "warning.border",
    "info",
    "info.background",
    "info.border",
    "success",
    "success.background",
    "success.border",
    "hint",
    "hint.background",
    "hint.border",
    "version_control.added",
    "version_control.modified",
    "version_control.deleted",
]

PRIMARY_SYNTAX_COLORS = [
    ("foreground / primary", "#abb2bfff"),
    ("coral red (variable/property/tag)", "#e06c75ff"),
    ("green (string)", "#98c379ff"),
    ("yellow (type/enum/constructor)", "#e5c07bff"),
    ("blue (function/label)", "#61afefff"),
    ("purple (keyword/preproc)", "#c678ddff"),
    ("cyan (operator/regex/escape)", "#56b6c2ff"),
    ("orange (number/boolean/constant)", "#d19a66ff"),
]

REQUIRED_EXTENSION_FIELDS = [
    "id",
    "name",
    "version",
    "schema_version",
    "authors",
    "description",
    "repository",
]


def srgb_channel_to_linear(channel_8bit: int) -> float:
    """Convert an 8-bit sRGB channel (0-255) to relative linear intensity."""
    c = channel_8bit / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def relative_luminance(hex_rgba: str) -> float:
    """Compute WCAG 2.x relative luminance from an 8-digit RGBA hex color."""
    r = srgb_channel_to_linear(int(hex_rgba[1:3], 16))
    g = srgb_channel_to_linear(int(hex_rgba[3:5], 16))
    b = srgb_channel_to_linear(int(hex_rgba[5:7], 16))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    """Compute WCAG 2.x contrast ratio between two opaque hex colors."""
    lum1 = relative_luminance(fg_hex)
    lum2 = relative_luminance(bg_hex)
    lighter, darker = max(lum1, lum2), min(lum1, lum2)
    return (lighter + 0.05) / (darker + 0.05)


def collect_color_errors(style: dict, theme_name: str) -> list[str]:
    """Validate all color values in a theme style block as 8-character #RRGGBBAA strings."""
    errors: list[str] = []

    for key, value in style.items():
        if key in {"syntax", "players", "accents", "background.appearance"}:
            continue
        if isinstance(value, str):
            if not HEX8_RE.match(value):
                errors.append(f"[{theme_name}] style['{key}']={value!r} is not #RRGGBBAA")
        elif value is not None:
            errors.append(f"[{theme_name}] style['{key}'] has unexpected type {type(value).__name__}")

    for idx, accent in enumerate(style.get("accents", [])):
        if not isinstance(accent, str) or not HEX8_RE.match(accent):
            errors.append(f"[{theme_name}] accents[{idx}]={accent!r} is not #RRGGBBAA")

    for idx, player in enumerate(style.get("players", [])):
        for field in ("cursor", "background", "selection"):
            val = player.get(field)
            if not isinstance(val, str) or not HEX8_RE.match(val):
                errors.append(f"[{theme_name}] players[{idx}].{field}={val!r} is not #RRGGBBAA")

    for syn_key, syn_val in style.get("syntax", {}).items():
        if not isinstance(syn_val, dict):
            errors.append(f"[{theme_name}] syntax['{syn_key}'] must be an object")
            continue
        for color_field in ("color", "background_color"):
            cval = syn_val.get(color_field)
            if cval is not None and (not isinstance(cval, str) or not HEX8_RE.match(cval)):
                errors.append(
                    f"[{theme_name}] syntax['{syn_key}'].{color_field}={cval!r} is not #RRGGBBAA"
                )

    return errors


def parse_extension_toml(path: Path) -> dict:
    """Parse extension.toml with tomllib or a minimal fallback parser."""
    raw = path.read_text(encoding="utf-8")
    if tomllib is not None:
        return tomllib.loads(raw)

    parsed: dict[str, object] = {}
    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        k, v = [part.strip() for part in stripped.split("=", 1)]
        if v.isdigit():
            parsed[k] = int(v)
        elif v.startswith("["):
            parsed[k] = [item.strip().strip('"').strip("'") for item in v[1:-1].split(",") if item.strip()]
        else:
            parsed[k] = v.strip('"').strip("'")
    return parsed


def validate_repo(root: Path) -> int:
    """Run all validation checks and print a structured report."""
    errors: list[str] = []

    ext_path = root / "extension.toml"
    license_path = root / "LICENSE"
    theme_path = root / "themes" / "velvonic-theme.json"

    if not ext_path.is_file():
        errors.append("Missing extension.toml")
    else:
        ext_data = parse_extension_toml(ext_path)
        for field in REQUIRED_EXTENSION_FIELDS:
            if field not in ext_data or not ext_data[field]:
                errors.append(f"extension.toml missing or empty field: {field}")
        if ext_data.get("schema_version") != 1:
            errors.append(f"extension.toml schema_version must be 1, got {ext_data.get('schema_version')!r}")

    if not license_path.is_file() or not license_path.read_text(encoding="utf-8").strip():
        errors.append("Missing or empty LICENSE file")

    if not theme_path.is_file():
        errors.append("Missing themes/velvonic-theme.json")
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    try:
        theme_family = json.loads(theme_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: Invalid JSON in {theme_path}: {exc}", file=sys.stderr)
        return 1

    for top_key in ("$schema", "name", "author", "themes"):
        if top_key not in theme_family or not theme_family[top_key]:
            errors.append(f"Top-level JSON missing or empty key: {top_key}")

    themes = theme_family.get("themes", [])
    theme_names = [t.get("name") for t in themes if isinstance(t, dict)]
    for expected_name in ("Velvonic Theme", "Velvonic Theme (Balanced)"):
        if expected_name not in theme_names:
            errors.append(f"Missing expected theme variant: {expected_name!r}")

    for theme in themes:
        tname = theme.get("name", "<unnamed>")
        if theme.get("appearance") != "dark":
            errors.append(f"[{tname}] appearance must be 'dark'")
        style = theme.get("style")
        if not isinstance(style, dict):
            errors.append(f"[{tname}] missing style object")
            continue

        errors.extend(collect_color_errors(style, tname))

        for ansi_key in REQUIRED_TERMINAL_ANSI_KEYS:
            if ansi_key not in style:
                errors.append(f"[{tname}] missing terminal ANSI key: {ansi_key}")

        for status_key in REQUIRED_STATUS_AND_VCS_KEYS:
            if status_key not in style:
                errors.append(f"[{tname}] missing status/VCS key: {status_key}")

        syntax = style.get("syntax", {})
        for syn_key in REQUIRED_SYNTAX_KEYS:
            if syn_key not in syntax:
                errors.append(f"[{tname}] missing required syntax key: {syn_key}")

        editor_bg = style.get("editor.background")
        if editor_bg and HEX8_RE.match(editor_bg):
            print(f"\nWCAG Contrast Report for '{tname}' against editor.background ({editor_bg}):")
            for label, color_hex in PRIMARY_SYNTAX_COLORS:
                ratio = contrast_ratio(color_hex, editor_bg)
                status = "PASS" if ratio >= 4.5 else "FAIL"
                print(f"  - {label:34s} {color_hex} -> {ratio:.2f}:1 [{status}]")
                if ratio < 4.5:
                    errors.append(f"[{tname}] {label} ({color_hex}) contrast {ratio:.2f}:1 < 4.5:1")

    if errors:
        print("\nValidation FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("\nValidation PASSED: all schema keys, #RRGGBBAA hex codes, metadata, and WCAG checks succeeded.")
    return 0


if __name__ == "__main__":
    repo_root = Path(__file__).resolve().parent.parent
    sys.exit(validate_repo(repo_root))
