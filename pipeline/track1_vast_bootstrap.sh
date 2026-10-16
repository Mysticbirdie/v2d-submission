#!/bin/bash
# Track-1 vast.ai host bootstrap — replicates the v2d docker image envs
# natively (vast instances ARE containers; no nested docker).
# All three modules share base pytorch/pytorch:2.5.1-cuda12.4-cudnn9-devel.
# Union of modules/v2d_{sam2,sam3d,cari4d}/docker/Dockerfile RUN steps,
# adapted to repo layout: /workspace/v2d_X  ->  $M/v2d_X
# Idempotent-ish; safe to re-run. Log: /root/vast_setup.log
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
export TORCH_CUDA_ARCH_LIST="8.0 8.6 8.9 9.0"
export FORCE_CUDA=1
# sam3d_objects.__init__ imports a proprietary `init` submodule unless
# LIDRA_SKIP_INIT is set — upstream Dockerfile exports it as an ENV.
export LIDRA_SKIP_INIT=1
# Persist beyond this script's env: post-bootstrap SSH sessions and runner
# scripts need LIDRA_SKIP_INIT for sam3d_objects imports and
# TORCH_CUDA_ARCH_LIST for any later torch cpp_extension JIT builds.
grep -q LIDRA_SKIP_INIT /etc/environment 2>/dev/null || \
  cat >> /etc/environment <<'ENV'
LIDRA_SKIP_INIT=1
TORCH_CUDA_ARCH_LIST="8.0 8.6 8.9 9.0"
ENV
M=${V2D_KIT:-/root/v2d_kit}/video_to_data/reconstruction/modules

echo "=== apt layer ==="
apt-get update --fix-missing -qq
apt-get install -y -qq python3-dev git wget curl zip unzip ffmpeg g++ gcc \
  build-essential cmake gfortran pkg-config yasm libgl1 libglib2.0-0 \
  libgtk2.0-dev libjpeg8-dev libtiff5-dev libavcodec-dev libavformat-dev \
  libswscale-dev libxine2-dev libv4l-dev libtbb-dev libatlas-base-dev \
  libfaac-dev libmp3lame-dev libtheora-dev libvorbis-dev libxvidcore-dev \
  libopencore-amrnb-dev libopencore-amrwb-dev x264 v4l-utils libprotobuf-dev \
  protobuf-compiler libgoogle-glog-dev libgflags-dev libgphoto2-dev \
  libhdf5-dev libflann-dev libboost-all-dev proj-data libproj-dev \
  libyaml-cpp-dev libzmq3-dev freeglut3-dev libxrender1 libxext6 libsm6 \
  libx11-6 libegl1-mesa libegl1-mesa-dev libgles2-mesa libgbm1 \
  libosmesa6-dev libspatialindex-dev

echo "=== tensorrt debs (tolerant) ==="
apt-get install -y -qq libnvinfer10 libnvinfer-plugin10 libnvonnxparsers10 \
  2>/dev/null || echo "TENSORRT_DEBS_SKIPPED (nonfatal)"

echo "=== pip: cari4d stack ==="
pip install -q --no-warn-script-location numpy==1.26.3 scipy joblib \
  scikit-learn ruamel.yaml trimesh pyyaml imageio \
  imageio-ffmpeg "imageio[pyav]" open3d transformations einops \
  kornia pyrender av h5py hdf5plugin videoio==0.3.0 scikit-image meshcat \
  webdataset omegaconf pypng roma seaborn opencv-contrib-python openpyxl \
  wandb matplotlib tqdm pillow accelerate timm yacs smplx tensorboardx \
  pycocotools rtree xatlas
# warp pin is a two-sided constraint on driver 12.8: warp>=1.15ish bundles
# CUDA-13-era toolchain and goes cpu-only (est_scale then IndexErrors in
# device_from_torch), while warp<~1.4 lacks warp.fem which kaolin imports.
# 1.9.1 = last CUDA-12.8 build with warp.fem — verified on the A6000 box.
pip install -q --no-warn-script-location "warp-lang==1.9.1"
pip install -q --no-warn-script-location pytorch-lightning hydra-core \
  hydra-submitit-launcher hydra-colorlog pyrootutils networkx==3.2.1 rich \
  dill pandas jsonlines loguru optree fvcore cython py-soma-x==0.2.1
pip install -q --no-warn-script-location kaolin==0.18.0 \
  -f https://nvidia-kaolin.s3.us-east-2.amazonaws.com/torch-2.5.1_cu124.html
# ORDER MATTERS: MoGe's dep pin replaces whatever utils3d is installed, so
# MoGe installs FIRST and the compat graft runs AFTER. Keep the cari4d pin:
# 925b8ed is the v2 API that v2d.moge.lib.image_to_depth imports
# (moge.model.v2); the sam3d-side pin (a8c37341) predates v2 — only its
# utils3d requirement was ever needed.
pip install -q --no-warn-script-location \
  "git+https://github.com/microsoft/MoGe.git@925b8ed835a7a9cdb7578ba15c658a0afc969030"
# utils3d lands at the MoGe pin (3fab839f); normalize in case it resolved
# as a version spec. 3fab839f renamed the numpy API, so sam3d_objects'
# 3913c65-era imports (depth_edge, normals_edge, points_to_normals,
# image_uv, image_mesh) are missing — utils3d_numpy_compat.py vendors
# those five at 3913c65 semantics (verified: all five import gates pass,
# 2026-10-14). moge keeps 3fab839f's pt->torch alias + *_map names natively.
pip install -q --no-warn-script-location --no-deps \
  "git+https://github.com/EasternJournalist/utils3d.git@3fab839f"
SITE=$(python -c "import site; print(site.getsitepackages()[0])")
COMPAT="$(dirname "$0")/utils3d_numpy_compat.py"
if [ -f "$COMPAT" ]; then
  cp "$COMPAT" "$SITE/utils3d/numpy/_v2d_compat.py"
  grep -q "_v2d_compat" "$SITE/utils3d/numpy/__init__.py" || cat >> \
    "$SITE/utils3d/numpy/__init__.py" <<'REG'

from ._v2d_compat import (depth_edge, normals_edge, points_to_normals,
                          image_uv, image_mesh)
__all__ += ["depth_edge", "normals_edge", "points_to_normals",
            "image_uv", "image_mesh"]
REG
else
  echo "UTILS3D_COMPAT_MISSING (pass utils3d_numpy_compat.py beside bootstrap)"
fi
pip install -q --no-warn-script-location fast_simplification gdown
pip install -q --no-warn-script-location \
  "tensorrt-cu12==10.7.0.post1" || echo "TENSORRT_PIP_SKIPPED (nonfatal)"

echo "=== pip: sam3d extras + annotate deps ==="
# build tools first — pytorch3d/gsplat/mycuda compile against the installed
# torch and must not run under PEP 517 build isolation.
pip install -q --no-warn-script-location setuptools wheel ninja
pip install -q --no-warn-script-location --no-build-isolation \
  astor easydict cumm-cu124 spconv-cu124 lightning flask gsplat pyvista \
  pymeshfix igraph "pyglet==2.1.15"
# sam-3d-objects provides the `sam3d_objects` package image_to_mesh imports.
# Upstream Dockerfile installs it --no-deps; we do the same (deps already
# landed above). flash-attn is intentionally skipped: upstream only needs it
# on A100/H100/H200 where ATTN_BACKEND=flash_attn; A6000 (sm_86) stays sdpa.
pip install -q --no-warn-script-location --no-deps \
  "git+https://github.com/facebookresearch/sam-3d-objects.git" || \
  echo "SAM3D_OBJECTS_SKIPPED"
# GroundingDINO (autoprompt convenience path only, not the scored
# pipeline) is a separate layer: run track1_gdino_setup.sh after this.

echo "=== compiled CUDA exts ==="
pip install -q --no-warn-script-location --no-build-isolation \
  "git+https://github.com/facebookresearch/pytorch3d.git@v0.7.9"
mkdir -p /root/third_party
# TODO: freeze nvdiffrast + sam-3d-objects SHAs after the next green
# bootstrap — HEAD floats today; pin whatever passed, don't guess.
[ -d /root/third_party/nvdiffrast ] || \
  git clone -q https://github.com/NVlabs/nvdiffrast /root/third_party/nvdiffrast
cd /root/third_party/nvdiffrast && \
  pip install -q --no-warn-script-location . --no-build-isolation
cd /root

echo "=== editable lib installs (every module dir carrying a pyproject) ==="
# --no-deps: the resolver must not re-resolve module dep specs against the
# pinned stack (numpy==1.26.3, utils3d@3fab839f+graft, moge, warp==1.9.1).
for mod in v2d_common v2d_mv v2d_mesh v2d_foundation_pose v2d_moge \
           v2d_sam3d_body v2d_cari4d v2d_sam2 v2d_sam3d; do
  for d in "$M/$mod" "$M/$mod/lib"; do
    [ -f "$d/pyproject.toml" ] && \
      pip install -q --no-warn-script-location --no-deps -e "$d"
  done
done
# extras variants
pip install -q --no-warn-script-location --no-deps -e "$M/v2d_common[io]" \
  -e "$M/v2d_mv[math,vis]" 2>/dev/null || true

echo "=== foundationpose exts (mycuda + mycpp) ==="
# mycpp needs Eigen3 + pybind11>=2.10 (apt 2.9.x is too old for py3.11 —
# PyFrameObject moved). Upstream source-builds both; we do the same.
apt-get install -y -qq libeigen3-dev
if ! cmake --find-package -DNAME=pybind11 -DCOMPILER_ID=GNU -DLANGUAGE=CXX \
     -DMODE=EXIST >/dev/null 2>&1; then
  cd /tmp && rm -rf pybind11 && git clone -q https://github.com/pybind/pybind11 \
    && cd pybind11 && git checkout -q v2.10.0 && mkdir -p build && cd build \
    && cmake .. -DCMAKE_BUILD_TYPE=Release -DPYBIND11_INSTALL=ON \
                -DPYBIND11_TEST=OFF && make -j6 && make install
fi
MCPP=$M/v2d_foundation_pose/lib/FoundationPose/mycpp
if [ -d "$MCPP" ]; then
  (cd "$MCPP" && mkdir -p build && cd build && \
   cmake .. -DPYTHON_EXECUTABLE="$(which python)" -DCMAKE_BUILD_TYPE=Release && \
   make -j"$(nproc)") || echo "MYCPP_SKIPPED"
fi
MC=$M/v2d_foundation_pose/lib/FoundationPose/bundlesdf/mycuda
[ -d "$MC" ] && (cd "$MC" && pip install -q --no-warn-script-location \
  --no-build-isolation -e . || echo "MYCUDA_SKIPPED")

echo "=== /workspace compat links (hardcoded container paths) ==="
# v2d_cari4d/lib/run_inference.py hardcodes /workspace/v2d_sam3d_body/lib
# (SAM3D_SOURCE_ROOT) and /workspace/v2d_foundation_pose/lib/FoundationPose
# into the stage-env PYTHONPATH — the container layout. On vast, /workspace
# already exists as a real dir (onstart.sh, ports.log), so recreate the
# layout by linking each module dir in — ln -sfn $M /workspace would nest
# the link INSIDE the dir instead.
mkdir -p /workspace
for d in "$M"/v2d_*; do
  [ -d "$d" ] && ln -sfn "$d" "/workspace/$(basename "$d")"
done

echo "=== gates ==="
python -c "import torch; print('torch', torch.__version__, 'cuda', torch.cuda.is_available())"
python -c "import pytorch3d; print('pytorch3d ok')" || echo PY3D_FAIL
python -c "import nvdiffrast; print('nvdiffrast ok')" || echo NVDIFFRAST_FAIL
python -c "import v2d.cari4d.lib.run_inference" || echo CARI4D_IMPORT_FAIL
python -c "import v2d.sam2.lib.video_to_masks" || echo SAM2_IMPORT_FAIL
python -c "import v2d.sam3d.lib.image_to_mesh" || echo SAM3D_IMPORT_FAIL
{ [ -d /workspace/v2d_sam3d_body/lib ] && \
  [ -d /workspace/v2d_foundation_pose/lib/FoundationPose ]; } \
  && echo WORKSPACE_SYMLINK_OK || echo WORKSPACE_SYMLINK_FAIL
echo "SETUP_DONE"
