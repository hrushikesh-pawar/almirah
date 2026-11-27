# 3. Compress and re-encode every photo on upload

Date: 2026-11-27
Status: accepted

## Context
Phone photos are 3–6 MB and carry EXIF metadata, often including GPS coordinates of the user's
home. Free storage tiers are small, and a public app must not leak where users live.

## Decision
On upload, Pillow opens the image (rejecting anything that is not a real image), applies the EXIF
orientation, resizes so the longest side is at most 1000 px, and re-encodes it as WebP (quality 80)
under a random UUID file name. The original file is never stored.

## Options considered
- **Store originals**: simple, but ~50× the storage, slow on mobile data, and leaks GPS metadata.
- **Resize in the browser**: saves upload bandwidth, but the server must still validate and strip
  metadata — the server cannot trust the client.
- **Re-encode on the server**: chosen; one place enforces size, format and privacy.

## Consequences
- About 50–120 KB per photo, so a free tier holds thousands of items.
- Re-encoding drops all metadata, including GPS.
- UUID names mean file names reveal nothing about the user or item.
- Upload limit of 10 MB to stop oversized files before decoding.
