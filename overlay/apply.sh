#!/bin/bash
# Apply XOS 16.3.0.1 compatibility prebuilts by copying overlay files into
# disposable TWRP device/common checkouts. Originals in this overlay are never
# moved or modified.
#
# Usage: apply.sh <device_tree> <common_tree>
set -euo pipefail

if [ "$#" -ne 2 ]; then
    echo "usage: $0 <device_tree> <common_tree>" >&2
    exit 2
fi

here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
dev=$1
com=$2

[ -d "$dev/recovery/root" ] || { echo "not a device tree: $dev" >&2; exit 1; }
[ -d "$com/recovery/root" ] || { echo "not a common tree: $com" >&2; exit 1; }

cp -a "$here/device/." "$dev/"
cp -a "$here/common/." "$com/"

python3 "$dev/tools/patch_adaptive_ts_ko.py" --check "$dev/recovery/root/lib/modules/adaptive-ts.ko"
python3 "$here/verify.py" "$dev" "$com" "$here"
