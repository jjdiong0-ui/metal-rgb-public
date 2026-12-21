# Method

This document defines what the numbers mean, what they do not mean, and where the
measurement boundaries are. If a number here and a number in a log disagree, the
log wins.

## Host

| Item | Value |
|---|---|
| Machine | MacBook Air `Mac16,13` |
| SoC | Apple M4 |
| CPU | 10 cores: 4 performance + 6 efficiency |
| GPU | 10 cores, integrated, Metal 4 |
| Memory | 24 GB unified (`25,769,803,776` bytes) |
| Cooling | Fanless |
| Storage | Internal NVMe, APFS |
| Discrete GPU | None |
| OS | macOS 27.3, build `26C5047e` |

CPU and GPU share the same physical memory. There is no PCIe transfer and no
separate VRAM budget. That is why resident memory, not bandwidth alone, is the
interesting constraint.

## Configurations

| Name | Frame | Band | maxIter | epsScale | SSAA | PNG threads |
|---|---|---:|---:|---:|---:|---:|
| 4K / 32K / 64K scaling | 3840×2160 … 61440×34560 | divides height (240 for 4K–32K, 256 for 64K) | 28 | 0.25 | 4 | 8 |
| 32K official | 30720×17280 | 240 | 20 | 0.35 | 4 | 8 |

`band` is the strip height in pixels and is chosen per frame so it divides the
frame height: the 64K scaling row uses 256, while the 4K–32K rows use 240 (2160,
4320, 8640, and 17280 are divisible by 240). The other settings are identical.

`SSAA 4` is a 2×2 rotated-grid pattern, so each pixel traces four primary rays.

## Timing definitions

| Field | Definition |
|---|---|
| **GPU render** | Sum of `MTLCommandBuffer.gpuEndTime − gpuStartTime` over all strips. |
| **PNG encode** | Cumulative time in the consumer queue: SHA-256 update, crop extraction, and streaming PNG encode, across 8 worker threads. It overlaps GPU rendering. |
| **End-to-end wall** | Time from the first strip dispatch to the final PNG close. Process startup and teardown are excluded. |
| **Peak RSS** | `getrusage(RUSAGE_SELF).ru_maxrss`, sampled before the PNG file is hashed. |
| **Mrays/s** | `width × height × SSAA / GPU seconds`. Primary rays only; shadow, AO, and reflection steps are excluded. |
| **Raw/RSS** | Raw frame bytes divided by peak RSS. The conservation ratio. |

The metadata also stores `peak_rss_after_png_sha_mb` (~1.23 GB at 64K). That
figure is measured after the process loads the 1.08 GB PNG to hash it; it is not
the render residency and is not used in any claim here.

## Statistical policy

The 64K timing series has three cold runs and one sustained measurement:

| Figure | Definition | Value |
|---|---|---:|
| best | minimum of the three cold runs | 27.89 s |
| median | median of the three cold runs | 28.20 s |
| sustained | one measurement after 12 warmups | 35.24 s |

These are three separate figures and are never combined. The sustained run is
not part of the median. The power series (three runs, r1–r3) is a separate
session and is not part of the timing series either.

No median is quoted for a sample smaller than three unless the count is stated
next to it. The battery cross-check has n=2 and is labelled as such.

## Energy method

`powermetrics --samplers gpu_power,cpu_power -i 200` starts about one second
before the benchmark. The integration window is the benchmark metadata
`timestamp_utc` plus `wall_s`; post-run samples are excluded by timestamp.

GPU energy = mean GPU power over the window × GPU seconds. A wall-energy
variant (mean power × wall seconds) is also stored.

| Figure | r1 | r2 | r3 | Median |
|---|---:|---:|---:|---:|
| Power source | AC | AC | AC | |
| Battery | 12% charging | 42% charging | 42% charging | |
| `lowpowermode` | 0 | 0 | 0 | |
| Load1 before | 2.35 | 1.56 | 1.18 | |
| GPU seconds | 28.337 | 27.527 | 28.104 | **28.104** |
| Wall seconds | 28.766 | 27.659 | 28.235 | **28.235** |
| Mean GPU power | 8.826 W | 8.186 W | 9.604 W | **8.826 W** |
| Median GPU power | 9.235 W | 8.219 W | 9.723 W | **9.235 W** |
| GPU energy | 250.1 J | 225.3 J | 269.9 J | **250.1 J** |
| Wall energy | 253.9 J | 226.4 J | 271.2 J | **253.9 J** |
| Primary rays | 8,493,465,600 | same | same | |
| Efficiency | 33.96 | 37.69 | 31.47 | **33.96 Mrays/J** |
| Samples used | 139 | 130 | 136 | |

r1 ran 03:56 +08; r2/r3 ran 20:05 +08 after the charger was connected. The
single-run spread is −10%/+8% around the median for GPU energy (225.3–269.9 J)
and −7%/+11% for efficiency (31.47–37.69 Mrays/J), so the median is always
quoted with the range. The power runs' GPU times (27.527–28.337 s; median
28.104 s) are a separate session from the cold timing series (27.891, 28.198,
32.992 s; median 28.198 s): the medians differ by 0.3%, and the widest
individual difference is 2.4%.

### Battery cross-check (not the AC series)

Run 2026-12-16 05:20 +08 after a reboot, charger disconnected. Battery 42% →
41%, discharging, `lowpowermode 0`. Two runs, same configuration.

| Run | GPU s | wall s | Mrays/s | mean W | J | Mrays/J | samples |
|---|---:|---:|---:|---:|---:|---:|---:|
| `p3_64k_batt_1` | 28.132 | 28.265 | 301.9 | 8.406 | 236.5 | 35.92 | 135/151 |
| `p3_64k_batt_2` | 28.287 | 28.390 | 300.3 | 8.795 | 248.8 | 34.14 | 135/151 |
| median (n=2) | 28.210 | 28.328 | 301.1 | 8.600 | 242.6 | 35.03 | |

GPU time is within 1% of the AC quiet-window runs. The apparent efficiency
difference (35.0 vs 34.0 Mrays/J) is within the spread of two runs plus a
package-level power estimate; it is **not** evidence that battery is more
efficient. These runs are excluded from the AC headline.

### Power caveats

- `powermetrics` reports a **package-level estimate** of GPU power, not a
  rail-level measurement. It is not comparable across devices or SoCs.
- The AC power series has three runs. The median is reported with the range;
  a single run is not treated as an error-bar-free number.
- A 28 s render is too short to characterise sustained power. The sustained
  timing run has no power measurement; do not multiply one by the other.
- CPU power is recorded for context only and is not part of the Mrays/J
  numerator.

## Controlled scaling

Same parameters at every size except band height, which is chosen to divide
the frame height (240 for 4K–32K, 256 for 64K; maxIter 28, epsScale 0.25,
SSAA 4, 8 threads). Two runs per size; the table shows the first.

| Frame | Pixels | GPU | Mrays/s | Peak RSS |
|---|---:|---:|---:|---:|
| 3840 × 2160 | 8.3 MP | 0.214 s | 155.0 | 33 MB |
| 7680 × 4320 | 33.2 MP | 0.655 s | 202.6 | 43 MB |
| 15360 × 8640 | 132.7 MP | 2.191 s | 242.3 | 65 MB |
| 30720 × 17280 | 530.8 MP | 7.817 s | 271.6 | 108 MB |
| 61440 × 34560 | 2,123.4 MP | 28.369 s | 299.4 | 191 MB |

4K → 64K is 256× the pixels for 132× the GPU time. Throughput rises from ~155
to ~299 Mrays/s. This is measured throughput at each size, not a claim of linear
scaling: short frames re-ramp GPU clocks, and per-band pipeline overhead is
relatively larger.

The 64K row here is one run from the controlled-scaling series, not part of the
cold timing series median (28.198 s GPU / 219.2 MB peak RSS). Its peak RSS
(191 MB) is lower than the 219.2 MB headline-series RSS even though the stated
config is the same; the repository has no per-run scaling logs that explain the
difference, so both figures are reported separately and are not averaged together.

The 32K official configuration is lighter (maxIter 20, epsScale 0.35) and runs
in 6.94 s GPU / 7.00 s wall / 305.9 Mrays/s with 124.7 MB peak RSS. It is not
comparable to the rows above and is reported separately.

## Streaming vs full-frame ablation

The conservation claim is tested directly, not inferred. Same scene, same raw
output, two pipelines.

### 32K

| Variant | GPU | Wall | Peak RSS | Raw/RSS | Raw SHA |
|---|---:|---:|---:|---:|---|
| stream, 8 threads | 7.886 s | 7.948 s | 107.6 MB | 19.7× | `cfadb54f…` |
| full-frame, 8 threads | 7.827 s | 10.018 s | 2104 MB | 1.0× | `cfadb54f…` |
| stream, 1 thread | 7.901 s | 8.483 s | 104.5 MB | 20.3× | `cfadb54f…` |
| stream, fsync | 7.885 s | 7.971 s | 107.8 MB | 19.7× | `cfadb54f…` |

### 64K

| Variant | GPU | Wall | Encode | Tail | Peak RSS | Raw/RSS |
|---|---:|---:|---:|---:|---:|---:|
| stream, 8 threads | 27.891 s | 28.03 s | hidden | ~0.1 s | 219.2 MB | 38.7× |
| full-frame, 8 threads | 28.253 s | 41.417 s | 7.667 s serial | 13.164 s | 6776.6 MB | 1.25× |

Both 64K variants produce the same raw SHA (`4189f825…`) and the same PNG SHA
(`b295693d…`), with determinism and negative control PASS. The full-frame
buffer is 8.49 GB; peak RSS was 6.78 GB, 1.25× less than the raw frame and
31× the streaming run's RSS. GPU time is within 1.3%; wall time is +48%
because the PNG encode can no longer hide behind the GPU.

Readings:

1. Streaming and full-frame produce the same raw SHA at 32K and 64K. The
   memory mechanism does not change the image.
2. GPU time is the same (32K: 7.886 vs 7.827 s; 64K: 27.891 vs 28.253 s). The
   pipeline change does not change compute; it changes residency by 20× at
   32K and ~31× at 64K.
3. PNG threading moves wall time, not GPU time: 1T vs 8T is 8.483 vs 7.948 s
   wall, with the same 7.9 s GPU.
4. `fsync` added 15.2 ms at 32K and 12.6 ms at 64K in the warm-cache ablations.
   A later cold-cache control ran `/usr/sbin/purge` before each of three 32K
   `--fsync` renders: close cost 13.656 / 13.917 / 20.548 ms,
   **median 13.917 ms, range 13.7–20.5 ms**, with the canonical raw/PNG hashes
   and det/neg PASS in all three. The close cost is of the same order warm or
   cold. These are single-machine file-close observations, not NAND endurance
   bounds or cross-device comparisons. No J/byte claim is made.

## Accuracy method

The reference is a line-by-line double-precision C translation of the Metal
kernel: same
camera, 2×2 RGSS offsets, distance-estimator loop, normal/shadow/AO/reflection,
floor, sky and star field, ACES tonemap, sRGB, vignette, and 8-bit
quantization. All reference math is `double`; the GPU kernel is `float`.

Comparison is on the final 8-bit sRGB image, which is what the renderer writes.
PSNR is over all RGB samples. SSIM is on luminance with a **7×7 uniform
window**, C1 = (0.01·255)², C2 = (0.03·255)², global mean. This is stated
because it is not scikit-image's default Gaussian SSIM.

| Frame | Primary rays | PSNR | SSIM | Mean abs | p99 | p99.9 | Max | Pixels > 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 320 × 180 | 0.23 M | 40.99 dB | 0.9834 | 0.115 | 1 | 31 | 145 | 0.339% |
| 1920 × 1080 | 8.29 M | 41.51 dB | 0.9865 | 0.100 | 1 | 27 | 189 | 0.291% |
| 3840 × 2160 | 33.18 M | 41.66 dB | 0.9932 | 0.088 | 1 | 22 | 214 | 0.251% |

Negative controls:

| CPU reference | PSNR vs GPU | SSIM |
|---|---:|---:|
| seed 1 instead of 0 | 35.42 dB | 0.9763 |
| exposure 1.00 instead of 1.18 | 28.88 dB | 0.9759 |

The metric is sensitive to a 5e-5 camera jitter and to a 15% exposure change, so
~41 dB is not a threshold that passes everything.

LDR-FLIP was added with NVIDIA `flip-evaluator` 1.7 (standalone C++/nanobind
wheel, no torch or scikit-image dependency). The double-precision reference
raw buffers were written losslessly to 8-bit PNG and compared to the delivered
GPU PNG at the default 67 pixels/degree (0.7 m viewing distance, 0.7 m wide 4K
display). Lower is better.

| Frame | FLIP mean | Weighted median |
|---|---:|---:|
| 320 × 180 | 0.004699 | 0.047705 |
| 1920 × 1080 | 0.003593 | 0.058059 |
| 3840 × 2160 | 0.002762 | 0.051350 |

FLIP negative controls at 320 × 180: seed 1 → 0.014088 (3.0×), exposure 1.00 →
0.181594 (38.7×), seed-0 repeat → 0.000000. The ppd setting is a viewing
condition, not a renderer property; changing it changes the number.

## Boundaries

1. **One machine, one scene.** No cross-GPU, cross-vendor, or cross-scene
   comparison is made. The 120 GB/s figure sometimes used in calibration is a
   vendor wall, not a measured result.
2. **Cold vs sustained.** 27.89 / 28.20 s are cold-series figures. 35.24 s is
   the heat-soaked figure. They answer different questions.
3. **Power is an estimate.** See the caveats above.
4. **FLIP is on the delivered 8-bit image.** LDR-FLIP at 67 ppd complements
   PSNR/SSIM; it is not a raw-HDR or cross-display claim.
5. **Residency is the render footprint.** Hashing the published PNG afterwards
   raises RSS to ~1.23 GB; that is not the renderer's working set.
6. **Startup is excluded.** Wall time starts at the first strip dispatch.
7. **Not interactive.** This is an offline renderer. No frame-rate claim is
   made or implied.
8. **The 32K official config differs** from the controlled scaling config. The
   two are never mixed in one row or one ratio.
