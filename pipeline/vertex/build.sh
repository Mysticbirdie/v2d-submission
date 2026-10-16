#!/bin/bash
# Build + push the Track-1 Vertex runner image via Cloud Build (x86_64,
# no local docker needed). Stages the build context from the repo so the
# image carries the SAME track1_run_episodes.py / env / layout script the
# VM runs.
#
# Usage: ./build.sh [tag]        (default tag: yyyymmdd)
set -euo pipefail
cd "$(dirname "$0")"
PROJECT="${GCP_PROJECT:?set GCP_PROJECT}"
REGION=us-west1
AR_REPO=v2d
TAG="${1:-$(date +%Y%m%d)}"
IMAGE="${REGION}-docker.pkg.dev/${PROJECT}/${AR_REPO}/track1-runner:${TAG}"

CTX=$(mktemp -d)
trap 'rm -rf "$CTX"' EXIT
cp Dockerfile entrypoint.sh "$CTX/"
cp ../track1_run_episodes.py ../track1_gcp_env.sh "$CTX/"
cp ../patches/track1_hotfixes_20261015/reprovision_layout.sh "$CTX/"

gcloud artifacts repositories describe "$AR_REPO" \
    --location="$REGION" --project="$PROJECT" >/dev/null 2>&1 || \
gcloud artifacts repositories create "$AR_REPO" \
    --repository-format=docker --location="$REGION" --project="$PROJECT" \
    --description="V2D Track-1 runner images"

gcloud builds submit "$CTX" --tag "$IMAGE" --project="$PROJECT" \
    --timeout=20m
echo "IMAGE=$IMAGE"
