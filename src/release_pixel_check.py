#!/usr/bin/env python3
"""Release Pixel Check — LOCAL PROOF.

Reads one PNG of a release/version label, sends it as a data URL ONLY to a
local loopback llama-server (MiniCPM-OCR 1.0) via /v1/chat/completions, and
independently corroborates it with local `tesseract stdin stdout --psm 7`
on the SAME PNG bytes. A version is reported only when each OCR yields
exactly one identical version token.

Exit codes:
  0  both OCRs agree on exactly one version and it equals --expect
  1  both OCRs agree on exactly one version, but it differs from --expect
  2  expected not strict X.Y.Z, bad URL, bad image, transport failure,
     either OCR missing/ambiguous, or OCR disagreement

Security: --url must fullmatch http://127.0.0.1:<port>/v1/chat/completions;
urllib opener is built with no proxy handlers and redirect following
disabled, so the PNG cannot leave loopback. No cloud, no fallbacks.
"""

import argparse
import base64
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request

# Bounded: a candidate cannot be a prefix/substring of a longer dot-number
# sequence (e.g. "1.2.3" inside "1.2.3.4" does not count).
VERSION_RE = re.compile(r"(?<![\d.])(\d{1,4}\.\d{1,4}\.\d{1,4})(?![\d.])")
EXPECTED_RE = re.compile(r"\d{1,4}\.\d{1,4}\.\d{1,4}", re.ASCII)
URL_RE = re.compile(r"http://127\.0\.0\.1:(\d{1,5})/v1/chat/completions", re.ASCII)
DEFAULT_URL = "http://127.0.0.1:18499/v1/chat/completions"

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

PROMPT = (
    "This image shows a software release/version label. "
    "Read the text and report ONLY the version number in X.Y.Z format. "
    "If there is no version in X.Y.Z format, answer NONE. "
    "Answer with the version digits and dots only, no other words."
)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_OPENER = urllib.request.build_opener(
    urllib.request.ProxyHandler({}),  # no proxies, not even env vars
    _NoRedirect(),                   # refuse all redirects
)


def fail(code, reason, observed=None, expected=None, engines=None):
    print(json.dumps({
        "result": "fail",
        "reason": reason,
        "observed": observed,
        "expected": expected,
        "engines": engines or {},
    }))
    return code


def single_version(text):
    """Return the version iff exactly one distinct bounded X.Y.Z token exists."""
    if not isinstance(text, str):
        return None, "non-string"
    found = sorted(set(VERSION_RE.findall(text)))
    if len(found) == 0:
        return None, "missing"
    if len(found) > 1:
        return found, "ambiguous"
    return found[0], "ok"


def ocr_minicpm(png_bytes, url, model, timeout):
    data_url = "data:image/png;base64," + base64.b64encode(png_bytes).decode("ascii")
    payload = {
        "model": model,
        "messages": [{
            "role": "user",
            "content": [
                {"type": "image_url", "image_url": {"url": data_url}},
                {"type": "text", "text": PROMPT},
            ],
        }],
        "temperature": 0.0,
        "max_tokens": 32,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with _OPENER.open(req, timeout=timeout) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    text = body["choices"][0]["message"]["content"]
    if not isinstance(text, str):
        raise TypeError("MiniCPM response content must be text")
    return text


def ocr_tesseract(png_bytes, timeout):
    r = subprocess.run(
        ["tesseract", "stdin", "stdout", "--psm", "7"],
        input=png_bytes,
        capture_output=True,
        timeout=timeout,
    )
    if r.returncode != 0:
        raise RuntimeError(
            "tesseract exit %d: %s" % (r.returncode, r.stderr[:200]))
    return r.stdout.decode("utf-8", errors="replace")


def main():
    ap = argparse.ArgumentParser(description="Release Pixel Check (LOCAL PROOF)")
    ap.add_argument("image", help="path to PNG release/version label")
    ap.add_argument("--expect", required=True, help="expected version, strict ASCII X.Y.Z")
    ap.add_argument("--url", default=DEFAULT_URL,
                    help="must be http://127.0.0.1:<port>/v1/chat/completions")
    ap.add_argument("--model", default="minicpm-ocr")
    ap.add_argument("--timeout", type=float, default=120.0)
    args = ap.parse_args()

    expected = args.expect
    if not EXPECTED_RE.fullmatch(expected):
        return fail(2, "expected version is not strict X.Y.Z", expected=expected)

    m = URL_RE.fullmatch(args.url)
    if not m or not (1 <= int(m.group(1)) <= 65535):
        return fail(2, "url must be http://127.0.0.1:<port>/v1/chat/completions",
                    expected=expected)

    try:
        with open(args.image, "rb") as f:
            png_bytes = f.read()
    except OSError as e:
        return fail(2, f"cannot read image: {e}", expected=expected)

    if len(png_bytes) < 64 or not png_bytes.startswith(PNG_MAGIC):
        return fail(2, "input is not a PNG file", expected=expected)

    engines = {}

    # MiniCPM stays necessary: transport failure here fails the whole check.
    try:
        mcpm_text = ocr_minicpm(png_bytes, args.url, args.model, args.timeout)
    except (urllib.error.URLError, OSError, ValueError, KeyError, IndexError,
            TypeError) as e:
        return fail(2, f"minicpm service unreachable or bad response: {e}",
                    expected=expected, engines=engines)
    engines["minicpm_raw"] = mcpm_text.strip()[:200]
    mcpm_v, mcpm_status = single_version(mcpm_text)
    engines["minicpm"] = mcpm_v if mcpm_status == "ok" else mcpm_status

    try:
        tess_text = ocr_tesseract(png_bytes, min(args.timeout, 60))
    except (OSError, subprocess.SubprocessError, RuntimeError) as e:
        return fail(2, f"tesseract failed: {e}", expected=expected,
                    engines=engines)
    engines["tesseract_raw"] = tess_text.strip()[:200]
    tess_v, tess_status = single_version(tess_text)
    engines["tesseract"] = tess_v if tess_status == "ok" else tess_status

    if mcpm_status != "ok":
        return fail(2, f"minicpm: {mcpm_status}", observed=mcpm_v,
                    expected=expected, engines=engines)
    if tess_status != "ok":
        return fail(2, f"tesseract: {tess_status}", observed=tess_v,
                    expected=expected, engines=engines)
    if mcpm_v != tess_v:
        return fail(2, "ocr disagreement", observed=None, expected=expected,
                    engines=engines)

    observed = mcpm_v
    if observed == expected:
        print(json.dumps({
            "result": "pass",
            "reason": "both OCRs agree; observed version matches expected",
            "observed": observed,
            "expected": expected,
            "engines": engines,
        }))
        return 0
    return fail(1, "version mismatch (verified by both OCRs)",
                observed=observed, expected=expected, engines=engines)


if __name__ == "__main__":
    sys.exit(main())
