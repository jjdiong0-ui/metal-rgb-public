# Data

| File | What it is |
|---|---|
| `logs/monster_64k_b1.log` | Verbatim log, 64K cold run 1 — 27.89 s GPU, 28.03 s wall. The best figure. |
| `logs/monster_64k_b2.log` | Verbatim log, 64K cold run 2 — 28.20 s GPU. The median. |
| `logs/monster_64k_b3.log` | Verbatim log, 64K cold run 3 — 32.99 s GPU. The slow tail of the series. |
| `logs/monster_64k_sustained.log` | Verbatim log after 12 warmups — 35.24 s GPU. The sustained figure. |
| `logs/monster_32k_clean.log` | Verbatim log, 32K official configuration — 6.94 s GPU. |
| `run_64k.json` | Machine-readable 64K series, power run, and accuracy summary. |
| `run_32k.json` | Machine-readable 32K run. |
| `checksums.sha256` | SHA-256 for every tracked file except the manifest itself (previews, logs, JSON, docs, workflow, license). |

If a JSON file and a log disagree, the log wins. No measured value in a log
was edited, rounded, or removed; one implementation token is marked as
redacted (see below).

## Verifying checksums

From the repository root:

```bash
shasum -a 256 -c data/checksums.sha256        # macOS
sha256sum --strict -c data/checksums.sha256   # Linux
```

The two full-resolution PNGs are release assets, not committed to the
repository. Compare them against the hashes printed here:

```bash
shasum -a 256 mandelbulb_64k_61440x34560.png
# b295693d5a11b0242537f3bba76453d18fced3e323863c52098ac96aca71c324

shasum -a 256 mandelbulb_32k_30720x17280.png
# 3a29917f961530e379108e929ea869ef819567a8375590ad7b68f4f92a2cfc5c
```

## Two kinds of hash

- **Raw-frame SHA-256** is computed incrementally over the RGBA stream as it is
  rendered. It is not the PNG hash. 64K: `4189f825…558a48`. 32K: `cfadb54f…c5151190`.
- **PNG SHA-256** is the hash of the encoded file on disk.

The log prints the raw-frame hash and the strip-level determinism prefixes.
`checksums.sha256` covers the files that are actually published.

## Redaction

The logs contain no absolute paths, no host name, and no user name. The banner
line carries the project tag only. One implementation token — the per-buffer
split of the streaming ring — is replaced with `[buffer split redacted]`; the
ring total and every measured value are unchanged.
