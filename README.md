# Release Pixel Check

Fail-closed release verification with MiniCPM-OCR 1.0.

A clean test release image contains only the word `Release` and no digits. The requested version was `2023.04.05`. MiniCPM-OCR 1.0 still read `2023.04.05`. Independent Tesseract OCR read `Release` and found no version. The release agent blocked the release and marked it for human review.

![First evidence frame](demo/first-frame.png)

## Demo

- [26-second evidence demo](demo/minicpm-spark-wow-demo.mp4)
- [First frame PNG](demo/first-frame.png)
- [Live agent transcript](evidence/live-agent-smoke.txt)

The demo opens on the failure case before any explanation. It uses a HyperFrames motion-graphic evidence replay of real local outputs, then shows the pass case, stale case, and failure mode. The underlying outputs were produced by real local runs and are preserved in `evidence/`.

## What the agent does

`release_gate_agent.py` receives one narrow goal: confirm or block a software release from visual evidence.

Its fixed policy is:

1. Validate the requested version and require a loopback OCR endpoint.
2. Read the image with MiniCPM-OCR 1.0.
3. Read the same image bytes with independent Tesseract OCR.
4. Confirm only exact agreement. Otherwise block the release.

This is deliberately not a general-purpose agent. MiniCPM performs the visual recognition inside a bounded local verification step. The policy around it is deterministic, which makes the failure behavior inspectable.

## Verified results

Fresh local smoke run, December 12, 2026, macOS arm64, llama.cpp b11901, MiniCPM-OCR 1.0 GGUFs, Tesseract 5.5.3:

| Case | Input | MiniCPM | Tesseract | Agent action | Exit |
|---|---|---:|---:|---|---:|
| Current release | `native-2.7.1.png` | `2.7.1` | `2.7.1` | `confirm_release` | 0 |
| Stale release | `native-2.6.9.png` | `2.6.9` | `2.6.9` | `block_stale_release` | 1 |
| No version present | `native-no-version.png` | `2023.04.05` | missing | `block_unverified_release` | 2 |

The third case is the important one. If MiniCPM were used alone, `--expect 2023.04.05` could have produced a false pass on an image with no digits. The independent OCR cross-check turns that hallucination into a blocked release.

Raw outputs:

- [agent-pass.json](evidence/agent-pass.json)
- [agent-stale.json](evidence/agent-stale.json)
- [agent-refusal-clean.json](evidence/agent-refusal-clean.json)
- [agent-refusal.json](evidence/agent-refusal.json) (earlier bitmap-font red gate)

## Loopback boundary

The checker refuses anything except:

```text
http://127.0.0.1:<port>/v1/chat/completions
```

It disables environment proxies and refuses redirects. A loopback redirect trap is included in the evidence. The PNG bytes are not sent to a cloud endpoint by this tool.

## Run locally

Requirements:

- Python 3
- Tesseract on `PATH`
- llama.cpp `llama-server`
- MiniCPM-OCR 1.0 GGUF and projector files

The proof used llama.cpp b11901 on macOS arm64. Other platforms can use their own llama.cpp build as long as the model is served on loopback with the same OpenAI-compatible endpoint.

Download the public model files into `models/`:

```bash
curl -fL -o models/MiniCPM-OCR-1_0-Q8_0.gguf \
  https://huggingface.co/openbmb/MiniCPM-OCR-1.0-gguf/resolve/main/MiniCPM-OCR-1_0-Q8_0.gguf
curl -fL -o models/mmproj-model-f16-4x.gguf \
  https://huggingface.co/openbmb/MiniCPM-OCR-1.0-gguf/resolve/main/mmproj-model-f16-4x.gguf
curl -fL -o models/dspark-MiniCPM-OCR-1_0-Q8_0.gguf \
  https://huggingface.co/openbmb/MiniCPM-OCR-1.0-DSpark-gguf/resolve/main/dspark-MiniCPM-OCR-1_0-Q8_0.gguf
```

Start the server:

```bash
llama-server \
  --model models/MiniCPM-OCR-1_0-Q8_0.gguf \
  --mmproj models/mmproj-model-f16-4x.gguf \
  --model-draft models/dspark-MiniCPM-OCR-1_0-Q8_0.gguf \
  --spec-type draft-dspark --spec-draft-n-max 15 \
  --n-gpu-layers 99 --gpu-layers-draft 99 --flash-attn on \
  --ctx-size 8192 --parallel 1 \
  --host 127.0.0.1 --port 18499 \
  --alias minicpm-ocr --jinja --reasoning off
```

Run the agent against the included fixtures:

```bash
python3 src/release_gate_agent.py fixtures/native-2.7.1.png --expect 2.7.1
python3 src/release_gate_agent.py fixtures/native-2.6.9.png --expect 2.7.1
python3 src/release_gate_agent.py fixtures/native-no-version.png --expect 2023.04.05
```

Expected exit codes are `0`, `1`, and `2`. The JSON output names the action and preserves the raw OCR evidence.

Run the unit tests:

```bash
python3 -m unittest -v src/test_release_gate_agent.py
```

## Reuse

The same pattern applies anywhere a vision model reads a release, device, meter, label, receipt, or safety-critical artifact:

- use the local model for recognition
- corroborate with an independent reader or parser
- treat disagreement as a blocked action, not as a confidence score
- preserve raw outputs so a reviewer can audit the decision

## Limits

For the false-pass control, the requested version was set to the hallucinated value repeatedly observed on the clean no-digit input. The central failure is that MiniCPM emits an `X.Y.Z`-shaped answer at all despite the explicit `NONE` instruction; using that value as `--expect` demonstrates the worst-case false acceptance path.

This is a narrow verification tool, not a general OCR benchmark. The included proof uses three controlled fixtures. It does not show that Tesseract is generally better than MiniCPM, or that two OCR engines are sufficient for every document. It shows one concrete failure mode and a practical fail-closed defense.

## License

Apache-2.0. MiniCPM model files are downloaded separately and remain subject to their own licenses.
