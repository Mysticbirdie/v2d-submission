# Third-Party Notices

All third-party components are consumed at run time (fetched by the
operator/evaluator) — no third-party code, weights, or checkpoints are
redistributed by this repository.

| Component | License | Notes |
|---|---|---|
| NVIDIA V2D submission kit + reconstruction stack | Apache-2.0 code / CC-BY-4.0 docs | challenge-provided |
| CARI4D weights (`nvidia/cari4d_commercial`) | per HF model card | gated; access approved 2026-10-12; pinned by revision+hash at fetch |
| SAM-3D-body (`facebook/sam-3d-body-dinov3`) | SAM License (custom) | gated; access approved 2026-10-12; license text preserved at fetch; publication acknowledgment as required |
| SAM-3D-Objects (optional mesh path) | SAM License (custom) | gated; custom terms cover code+weights+docs |
| SAM2 | Apache-2.0 | pin LICENSE + revision at download |
| Grounding-DINO | Apache-2.0 | pin revision; audit transitive assets |
| MHR (`mhr_model.pt`) | Apache-2.0 MHR release | sha256-pinned; NOT the SAM-3D bundled copy |

Kit `venv` dependencies: Apache/MIT/BSD per manifest audit; SPDX
inventory generated at pack time.
