#!/usr/bin/env python3
"""Verify the unpacked built vendor_boot ramdisk contains the XOS16.3.0.1 payload."""
from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

VERMAGIC = "6.12.58-android16-6-g32fc8147b5dc-4k SMP preempt mod_unload modversions aarch64"
DTB_SHA = "46ba1ac85f071bf9db6a9bbf8fce6e1b9197ed2b967bc92a4d2fc3d8e05aa2fb"
ADAPTIVE_SHA = "defacc4c41361920cbfb1280b6962c0bf167592a9c11527668560fa05a41ea41"
LIBFSMGR_SHA = "c4098e7fbd8686a4dfbab334f431e6e7a75d3b7ba288ea2ed2c85cc966676321"
REQUIRED = (
    "init.recovery.mt6789.rc",
    "init.tee.rc",
    "system/etc/recovery.fstab",
    "system/etc/twrp.flags",
    "system/bin/hw/android.hardware.boot-service.mtk_recovery",
    "vendor/bin/hw/android.hardware.security.keymint@3.0-service.trustonic",
    "vendor/bin/hw/android.hardware.gatekeeper-service.trustonic",
    "vendor/bin/hw/vendor.trustonic.tee-service",
    "vendor/bin/mcDriverDaemon",
    "vendor/app/mcRegistry/020f0000000000000000000000000000.drbin",
    "twres",
)


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip())
        return 2
    p = Path(argv[1])
    errors: list[str] = []
    dtb = p / "dtb"
    if not dtb.is_file() or sha(dtb) != DTB_SHA:
        errors.append("dtb hash mismatch")
    rd = p / "rd"
    for rel in REQUIRED:
        if not (rd / rel).exists():
            errors.append(f"missing {rel}")
    moddir = rd / "lib/modules"
    kos = sorted(moddir.glob("*.ko"))
    if len(kos) != 239:
        errors.append(f"expected 239 modules, found {len(kos)}")
    for ko in kos:
        try:
            vm = subprocess.check_output(["modinfo", "-F", "vermagic", str(ko)], text=True).strip()
        except Exception as exc:
            errors.append(f"modinfo failed for {ko.name}: {exc}")
            continue
        if vm != VERMAGIC:
            errors.append(f"vermagic mismatch: {ko.name}: {vm}")
    ad = moddir / "adaptive-ts.ko"
    if not ad.is_file() or sha(ad) != ADAPTIVE_SHA:
        errors.append("adaptive-ts.ko not patched/current")
    fsmgr = rd / "system/lib64/libfs_mgr.so"
    if not fsmgr.is_file() or sha(fsmgr) != LIBFSMGR_SHA:
        errors.append("libfs_mgr.so not permissive-patched")
    elif fsmgr.read_bytes()[0x7e570:0x7e578].hex() != "20008052c0035fd6":
        errors.append("libfs_mgr.so permissive patch bytes wrong")
    for sub, n in (("vendor/firmware", 82), ("vendor/app/mcRegistry", 43),
                   ("vendor/etc/vintf", 55)):
        found = sum(1 for p in (rd / sub).rglob("*") if p.is_file())
        if found != n:
            errors.append(f"{sub}: expected {n} files, found {found}")
    load = moddir / "modules.load.recovery"
    if not load.is_file():
        errors.append("missing modules.load.recovery")
    else:
        entries = [l.strip() for l in load.read_text().splitlines() if l.strip()]
        for t in ("adaptive-ts.ko", "focaltech_ft3683g.ko", "chipsemi_chsc5xxx_old.ko"):
            if t not in entries:
                errors.append(f"modules.load.recovery missing {t}")
    # Empty recovery fragment: zstd cpio archive with no files.
    rd01 = p / "vendor_ramdisk01"
    if not rd01.is_file():
        errors.append("missing vendor_ramdisk01 (empty recovery fragment)")
    else:
        raw = subprocess.run(["zstd", "-dc", str(rd01)], capture_output=True, check=True).stdout
        lst = subprocess.run(["cpio", "-it"], input=raw, capture_output=True)
        if lst.stdout.strip():
            errors.append(f"recovery fragment not empty: {lst.stdout[:100]!r}")
    if errors:
        print("BUILT IMAGE VERIFY FAILED")
        for e in errors[:40]:
            print(" -", e)
        return 1
    print(f"BUILT IMAGE VERIFY OK: {len(kos)} modules, dtb {DTB_SHA[:12]}, adaptive {ADAPTIVE_SHA[:12]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
