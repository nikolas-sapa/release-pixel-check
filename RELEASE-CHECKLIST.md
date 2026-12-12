# Release checklist — MiniCPM Spark S2

Status: locally packaged, not published, not submitted.

## Verified locally

- Live MiniCPM-OCR 1.0 smoke run passed the canonical three cases on December 12, 2026:
  - current label: exit 0, `confirm_release`
  - stale label: exit 1, `block_stale_release`
  - clean no-digit label: MiniCPM hallucinated the requested `2023.04.05`; exit 2, `block_unverified_release`
- Unit tests: 4/4 pass in the source tree and in an extracted copy of the public ZIP.
- Negative control: a non-loopback URL exits 2 and is wrapped as `block_unverified_release`.
- Public ZIP CRC validation: passed, 27 entries.
- Public ZIP SHA-256 is recorded in `ZIP-SHA256.txt` beside the ZIP after packaging; do not embed the hash inside the zipped copy of this checklist.
- Demo: `demo/minicpm-spark-wow-demo.mp4`, 1920x1080, 26.0 seconds.
- Sensitive scan: no user paths, credentials, tokens, or API keys found in the public ZIP payload. The word `token` appears only in normal OCR/model log context.

## User decisions before publication

1. License: Apache-2.0 is prepared. Confirm or choose another license.
2. Track: recommended **On-Device Agent Challenge**. Fallback is **Open Build** if the form or rules demand a broader agent loop.
3. Repository name: proposed `release-pixel-check`.
4. Public disclosure: confirm the fixtures, source, evidence, and demo may be public.
5. Individual vs team entry.
6. Prize logistics: no public country exclusion was found, but hardware shipping to Greece is not explicitly confirmed. This does not block submission; it is a risk to acknowledge.

## Publication sequence after approval

1. Create public GitHub repo `release-pixel-check` under Nikolas's account.
2. Publish the contents of `release-pixel-check-public.zip` or the prepared `spark-submission/` tree, not the large local model/binary runtime directories.
3. Confirm these signed out:
   - README renders
   - `demo/first-frame.png` visible
   - `demo/minicpm-spark-wow-demo.mp4` downloadable/viewable
   - `evidence/live-agent-smoke.txt` visible
   - no private paths or credentials visible
4. Add the public links to the marked `TBD` lines in `FORM-COPY.md`.
5. Fill the Google form while logged in: https://forms.gle/7AE8LrVEthPyRcQq5
6. Save a screenshot/PDF of the submission confirmation.
7. Update the hackathon execution queue with the submission time and receipt.

## Deadline posture

Official page says Phase 1 runs November 2 to December 13, 2026, but no exact hour or timezone is published. Treat the conservative Athens cutoff as December 13, 18:00. Submit today if possible.

## Important honesty boundary

The demo video is an evidence replay assembled from captured outputs plus the generated motion-graphic replay. It is not represented as a live screen recording. The underlying agent outputs are real local runs and raw JSON/transcripts are included.
