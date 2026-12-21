# YARP — Yet Another Recovery Project

Custom recovery for the Infinix HOT 60 Pro+ X6886.

## Device

- Model: Infinix X6886
- Firmware: `X6886-16.3.0.165SP09(OP007PF001AZ)`
- Android: 16
- Target: `vendor_boot_b`

## Image

Release image:

`vendor_boot-XOS16.3.0.1-X6886.img`

SHA-256:

`7df050ce867a835f4c57a8b1d3fbeab4ba790efa8221a610f547e7342858266b`

YARP has been boot-tested on the target X6886 FW165 device. Keep the stock
`vendor_boot_b` image as a rollback before flashing.

## Credits

- TeamWin Recovery Project: https://github.com/TeamWin
- TWRP-Test: https://github.com/TWRP-Test/platform_manifest_twrp_aosp
- X6886 device tree by usermahiro:
  https://github.com/usermahiro/twrp-device_infinix_Infinix-X6886
- Transsion MT6789 recovery tree:
  https://github.com/transsion-mt6789-recovery/twrp-device_infinix_Infinix-X6886
- MT6789 common tree by ramabondanp:
  https://github.com/ramabondanp/twrp-device_transsion_mt6789-common
- Infinix/Transsion: proprietary firmware, DTB, modules, firmware, TEE,
  mcRegistry files, and hardware-specific binaries.

See the upstream repositories for their respective licenses. Original YARP
files are GPL-3.0-or-later.
