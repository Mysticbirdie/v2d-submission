#!/usr/bin/env python3
"""Track-1 deterministic SAM2 auto-prompts.

Replaces the interactive v2d.sam2.lib.annotate web UI with a deterministic
GroundingDINO pass: episodes_metadata.object_prompt -> box -> Sam2Prompts
JSON at frame_index 0 (human=object_id 0, object=object_id 1, per runbook).

Every episode emits an audit receipt (prompt text, all candidates, chosen
confidence, fallback flag) — prompt provenance stays inspectable.

Usage on vast host:
    python /root/track1_autoprompt.py --model_dir /root/v2d_weights/grounding_dino

--docker shells each detection to the kit's
v2d.grounding_dino.docker.run_image_to_object_bboxes wrapper instead of
importing the host lib — for hosts without a GroundingDINO source build
(no nvcc). Requires the gdino docker image + weights in --model_dir.
"""
import argparse
import json
import os
import subprocess
import sys

EP_ROOT = os.environ.get(
    "TRACK1_DATA", "/root/v2d_data/video_to_data_challenge/track_1")
VIDEOS = os.path.join(EP_ROOT, "videos/chunk-000/observation.images.exo_camera")
META = os.path.join(EP_ROOT, "meta/episodes_metadata.jsonl")
OUT = os.environ.get("TRACK1_IN", "/root/track1_in")


def extract_frame(video_path: str, out_path: str, frame_idx: int = 0) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-y", "-noautorotate", "-i", video_path,
         "-vf", f"select=eq(n\\,{frame_idx})", "-frames:v", "1", out_path],
        check=True, capture_output=True,
    )


def prompts_json(human_box: dict, obj_box: dict) -> dict:
    def p(oid, box):
        return {"frame_index": 0, "object_id": oid, "points": None,
                "point_labels": None, "box": box, "mask_path": None}
    return {"prompts": [p(0, human_box), p(1, obj_box)]}


def _docker_detect(image_path: str, out_json: str, prompt: str,
                   model_dir: str):
    subprocess.run(
        [sys.executable, "-m",
         "v2d.grounding_dino.docker.run_image_to_object_bboxes",
         "--image_path", image_path, "--output_path", out_json,
         "--prompt", prompt, "--model_dir", model_dir],
        check=True)
    if not os.path.exists(out_json):
        return []
    with open(out_json) as f:
        return json.load(f)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model_dir", required=True)
    ap.add_argument("--frame_index", type=int, default=0)
    ap.add_argument("--episodes", default=None, help="comma list; default all")
    ap.add_argument("--person_prompt", default="person")
    ap.add_argument("--docker", action="store_true",
                    help="run detections via the gdino docker wrapper")
    args = ap.parse_args()

    if args.docker:
        image_to_bboxes = _docker_detect
    else:
        from v2d.grounding_dino.lib.image_to_object_bboxes import image_to_bboxes

    meta = [json.loads(l) for l in open(META)]
    if args.episodes:
        want = {int(x) for x in args.episodes.split(",")}
        meta = [m for m in meta if m["episode_index"] in want]

    os.makedirs(f"{OUT}/detect", exist_ok=True)
    audit = []
    fails = 0
    for m in meta:
        ep = m["episode_index"]
        tag = f"ep{ep:06d}"
        video = f"{VIDEOS}/episode_{ep:06d}.mp4"
        frame = f"{OUT}/{tag}_f{args.frame_index}.png"

        rec = {"episode_index": ep, "object": m.get("object"),
               "object_prompt": m.get("object_prompt"),
               "frame_index": args.frame_index}

        try:
            extract_frame(video, frame, args.frame_index)
            human = image_to_bboxes(frame, f"{OUT}/detect/{tag}_human.json",
                                    args.person_prompt, args.model_dir)
            obj_prompt = (m.get("object_prompt") or "").strip().rstrip(".")
            det = image_to_bboxes(frame, f"{OUT}/detect/{tag}_obj.json",
                                  obj_prompt, args.model_dir)
            fallback = None
            if not det and m.get("object"):
                alt = m["object"].replace("_", " ")
                det = image_to_bboxes(frame, f"{OUT}/detect/{tag}_obj_alt.json",
                                      alt, args.model_dir)
                fallback = f"object_name:{alt}"
        except Exception as e:
            rec["status"] = "ERROR"
            rec["error"] = f"{type(e).__name__}: {e}"
            fails += 1
            audit.append(rec)
            print(f"[{tag}] ERROR {rec['error']}")
            continue

        rec["fallback"] = fallback
        rec["human_candidates"] = len(human)
        rec["obj_candidates"] = len(det)

        if not human or not det:
            rec["status"] = "FAIL"
            fails += 1
            audit.append(rec)
            print(f"[{tag}] FAIL human={len(human)} obj={len(det)}")
            continue

        rec["human_conf"] = human[0]["confidence"]
        rec["obj_conf"] = det[0]["confidence"]
        rec["status"] = "ok"
        with open(f"{OUT}/{tag}_prompts.json", "w") as f:
            json.dump(prompts_json(human[0]["box"], det[0]["box"]), f, indent=2)
        audit.append(rec)
        print(f"[{tag}] ok human={rec['human_conf']} obj={rec['obj_conf']}"
              + (f" (fallback {fallback})" if fallback else ""))

    with open(f"{OUT}/autoprompt_audit.json", "w") as f:
        json.dump(audit, f, indent=2)
    print(f"done: {len(audit) - fails}/{len(audit)} episodes prompted, "
          f"{fails} failed -> {OUT}/autoprompt_audit.json")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
