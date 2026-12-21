# X6886TWRP CI — XOS 16.3.0.1 payload

Private CI repository for building the TWRP `vendor_boot` image for Infinix
X6886 (`X6886-16.3.0.165SP09(OP007PF001AZ)`, Android 16, slot B, kernel
`6.12.58`).

`overlay/` holds prebuilts dumped read-only from the running XOS 16.3.0.1
device and stock slot B `vendor_boot_b`:

- `device/prebuilt/dtb.img`: stock slot B `vendor_boot_b` dtb
  (`46ba1ac85f071bf9db6a9bbf8fce6e1b9197ed2b967bc92a4d2fc3d8e05aa2fb`).
- `device/recovery/root/lib/modules/`: 236 stock slot B modules (vermagic
  `6.12.58-android16-6-g32fc8147b5dc-4k`) + 3 current touch modules from
  `/odm_dlkm/lib/modules`; `adaptive-ts.ko` patched with the tree's
  `tools/patch_adaptive_ts_ko.py` (`defacc4c...`). Module lists updated.
- `device/recovery/root/vendor/firmware/`: changed/new firmware from current
  `/vendor/firmware`.
- `common/recovery/root/vendor/app/mcRegistry/`: 30 shared registry files
  updated to current firmware contents.

Workflow `.github/workflows/build.yml` syncs the TWRP-Test `twrp-16.0`
manifest shallow, checks out the device and common trees, applies this
overlay into the disposable checkouts, builds `m vendorbootimage`, verifies
AVB and the unpacked ramdisk payload, and uploads the image artifact.

## Release

Generated `vendor_boot-XOS16.3.0.1-X6886.img` images are published in GitHub
Releases with a SHA-256 sidecar. This recovery is **WIP**. It has been
boot-tested on the target X6886 FW165 device; decryption, touch, vibration,
and flashlight still require device-specific validation. Keep stock
`vendor_boot_b` or the proven YARP image available before testing.

## Credits and source provenance

This integration/build repository does not claim ownership of upstream code
or proprietary firmware payloads:

- TeamWin Recovery Project (TWRP): https://github.com/TeamWin
- TWRP-Test Android 16 manifest: https://github.com/TWRP-Test/platform_manifest_twrp_aosp
- usermahiro X6886 device tree / OrangeFox work: https://github.com/usermahiro/twrp-device_infinix_Infinix-X6886
- Transsion MT6789 recovery tree: https://github.com/transsion-mt6789-recovery/twrp-device_infinix_Infinix-X6886
- ramabondanp MT6789 common tree: https://github.com/ramabondanp/twrp-device_transsion_mt6789-common
- Infinix/Transsion: original firmware, DTB, kernel modules, firmware,
  TEE/mcRegistry payloads, and proprietary binaries.

The overlay was extracted read-only from X6886
`X6886-16.3.0.165SP09(OP007PF001AZ)` and contains local compatibility changes.
See upstream repositories and their license files for applicable licenses.
TWRP is GPL-3.0; original scripts and workflow in this repository are
GPL-3.0-or-later.
