<div align="center">

# 64K on a fanless M4

**2,123,366,400 pixels · 8.49 billion primary rays · one 1.08 GB lossless PNG · 28.2 s median**

[![GPU: Apple M4](https://img.shields.io/badge/GPU-Apple%20M4-111827.svg?logo=apple&logoColor=white)](#)
[![Frame: 2.12 Gpx](https://img.shields.io/badge/frame-2%2C123%2C366%2C400%20px-0ea5e9.svg)](#results)
[![Resident: <220 MB](https://img.shields.io/badge/peak%20RSS-219%20MB-2ea44f.svg)](#the-conservation-claim)
[![Energy: 34.0 Mrays/J](https://img.shields.io/badge/energy-34.0%20Mrays%2FJ-f59e0b.svg)](#energy)
[![Determinism: bit-exact](https://img.shields.io/badge/determinism-bit--exact-8b5cf6.svg)](#integrity)

</div>

![64K Mandelbulb, downscaled to 1920×1080](previews/overview_1920.jpg)

<sub>Downscaled from the 61,440 × 34,560 master. The full-resolution PNG is a release asset, not a repository file.</sub>

[![64K zoom demo — inline GIF (36 s); click for the 1080p60 MP4](previews/p3_64k_demo.gif)](previews/p3_64k_demo_1080p60.mp4)

<sub>36 s silent zoom/pan demo of the 64K still: inline GIF preview above (plays in the README); click it to open the 1080p60 H.264 MP4 (43.6 MB). Raw 472 MB screen recording: <a href="https://github.com/jjdiong0-ui/metal-rgb-public/releases/tag/raw-demo-20261221">raw-demo-20261221 release</a>. It is a viewer demo of the rendered image, not a real-time render capture.</sub>

---

## The claim

A 61,440 × 34,560 Mandelbulb — 2.12 gigapixels, 256× 4K — was rendered and encoded to a 1,079,185,868-byte lossless PNG in **28.2 s median** (27.89 s best) on a fanless MacBook Air M4.

The 8.49 GB RGBA frame is never allocated. It streams through a fixed **126 MB** working set while the PNG is written strip by strip. Peak process RSS was **219.2 MB**, 38.7× less than the frame it produced.

## The conservation claim

This is the part worth arguing about. Two budgets are held at once:

| Budget | Frame demands | What the renderer actually uses | Ratio |
|---|---:|---:|---:|
| Resident memory | 8.49 GB raw RGBA | 219.2 MB peak RSS | **38.7× less** |
| Working set | 8.49 GB | 125.8 MB streaming buffers | **67.5× less** |

A naive implementation allocates the frame, renders into it, then encodes. On a 24 GB machine that is the approach most likely to page — and the page file is the one resource you cannot stream around. Here the frame exists only as a stream of strips: render, hash, crop, compress, discard. The output is never fully materialised in host memory.

Measured control on the same 64K frame: the full-frame pipeline needed 6.78 GB peak RSS and 41.4 s wall for the same PNG bytes; streaming needed 219 MB and 28.0 s, with identical raw and PNG hashes.

The same discipline holds at 32K: 2.12 GB raw through a 59 MB working set, 124.7 MB peak RSS, 17.0× less than the frame.

## Energy

Three AC-powered 64K runs were each sampled with `powermetrics` at 200 ms, same configuration, separate session from the timing series:

| Metric | Run 1 | Run 2 | Run 3 | Median |
|---|---:|---:|---:|---:|
| GPU seconds | 28.337 | 27.527 | 28.104 | **28.104** |
| Mean GPU power | 8.826 W | 8.186 W | 9.604 W | **8.826 W** |
| GPU energy | 250.1 J | 225.3 J | 269.9 J | **250.1 J** |
| Primary-ray efficiency | 33.96 | 37.69 | 31.47 | **33.96 Mrays/J** |
| Samples used | 139 | 130 | 136 | |

At the median: **29.4 nJ per primary ray**, **117.8 J/Gpx**. The run-to-run spread is real — 225.3–269.9 J (−10%/+8% around the 250.1 J median) and 31.47–37.69 Mrays/J (−7%/+11% around the 33.96 Mrays/J median) — so the median and the range are quoted together. The power runs' GPU times (27.527–28.337 s; median 28.104 s) come from a separate session and are not part of the cold timing series (27.891, 28.198, 32.992 s; median 28.198 s): the two medians differ by 0.3%, and the widest individual difference is 2.4%.

A two-run battery cross-check measured 28.21 s / 8.600 W / 242.6 J / 35.03 Mrays/J. It is reported separately in the method and is **not** folded into the AC figure. The power number is a package-level estimate from `powermetrics`; it is meaningful for this machine and these runs, not for ranking across devices.

## Speed, for the record

Speed is the secondary claim here. The numbers are still exact:

| Frame | Config (maxIter / epsScale) | GPU | Mrays/s | Peak RSS |
|---|---|---:|---:|---:|
| 3,840 × 2,160 | 28 / 0.25 | 0.214 s | 155.0 | 33 MB |
| 30,720 × 17,280 | 28 / 0.25 | 7.817 s | 271.6 | 108 MB |
| 61,440 × 34,560 | 28 / 0.25 | **28.20 s** median | **301.2** | 219 MB |

`Mrays/s` counts **primary rays only**: `width × height × SSAA / GPU seconds`. Shadow, AO, and reflection steps are not counted. At SSAA 4 the 64K frame is 8,493,465,600 primary rays. The 4K and 32K rows come from the controlled-scaling pair; the 64K row is the cold series median. They share the config, not the run.

The 32K frame also has a lighter official configuration (maxIter 20, epsScale 0.35): 6.94 s GPU, 7.00 s wall, 305.9 Mrays/s, 306,392,801-byte PNG, 124.7 MB RSS. It is a separate configuration and is not comparable to the rows above.

Under sustained load the frame slows down, and the report says so:

| Point | GPU | Mrays/s |
|---|---:|---:|
| Cold 64K median | 28.20 s | ~301 |
| After 12 warmups (measured) | **35.24 s** | **241.0** |

That is −20% throughput and +25% wall time once the fanless chassis is heat-soaked. The 35.24 s figure is the sustained number; it is never mixed with the 27.89 / 28.20 s cold series. The other unfavourable numbers — the slow cold run, the −10%/+8% energy spread (and −7%/+11% efficiency spread), the full-frame memory cost, and the FP32 residual — are collected in [docs/hard-truths.md](docs/hard-truths.md).

This is an offline procedural renderer, not a game engine: one static frame, zero triangles, zero textures, zero BVH. It does not produce frames at interactive rates, and nothing here should be read as a real-time rendering claim.

## Accuracy

The GPU kernel is FP32; the reference is a line-by-line double-precision C translation of the same pipeline. Compared on the final 8-bit sRGB image:

| Frame | PSNR | SSIM | LDR-FLIP mean |
|---|---:|---:|---:|
| 320 × 180 | 40.99 dB | 0.9834 | 0.004699 |
| 1,920 × 1,080 | 41.51 dB | 0.9865 | 0.003593 |
| 3,840 × 2,160 | **41.66 dB** | **0.9932** | **0.002762** |

99% of RGB samples differ by at most 1; the residual is edge-concentrated geometry flips. Negative controls move the metrics: a one-bit seed flip gives 35.42 dB / FLIP 0.014088, and a 15% exposure change gives 28.88 dB / FLIP 0.181594. FLIP is NVIDIA `flip-evaluator` 1.7, LDR mode at 67 ppd, on the delivered 8-bit sRGB image; lower is better. A check that cannot fail is not a check.

## Integrity

The harness does not only hash the output. After the main pass it re-renders one mid-frame strip and compares SHA-256 against the strip produced during the run; then it flips a single bit of the seed and requires the hash to diverge.

| Check | 64K | 32K |
|---|---|---|
| Raw-frame SHA-256 | `4189f825…558a48` | `cfadb54f…c5151190` |
| PNG SHA-256 | `b295693d5a11b0242537f3bba76453d18fced3e323863c52098ac96aca71c324` | `3a29917f961530e379108e929ea869ef819567a8375590ad7b68f4f92a2cfc5c` |
| Strip re-render | PASS — bit-exact (`3c745ac2…`) | PASS — bit-exact (`aabd5c0f…`) |
| 1-bit seed flip | PASS — diverged (`f1bcc93e…`) | PASS — diverged (`6a16c818…`) |

All four committed timing logs (three cold runs and the one sustained run) record the same raw-frame SHA-256 and the same determinism / negative-control prefixes. Warmup, power, ablation, and scaling runs have summary data in the JSON, but their per-run logs are not committed, so no hash-identity claim is made for them.

## How it was measured

- **Host:** MacBook Air `Mac16,13`, Apple M4 (10-core GPU), 24 GB unified memory, fanless, macOS 27.3 `26C5047e`, Metal 4.
- **GPU time:** sum of `MTLCommandBuffer` GPU execution intervals across all strips.
- **PNG time:** cumulative consumer-queue time (hash + crops + streaming encode) on 8 worker threads.
- **Wall:** first strip dispatch to final PNG close; process startup and teardown excluded.
- **Peak RSS:** `getrusage(RUSAGE_SELF).ru_maxrss`, sampled before the PNG file is hashed.
- **Energy:** `powermetrics --samplers gpu_power,cpu_power -i 200`; integration window is the run's `timestamp_utc` plus `wall_s`; GPU energy = mean GPU power × GPU seconds.

The full method, including the statistical policy and every measurement boundary, is in [docs/method.md](docs/method.md). The committed logs in [data/logs](data/logs) cover the 64K cold/sustained timing series and the 32K official run; the scaling, power, ablation, fsync, and accuracy tables are summaries in `docs/method.md` and `data/run_*.json`, not per-run logs. The logs are verbatim except one marked redaction — the per-buffer split of the streaming ring — and no measured number was changed. If a number in this README and a number in a log disagree, the log wins.

## Artifacts

| Artifact | Size | Location |
|---|---:|---|
| 64K PNG (61,440 × 34,560) | 1,079,185,868 B | release asset |
| 32K PNG (30,720 × 17,280) | 306,392,801 B | release asset |
| 1080p preview | 499 KB | [previews/overview_1920.jpg](previews/overview_1920.jpg) |
| Native 1:1 crop (1024²) | 719 KB | [previews/detail_1to1_1024.jpg](previews/detail_1to1_1024.jpg) |
| p3 64K zoom demo (1080p60, silent) | 42 MB | [previews/p3_64k_demo_1080p60.mp4](previews/p3_64k_demo_1080p60.mp4) |
| Demo poster frame | 354 KB | [previews/p3_64k_demo_poster.jpg](previews/p3_64k_demo_poster.jpg) |
| Verbatim run logs | 5 files | [data/logs](data/logs) |
| Machine-readable results | 2 files | [data/run_64k.json](data/run_64k.json), [data/run_32k.json](data/run_32k.json) |
| SHA-256 manifest | — | [data/checksums.sha256](data/checksums.sha256) |

## What is not published

This repository publishes the **result and the evidence**, not the implementation. Withheld: renderer source, Metal kernels, distance estimator, sampling pattern, strip scheduler, buffer rotation, parallel PNG writer, scene data, and binary.

That boundary is deliberate: the logs are sufficient to audit every number, but not to rebuild the renderer. See [docs/withheld.md](docs/withheld.md). If you want to reproduce the renderer or discuss a port, open an issue.

## License

Text, previews, and data: [CC BY 4.0](LICENSE). The renderer and its source are not part of this repository.

<div align="center">

<sub>SECLAB · Kuala Lumpur · <a href="https://github.com/jjdiong0-ui">github.com/jjdiong0-ui</a></sub>

</div>
