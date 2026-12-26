#!/usr/bin/env python3
"""将 clash/clashmate/*.list 作为唯一数据源，自动校验并生成 Nikki Classical 规则与 sing-box 规则集（JSON + SRS）。"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "clash" / "clashmate"
NIKKI_DIR = ROOT / "Nikki"
SINGBOX_DIR = ROOT / "singbox" / "rules"

RULE_MAP = [
    ("SelfDirect.list", "SelfDirect.list", "self_direct", None),
    ("SelfProxy.list", "SelfProxy.list", "self_proxy", NIKKI_DIR / "extra_proxy.list"),
    ("Emby.list", "Emby.list", "self_emby", None),
]

BAD_QUOTES = ("‘", "’", "“", "”")
QUOTE_STRIP = "'\"‘’“” \t\r\n"


def parse_domain_yaml(path: Path):
    """解析 Clash/Mihomo behavior: domain 列表，校验引号规范并去重。"""
    text = path.read_text(encoding="utf-8")
    errors = []
    ordered_entries = []  # list of (kind, value) where kind in {"domain", "domain_suffix"}
    seen = set()

    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#") or line.lower() == "payload:":
            continue
        if any(q in line for q in BAD_QUOTES):
            errors.append(f"{path.name}:{lineno} 包含中文全角引号: {line}")
        if not line.startswith("-"):
            errors.append(f"{path.name}:{lineno} 缺少 YAML 列表前缀 '-': {line}")
            continue

        item = line[1:].strip()
        if (item.startswith("'") and not item.endswith("'")) or (item.startswith('"') and not item.endswith('"')):
            errors.append(f"{path.name}:{lineno} 引号未闭合: {line}")

        val = item.strip(QUOTE_STRIP)
        if not val:
            continue

        if val.startswith("+.") or val.startswith("*.") or val.startswith("."):
            clean = val.lstrip("+*.").lower()
            entry = ("domain_suffix", clean)
        else:
            clean = val.lower()
            entry = ("domain", clean)

        if entry in seen:
            errors.append(f"{path.name}:{lineno} 存在重复规则: {clean}")
            continue
        seen.add(entry)
        ordered_entries.append(entry)

    return ordered_entries, errors


def build_nikki_classical(entries, extra_path: Path | None) -> str:
    lines = [
        "# 此文件由 scripts/build_rules.py 自动生成，请勿直接手工修改（请编辑 clash/clashmate/*.list）",
        "",
    ]
    seen_lines = set()
    for kind, val in entries:
        prefix = "DOMAIN-SUFFIX" if kind == "domain_suffix" else "DOMAIN"
        rule_line = f"{prefix},{val}"
        if rule_line not in seen_lines:
            seen_lines.add(rule_line)
            lines.append(rule_line)

    if extra_path and extra_path.exists():
        lines.append("")
        for raw in extra_path.read_text(encoding="utf-8").splitlines():
            stripped = raw.strip()
            if not stripped:
                if lines and lines[-1] != "":
                    lines.append("")
                continue
            if stripped.startswith("#"):
                lines.append(stripped)
                continue
            if stripped not in seen_lines:
                seen_lines.add(stripped)
                lines.append(stripped)

    return "\n".join(lines).rstrip() + "\n"


def build_singbox_json(entries) -> dict:
    domains = [val for kind, val in entries if kind == "domain"]
    suffixes = [val for kind, val in entries if kind == "domain_suffix"]
    rule = {}
    if domains:
        rule["domain"] = domains
    if suffixes:
        rule["domain_suffix"] = suffixes
    return {
        "version": 3,
        "rules": [rule] if rule else [],
    }


def main():
    parser = argparse.ArgumentParser(description="Build Nikki & sing-box rule-sets from clash/clashmate/*.list")
    parser.add_argument("--compile-srs", action="store_true", help="使用 sing-box 二进制编译 .srs 文件")
    args = parser.parse_args()

    NIKKI_DIR.mkdir(parents=True, exist_ok=True)
    SINGBOX_DIR.mkdir(parents=True, exist_ok=True)

    all_errors = []
    generated_json_files = []

    for src_name, nikki_name, sb_stem, extra_path in RULE_MAP:
        src_path = SRC_DIR / src_name
        if not src_path.exists():
            all_errors.append(f"缺少源文件: {src_path}")
            continue

        entries, errs = parse_domain_yaml(src_path)
        all_errors.extend(errs)
        if not entries:
            all_errors.append(f"源文件为空: {src_path}")
            continue

        # 1) 生成 Nikki Classical 列表
        nikki_out = NIKKI_DIR / nikki_name
        nikki_out.write_text(build_nikki_classical(entries, extra_path), encoding="utf-8")

        # 2) 生成 sing-box 原生 JSON 规则集
        sb_json = SINGBOX_DIR / f"{sb_stem}.json"
        sb_json.write_text(
            json.dumps(build_singbox_json(entries), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        generated_json_files.append((sb_json, SINGBOX_DIR / f"{sb_stem}.srs"))
        print(f"[OK] {src_name}: {len(entries)} 条规则 -> {nikki_out.relative_to(ROOT)}, {sb_json.relative_to(ROOT)}")

    if all_errors:
        print("\n规则语法校验失败：", file=sys.stderr)
        for err in all_errors:
            print("  -", err, file=sys.stderr)
        sys.exit(1)

    if args.compile_srs:
        sb_bin = shutil.which("sing-box")
        if not sb_bin:
            print("ERROR: 未找到 sing-box 命令，无法编译 .srs", file=sys.stderr)
            sys.exit(2)
        for json_path, srs_path in generated_json_files:
            subprocess.run(
                [sb_bin, "rule-set", "compile", str(json_path), "-o", str(srs_path)],
                check=True,
            )
            print(f"[SRS] {json_path.relative_to(ROOT)} -> {srs_path.relative_to(ROOT)} ({srs_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
