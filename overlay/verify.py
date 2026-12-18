#!/usr/bin/env python3
"""Verify XOS 16.3.0.1 overlay applied to TWRP device/common trees.

Usage: verify.py <device_tree> <common_tree> [overlay_root]
Checks:
  - dtb matches stock XOS16 slot B vendor_boot_b dtb
  - all modules carry stock B vermagic and adaptive-ts is patched
  - module load/dep lists reference existing modules only
  - touch modules and lists match overlay payload
  - mcRegistry and firmware payload files match overlay payload
"""
from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

VERMAGIC = "6.12.58-android16-6-g32fc8147b5dc-4k SMP preempt mod_unload modversions aarch64"
DTB_SHA = "46ba1ac85f071bf9db6a9bbf8fce6e1b9197ed2b967bc92a4d2fc3d8e05aa2fb"
ADAPTIVE_SHA = "defacc4c41361920cbfb1280b6962c0bf167592a9c11527668560fa05a41ea41"
TOUCH_MODULES = ("adaptive-ts.ko", "focaltech_ft3683g.ko", "chipsemi_chsc5xxx_old.ko")
TOUCH_LOADS = ("adaptive-ts.ko", "focaltech_ft3683g.ko", "chipsemi_chsc5xxx_old.ko")


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def vermagic(path: Path) -> str:
    return subprocess.check_output(
        ["modinfo", "-F", "vermagic", str(path)], text=True
    ).strip()


def main(argv: list[str]) -> int:
    if len(argv) not in (3, 4):
        print(__doc__.strip())
        return 2
    dev = Path(argv[1])
    com = Path(argv[2])
    overlay = Path(argv[3]) if len(argv) == 4 else Path(__file__).resolve().parent
    errors: list[str] = []

    dtb = dev / "prebuilt/dtb.img"
    if not dtb.is_file() or sha(dtb) != DTB_SHA:
        errors.append(f"dtb mismatch: {dtb}")

    moddir = dev / "recovery/root/lib/modules"
    kos = sorted(moddir.glob("*.ko"))
    if len(kos) != 239:
        errors.append(f"expected 239 modules, found {len(kos)}")
    for ko in kos:
        if vermagic(ko) != VERMAGIC:
            errors.append(f"vermagic mismatch: {ko.name}: {vermagic(ko)}")

    adaptive = moddir / "adaptive-ts.ko"
    if not adaptive.is_file() or sha(adaptive) != ADAPTIVE_SHA:
        errors.append("adaptive-ts.ko is missing or not the patched build")
    else:
        r = subprocess.run(
            [sys.executable, str(dev / "tools/patch_adaptive_ts_ko.py"),
             "--check", str(adaptive)],
            capture_output=True, text=True,
        )
        if r.returncode != 0:
            errors.append(f"adaptive-ts patch check failed: {r.stdout}{r.stderr}")

    names = {p.name for p in kos}
    for listname in ("modules.load", "modules.load.recovery"):
        lp = moddir / listname
        if not lp.is_file():
            errors.append(f"missing {listname}")
            continue
        entries = [ln.strip() for ln in lp.read_text().splitlines() if ln.strip() and not ln.startswith("#")]
        for e in entries:
            if e not in names:
                errors.append(f"{listname}: missing module {e}")
        if listname == "modules.load.recovery":
            for t in TOUCH_LOADS:
                if t not in entries:
                    errors.append(f"modules.load.recovery missing {t}")
            # Touch controller drivers load after adaptive-ts; adaptive-ts
            # dependencies are resolved through modules.dep.
            idx = {t: entries.index(t) for t in TOUCH_LOADS if t in entries}
            if len(idx) == 3:
                if not (idx["adaptive-ts.ko"] < idx["focaltech_ft3683g.ko"]
                        and idx["adaptive-ts.ko"] < idx["chipsemi_chsc5xxx_old.ko"]):
                    errors.append("touch modules must be ordered after adaptive-ts")
    dep = moddir / "modules.dep"
    if dep.is_file():
        for ln in dep.read_text().splitlines():
            if not ln.strip() or ":" not in ln:
                continue
            left, right = ln.split(":", 1)
            for p in [left] + right.split():
                nm = Path(p).name
                if nm and nm not in names:
                    errors.append(f"modules.dep references missing {nm}")
    else:
        errors.append("missing modules.dep")

    # Copied payload must match overlay files exactly.
    for sub, root in (("device", dev), ("common", com)):
        src = overlay / sub
        if not src.is_dir():
            continue
        for f in src.rglob("*"):
            if not f.is_file():
                continue
            rel = f.relative_to(src)
            dst = root / rel
            if not dst.is_file():
                errors.append(f"missing applied file: {rel}")
            elif sha(f) != sha(dst):
                errors.append(f"applied file differs: {rel}")

    if errors:
        print("VERIFY FAILED")
        for e in errors[:40]:
            print("  -", e)
        if len(errors) > 40:
            print(f"  ... {len(errors) - 40} more")
        return 1
    print(f"VERIFY OK: {len(kos)} modules, dtb {DTB_SHA[:12]}, adaptive patched {ADAPTIVE_SHA[:12]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
