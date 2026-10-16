# Vertex CustomJob image for Track-1 recon episodes (2026-10-15).
# Flattened single container: the job pulls the exact venv + patched v2d_kit
# tarballs + weights + inputs from GCS at boot — same bytes as v2d-host,
# zero rebuild risk. Compiled venv expects /usr/bin/python3 -> python3.10
# on Ubuntu 22.04 + CUDA 12.4 (devel for warp-lang runtime nvcc).
FROM nvidia/cuda:12.4.0-devel-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      python3.10 python3.10-minimal libpython3.10-stdlib \
      ffmpeg libgl1 libegl1 libgles2 libglib2.0-0 libsm6 libxext6 libxrender1 \
      pigz ca-certificates curl gnupg \
    && ln -sf /usr/bin/python3.10 /usr/bin/python3 \
    && rm -rf /var/lib/apt/lists/*

RUN echo "deb [signed-by=/usr/share/keyrings/cloud.google.gpg] https://packages.cloud.google.com/apt cloud-sdk main" \
      > /etc/apt/sources.list.d/google-cloud-sdk.list \
    && curl -fsSL https://packages.cloud.google.com/apt/doc/apt-key.gpg \
      | gpg --dearmor -o /usr/share/keyrings/cloud.google.gpg \
    && apt-get update \
    && apt-get install -y --no-install-recommends google-cloud-cli \
    && rm -rf /var/lib/apt/lists/*

# Vertex mounts the NVIDIA driver; graphics cap keeps EGL/nvdiffrast working.
ENV NVIDIA_DRIVER_CAPABILITIES=compute,utility,graphics

# Driver scripts live in the image (versioned); data comes from GCS at boot.
WORKDIR /opt
COPY track1_run_episodes.py track1_gcp_env.sh reprovision_layout.sh entrypoint.sh /opt/
RUN chmod +x /opt/entrypoint.sh /opt/reprovision_layout.sh
ENTRYPOINT ["/bin/bash", "/opt/entrypoint.sh"]
