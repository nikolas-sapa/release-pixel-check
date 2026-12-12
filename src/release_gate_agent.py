#!/usr/bin/env python3
"""Single-purpose release verification agent using the local OCR gate."""

import argparse
import json
import os
import subprocess
import sys


def parse_payload(stdout):
    for line in reversed(stdout.splitlines()):
        try:
            value = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            return value
    return {}


def classify(exit_code, payload):
    if exit_code == 0 and payload.get("result") == "pass":
        return {
            "decision": "allow",
            "action": "confirm_release",
            "human_review_required": False,
            "decision_reason": "both local OCR engines agree with the expected version",
        }
    if exit_code == 1:
        return {
            "decision": "deny",
            "action": "block_stale_release",
            "human_review_required": False,
            "decision_reason": "both local OCR engines verified a different version",
        }
    return {
        "decision": "deny",
        "action": "block_unverified_release",
        "human_review_required": True,
        "decision_reason": "the release could not be verified safely",
    }


def main():
    ap = argparse.ArgumentParser(description="Release Gate Agent")
    ap.add_argument("image", help="path to PNG release/version label")
    ap.add_argument("--expect", required=True, help="expected version, strict ASCII X.Y.Z")
    ap.add_argument("--url", default="http://127.0.0.1:18499/v1/chat/completions")
    ap.add_argument("--model", default="minicpm-ocr")
    ap.add_argument("--timeout", type=float, default=120.0)
    ap.add_argument("--python", default=sys.executable)
    args = ap.parse_args()

    checker = os.path.join(os.path.dirname(os.path.abspath(__file__)), "release_pixel_check.py")
    cmd = [
        args.python,
        checker,
        args.image,
        "--expect", args.expect,
        "--url", args.url,
        "--model", args.model,
        "--timeout", str(args.timeout),
    ]
    try:
        run = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=args.timeout + 15,
        )
    except (OSError, subprocess.SubprocessError) as e:
        payload = {"result": "fail", "reason": f"checker invocation failed: {e}", "engines": {}}
        exit_code = 2
    else:
        payload = parse_payload(run.stdout)
        exit_code = run.returncode

    decision = classify(exit_code, payload)
    out = {
        "agent": "release-gate-agent",
        "goal": "confirm or block a software release from local visual evidence",
        "plan": [
            "validate the requested release version and loopback OCR endpoint",
            "read the image with MiniCPM-OCR 1.0",
            "corroborate the same bytes with independent Tesseract OCR",
            "confirm only exact agreement; otherwise block the release",
        ],
        "local_model_role": "MiniCPM-OCR 1.0 performs the primary visual recognition inside a loopback-only verification step",
        "exit_code": exit_code,
        "evidence": payload,
        **decision,
    }
    print(json.dumps(out, ensure_ascii=False))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
