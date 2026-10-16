#!/bin/bash
# GroundingDINO layer for the vast Track-1 host — runs AFTER bootstrap.
# Mirrors modules/v2d_grounding_dino/docker/Dockerfile.
set -uo pipefail
export TORCH_CUDA_ARCH_LIST="7.0;7.5;8.0;8.6;8.9;9.0"
export FORCE_CUDA=1

[ -d /tmp/GroundingDINO ] && rm -rf /tmp/GroundingDINO
git clone -q https://github.com/IDEA-Research/GroundingDINO.git /tmp/GroundingDINO
cd /tmp/GroundingDINO && pip install --no-build-isolation . && cd /root
pip install -q --no-warn-script-location "transformers==4.27.4" \
  huggingface-hub requests Pillow

# bert-base-uncased = SwinT text encoder; prefetch into the DEFAULT HF
# cache so first predict() never depends on live Hub. Do NOT export
# HF_HOME/HF_HUB_OFFLINE globally — v2d.sam3d image_to_mesh reads HF_HOME
# first and would look in the wrong place for its moge cache.
python -c "from transformers import AutoTokenizer, BertModel; \
AutoTokenizer.from_pretrained('bert-base-uncased'); \
BertModel.from_pretrained('bert-base-uncased')" || echo BERT_PREFETCH_SKIPPED

# editable installs for gdino module + common datatypes
M=${V2D_KIT:-/root/v2d_kit}/video_to_data/reconstruction/modules
for d in "$M/v2d_grounding_dino" "$M/v2d_grounding_dino/lib" "$M/v2d_common"; do
  [ -f "$d/pyproject.toml" ] && pip install -q --no-warn-script-location -e "$d"
done

mkdir -p ${V2D_WEIGHTS:-/root/v2d_weights}/grounding_dino
wget -q --show-progress \
  https://github.com/IDEA-Research/GroundingDINO/releases/download/v0.1.0-alpha/groundingdino_swint_ogc.pth \
  -O ${V2D_WEIGHTS:-/root/v2d_weights}/grounding_dino/groundingdino_swint_ogc.pth

# post-check: transformers downgrade must not break cari4d/sam2/sam3d imports
python -c "import groundingdino; print('gdino ok')" || echo GDINO_FAIL
python -c "import v2d.cari4d.lib.run_inference" || echo CARI4D_IMPORT_FAIL
python -c "import v2d.sam2.lib.video_to_masks" || echo SAM2_IMPORT_FAIL
echo "GDINO_SETUP_DONE"
