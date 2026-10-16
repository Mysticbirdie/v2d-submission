#!/bin/bash
# Reproduce the v2d-host runtime layout on a fresh host/container
# (weight-path symlinks + track1_out bind mount). Idempotent.
#
# The CARI4D downloader writes weights/cari4d/{cari4d,sam3d_body,hf_home}
# but run_inference expects weights/{cari4d,sam3d_body,hf_home} at root.
# Observed working layout on v2d-host (weights root = $WEIGHTS_DIR):
#   sam3d_body -> cari4d/sam3d_body        (root-level symlink)
#   hf_home    -> cari4d/hf_home           (root-level symlink)
#   cari4d/2026-08-25-09-35-57 -> cari4d/2026-08-25-09-35-57
#        (nested symlink: real ckpt lives one level deeper at
#         weights/cari4d/cari4d/2026-08-25-09-35-57/step200000.pth)
# NOTE: `gcloud storage rsync` SKIPS symlinks — after downloading the
# weights tree from GCS these three links must be recreated. That is
# what this script is for.
#
# Bind mount: ~/track1_out -> $OUT_DIR. A symlink breaks stage-resume:
# run_inference Path.resolve() canonicalizes output paths, so marker
# signatures stored under /home/... mismatch through a symlink. Bind
# mount preserves path identity.
#
# Usage: WEIGHTS_DIR=/mnt/v2d_data/weights OUT_DIR=/mnt/v2d_data/track1_out \
#        HOME_LINK_DIR=$HOME ./reprovision_layout.sh
set -euo pipefail

WEIGHTS_DIR="${WEIGHTS_DIR:-$HOME/v2d_weights}"
OUT_DIR="${OUT_DIR:-/mnt/v2d_data/track1_out}"
HOME_LINK_DIR="${HOME_LINK_DIR:-$HOME}"
CKPT_REL="cari4d/2026-08-25-09-35-57"   # relative to $WEIGHTS_DIR/cari4d

mkdir -p "$WEIGHTS_DIR" "$OUT_DIR" "$HOME_LINK_DIR/track1_out"

# --- weight-path symlinks (idempotent) ---
ln -sfn cari4d/sam3d_body "$WEIGHTS_DIR/sam3d_body"
ln -sfn cari4d/hf_home    "$WEIGHTS_DIR/hf_home"
if [ -d "$WEIGHTS_DIR/cari4d/$CKPT_REL" ] && [ ! -e "$WEIGHTS_DIR/$CKPT_REL" ]; then
  ln -sfn "$CKPT_REL" "$WEIGHTS_DIR/$CKPT_REL"
fi
echo "LINKS: $(ls -l "$WEIGHTS_DIR"/sam3d_body "$WEIGHTS_DIR"/hf_home "$WEIGHTS_DIR/$CKPT_REL" 2>/dev/null | awk '{print $9 $10 $11}' | tr '\n' ' ')"

# --- bind mount ~/track1_out -> $OUT_DIR (Linux hosts only) ---
LINK="$HOME_LINK_DIR/track1_out"
if ! command -v mountpoint >/dev/null 2>&1; then
  echo "SKIP: no mountpoint(1) — non-Linux host, leaving $LINK as plain dir"
else
  if [ -L "$LINK" ]; then
    rm "$LINK"
  fi
  mkdir -p "$LINK"
  if ! mountpoint -q "$LINK"; then
    if [ "$(id -u)" = "0" ]; then
      mount --bind "$OUT_DIR" "$LINK"
    else
      sudo -n mount --bind "$OUT_DIR" "$LINK" 2>/dev/null || \
        echo "WARN: bind mount needs root; $LINK left as plain dir"
    fi
  fi
  mountpoint -q "$LINK" && echo "BIND $LINK -> $OUT_DIR" || echo "NOBIND $LINK"
fi
