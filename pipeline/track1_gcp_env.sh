#!/bin/bash
# GCP Track-1 env wrapper (v2d-host). Source this or run commands under it.
# Maps the driver's /root vast defaults to the GCP $HOME layout and puts the
# venv python first so subprocess "python -m v2d.*" calls resolve into the
# host-native stack. Usage:
#   source ~/track1_gcp_env.sh
#   python ~/track1_run_episodes.py --episodes 0
export TRACK1_DATA="$HOME/v2d_data/track_1"
export TRACK1_IN="$HOME/track1_in"
export TRACK1_OUT="$HOME/track1_out"
export TRACK1_RECEIPTS="$HOME/track1_receipts"
export V2D_WEIGHTS="$HOME/v2d_weights"
export LIDRA_SKIP_INIT=1
export TORCH_CUDA_ARCH_LIST="8.0 8.6 8.9 9.0"
export PYOPENGL_PLATFORM=egl
export OPENCV_IO_ENABLE_OPENEXR=1
export HYDRA_FULL_ERROR=1
export HF_HUB_DISABLE_XET=1
export HF_TOKEN="$(cat "$HOME/.cache/huggingface/token" 2>/dev/null || true)"
export PATH="$HOME/track1_venv/bin:/usr/local/cuda/bin:$PATH"
# OOM mitigations (patches/track1_hotfixes_20261015): expandable_segments for
# reserved-unallocated fragmentation; FP xyzmap chunk 16 for stage-03 scorer;
# refineout checkpoint every 50 steps so stage-07 survives preemption.
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
export FP_XYZMAP_CHUNK=16
export MHR_POSTOPT_SAVE_EVERY=50
