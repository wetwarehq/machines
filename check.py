#!/usr/bin/env python3
"""Verify every machine formalization in `machines/<slug>/`.

Usage:
    python3 check.py --selftest
    python3 check.py --list
    python3 check.py --machine turing-machine
"""

from __future__ import annotations

import argparse
import importlib.util
from pathlib import Path
import re
import sys
import time

ROOT = Path(__file__).resolve().parent
MACHINES_DIR = ROOT / "machines"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.protocol import MachineSpec, SelftestReport, validate_spec  # noqa: E402

REQUIRED_HEADINGS = (
    "## Formal Definition",
    "## Faithfulness Boundary",
    "## Executable Witness",
)

REQUIRED_MANIFEST_HEADINGS = (
    "## First Principles (25%)",
    "## Brute Fact (25%)",
    "## Abstraction (50%)",
    "## Feynman Check",
)


def discover_machine_dirs(only_slug: str | None = None) -> list[Path]:
    if not MACHINES_DIR.is_dir():
        raise FileNotFoundError(f"Missing machines directory: {MACHINES_DIR}")
    dirs = sorted(
        p for p in MACHINES_DIR.iterdir() if p.is_dir() and not p.name.startswith(".")
    )
    if only_slug is not None:
        dirs = [p for p in dirs if p.name == only_slug]
        if not dirs:
            raise ValueError(f"Unknown machine slug: {only_slug!r}")
    return dirs


def load_machine_module(machine_dir: Path):
    module_path = machine_dir / "machine.py"
    mod_name = f"machines_{machine_dir.name.replace('-', '_')}"
    spec = importlib.util.spec_from_file_location(mod_name, module_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module spec for {module_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = module
    spec.loader.exec_module(module)
    return module


def verify_gfm_math_rendering(md_path: Path) -> list[str]:
    """Static guard for GitHub GFM math & inline-symbol rendering."""
    text = md_path.read_text(encoding="utf-8")
    errors: list[str] = []
    in_fence = False
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.lstrip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if "$$" in line:
            errors.append(f"{md_path.name}:{lineno}: use fenced ```math instead of $$")
        if re.search(r"`\|[01]>`", line):
            errors.append(f"{md_path.name}:{lineno}: ASCII ket in backticks; use $`|0\\rangle`$")
        is_table = stripped.startswith("|") and stripped.endswith("|")
        for m in re.finditer(r"\$`([^`\n]+?)`\$", line):
            body = m.group(1)
            if "<" in body or ">" in body:
                errors.append(f"{md_path.name}:{lineno}: use \\lt/\\gt instead of </> in math")
            if is_table and re.search(r"(?<!\\)\|", body):
                errors.append(f"{md_path.name}:{lineno}: raw '|' inside table math; use \\vert or \\mid")
        # Strip $`...`$ and `...` then ensure no raw $ remains
        cleaned = re.sub(r"\$`[^`\n]+?`\$", "", line)
        cleaned = re.sub(r"`[^`\n]+?`", "", cleaned)
        if re.search(r"(?<!\\)\$", cleaned):
            errors.append(f"{md_path.name}:{lineno}: unprotected '$' outside $`...`$")
    return errors


def verify_markdown(machine_dir: Path, spec: MachineSpec) -> list[str]:
    errors: list[str] = []
    md_path = machine_dir / "FORMALIZATION.md"
    if not md_path.is_file():
        errors.append(f"missing {md_path.name}")
    else:
        text = md_path.read_text(encoding="utf-8")
        if len(text.strip()) < 120:
            errors.append("FORMALIZATION.md is unexpectedly short")
        for heading in REQUIRED_HEADINGS:
            if heading not in text:
                errors.append(f"FORMALIZATION.md missing required section {heading!r}")
        if spec.tier.value not in text:
            errors.append(f"FORMALIZATION.md does not mention tier {spec.tier.value!r}")
        errors.extend(verify_gfm_math_rendering(md_path))

    manifest_path = machine_dir / "MANIFEST.md"
    if not manifest_path.is_file():
        errors.append(f"missing {manifest_path.name}")
    else:
        mtext = manifest_path.read_text(encoding="utf-8")
        if len(mtext.strip()) < 300:
            errors.append("MANIFEST.md is unexpectedly short")
        for heading in REQUIRED_MANIFEST_HEADINGS:
            if heading not in mtext:
                errors.append(f"MANIFEST.md missing required section {heading!r}")
        errors.extend(verify_gfm_math_rendering(manifest_path))
    return errors


def check_machine(machine_dir: Path, run_selftest: bool) -> tuple[bool, str]:
    slug = machine_dir.name
    py_path = machine_dir / "machine.py"
    if not py_path.is_file():
        return False, f"FAIL {slug}: missing machine.py"

    t0 = time.perf_counter()
    try:
        mod = load_machine_module(machine_dir)
    except Exception as exc:
        return False, f"FAIL {slug}: import error: {exc}"

    if not hasattr(mod, "SPEC"):
        return False, f"FAIL {slug}: missing SPEC export"
    spec = mod.SPEC
    errors = validate_spec(spec, expected_slug=slug)
    errors.extend(verify_markdown(machine_dir, spec))
    if errors:
        return False, f"FAIL {slug}: " + "; ".join(errors)

    if not run_selftest:
        return True, f"SPEC {slug} [{spec.tier.value}] ({spec.category.value}) — {spec.name}"

    if not hasattr(mod, "selftest") or not callable(mod.selftest):
        return False, f"FAIL {slug}: missing callable selftest()"

    try:
        report = mod.selftest()
    except Exception as exc:
        return False, f"FAIL {slug}: selftest raised {type(exc).__name__}: {exc}"

    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    if not isinstance(report, SelftestReport):
        return False, f"FAIL {slug}: selftest() must return SelftestReport"
    if report.slug != slug:
        return False, f"FAIL {slug}: report.slug {report.slug!r} != {slug!r}"
    if not report.passed or report.checks < 1:
        return False, f"FAIL {slug}: selftest failed ({report.summary})"

    return (
        True,
        f"PASS {slug:<34} [{spec.tier.value:<10}] "
        f"({report.checks:>2} checks, {elapsed_ms:6.1f} ms) — {report.summary}",
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify wetwarehq/machines formalizations.")
    parser.add_argument(
        "--selftest",
        action="store_true",
        help="Validate specs, Markdown docs, and execute every machine's selftest().",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all machine formalizations and tiers without executing selftests.",
    )
    parser.add_argument(
        "--machine",
        type=str,
        default=None,
        help="Verify only a single machine slug.",
    )
    args = parser.parse_args(argv)
    run_selftest = args.selftest or not args.list

    dirs = discover_machine_dirs(args.machine)
    failures = 0
    total_checks = 0
    if args.machine is None:
        for root_md in (ROOT / "README.md", ROOT / "SPEC.md"):
            if root_md.is_file():
                doc_errs = verify_gfm_math_rendering(root_md)
                if doc_errs:
                    print(f"FAIL {root_md.name}: " + "; ".join(doc_errs))
                    failures += 1
    for d in dirs:
        ok, line = check_machine(d, run_selftest=run_selftest)
        print(line)
        if not ok:
            failures += 1
        elif run_selftest:
            # Parse check count for summary line
            try:
                part = line.split("(")[1].split(" checks")[0]
                total_checks += int(part.strip())
            except Exception:
                pass

    print("-" * 78)
    if run_selftest:
        print(
            f"Summary: {len(dirs) - failures}/{len(dirs)} machines passed "
            f"({total_checks} assertions executed, {failures} failures)."
        )
    else:
        print(f"Summary: {len(dirs)} machines catalogued ({failures} schema failures).")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
