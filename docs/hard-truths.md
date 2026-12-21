# Hard truths

This page exists on purpose. Everything here is unfavourable, measurable, and
already present in the logs or JSON in this repository. It is published with
the result so the claim can be judged with its costs attached. If a number here
disagrees with a log, the log wins.

## 1. The headline is a median, not a worst case

Three cold 64K runs were 27.89 s, 28.20 s and 32.99 s GPU in the verbatim logs
(`data/logs/monster_64k_b{1,2,3}.log`). The table quotes **28.198 s median /
27.891 s best** from the machine-readable metadata. The slow run is not hidden:
`data/logs/monster_64k_b3.log` records it as 32.99 s / 257.4 Mrays/s.

## 2. Sustained load is 20% slower

After twelve warmups the same frame takes **35.239 s** GPU (**241.0 Mrays/s**, +25% wall)
instead of the 28.198 s median / 301.2 Mrays/s cold figure (−20% throughput). The chassis is fanless. There is no
thermal-soak median for the energy series; the three power runs are short and
cold-ish, so Mrays/J must not be extrapolated to minutes of continuous work.

## 3. Energy has a −10%/+8% single-run spread (−7%/+11% efficiency)

The AC power series spans **225.3–269.9 J** (−10%/+8% around the 250.1 J median)
and **31.47–37.69 Mrays/J** (−7%/+11% around the median). The headline
33.96 Mrays/J is the median of three runs, not a single-run guarantee.
`powermetrics` GPU power is a **package-level estimate**; it is valid for
same-machine, same-method runs and not for ranking devices. The battery
cross-check (35.03 Mrays/J) is reported separately and is not evidence that
battery operation is more efficient.

## 4. The memory win is a software mechanism, not free

The naive full-frame control produced the **same PNG bytes** but needed
**6.78 GB peak RSS** and **41.417 s wall** versus 219.2 MB and 28.20 s median for streaming.
Streaming wins by hiding encode behind the GPU; when the frame is fully
materialised, encode becomes serial and wall time rises 48%. The 8.49 GB raw
buffer is never allocated — but the PNG still has to be written somewhere.

## 5. FP32 is not bit-identical to double

At 4K the GPU image agrees with the double-precision reference at **41.66 dB
PSNR / 0.9932 SSIM / 0.002762 LDR-FLIP mean**. 0.251% of pixels have a channel
off by more than 8, and the worst single-channel difference is 214 (edge and
high-frequency star pixels). The comparison is on the delivered 8-bit sRGB
image, not on the raw HDR buffer, so some HDR disagreement is hidden by
quantisation.

## 6. The checks can fail

A one-bit seed flip moves PSNR to 35.42 dB and FLIP to 0.014088; a 15% exposure
change moves them to 28.88 dB and 0.181594. Determinism and negative-control
hash prefixes are published because a check that cannot turn red is not a
check. The `fsync` cold-cache control after `purge` gave 13.656 / 13.917 /
20.548 ms — a 50% swing on three runs, still not a NAND endurance bound.

## 7. Boundaries that are easy to overread

- This is one scene, one machine, one static frame. No cross-scene or
  cross-vendor comparison is made.
- `Mrays/s` counts primary rays only. Shadow, AO and reflection steps are not
  in the numerator, so this is not "total rays per joule".
- It is an offline procedural renderer with zero triangles, zero textures and
  zero BVH. It is not a path tracer and makes no interactive frame-rate claim.
- The 32K official config (maxIter 20 / epsScale 0.35) and the controlled
  scaling config (28 / 0.25) are never mixed in one row or one ratio.
- `docs/withheld.md` states the other half of the boundary: implementation is
  private, no patent application is intended or pending, and questions go to
  an issue in this repository.
