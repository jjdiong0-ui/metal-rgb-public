#!/usr/bin/env python3
"""Re-check the published metal-rgb-public claims against the committed logs/JSON/docs."""
import hashlib, json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent
def read(p): return (ROOT / p).read_text(encoding="utf-8")
def sha256(p): return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
def must(cond, msg):
    if not cond:
        raise SystemExit("FAIL: " + msg)
    print("ok:", msg)

# 1. checksum manifest: every listed file matches, and every tracked file is listed
lines = [l.strip() for l in read("data/checksums.sha256").splitlines() if l.strip()]
listed = {}
for l in lines:
    m = re.fullmatch(r"([0-9a-f]{64})  (.+)", l)
    must(m is not None, f"checksum line well-formed: {l[:50]}")
    listed[m.group(2)] = m.group(1)
for path, want in listed.items():
    must((ROOT / path).is_file(), f"checksummed file exists: {path}")
    must(sha256(path) == want, f"sha256 matches: {path}")
try:
    tracked = subprocess.check_output(["git", "-C", str(ROOT), "ls-files"], text=True).splitlines()
except Exception:
    tracked = []
if tracked:
    want = set(tracked) - {"data/checksums.sha256"}
    must(set(listed) == want,
         "checksum manifest covers every tracked file except itself "
         f"(missing={sorted(want-set(listed))}, extra={sorted(set(listed)-want)})")

# 2. JSON arithmetic
d = json.loads(read("data/run_64k.json"))
f, s, out = d["frame"], d["series"], d["output"]
must(f["width"] * f["height"] == f["pixels"], "64K pixels = width*height")
must(f["raw_bytes"] == f["pixels"] * 4, "64K raw bytes = pixels*4")
must(f["primary_rays"] == f["pixels"] * d["config"]["ssaa"], "64K primary rays = pixels*SSAA")
cold = d["runs"]
must([r["gpu_s"] for r in cold] == [27.891, 28.198, 32.992], "64K cold run GPU seconds")
must(sorted(r["gpu_s"] for r in cold)[1] == s["median_gpu_s"], "64K median GPU seconds")
must(sorted(r["mrays_s"] for r in cold)[1] == s["median_mrays_s"], "64K median Mrays/s")
must(sorted(r["wall_s"] for r in cold)[1] == s["median_wall_s"], "64K median wall seconds")
must(d["sustained"]["after_warmups"] == 12, "64K sustained warmup count")
must(abs((d["sustained"]["mrays_s"] - s["median_mrays_s"]) / s["median_mrays_s"] * 100 + 20) < 0.1,
     "64K sustained is about -20% throughput")
must(abs((d["sustained"]["wall_s"] - s["median_wall_s"]) / s["median_wall_s"] * 100 - 25) < 0.5,
     "64K sustained is about +25% wall")
rays = f["primary_rays"]
for r in d["power"]["runs"]:
    must(abs(r["mean_gpu_w"] * r["gpu_s"] - r["gpu_j"]) < 0.06, f"{r['tag']} gpu_j = mean_w*gpu_s")
    must(abs(r["mean_gpu_w"] * r["wall_s"] - r["wall_j"]) < 0.06, f"{r['tag']} wall_j = mean_w*wall_s")
    must(abs(rays / (r["gpu_j"] * 1e6) - r["mrays_per_j_gpu"]) < 0.02,
         f"{r['tag']} Mrays/J = rays/gpu_j")
must(d["power"]["runs"][1]["gpu_j"] == 225.3, "corrected r2 GPU energy 225.3 J")
must(d["power"]["range"]["gpu_j"] == [225.3, 269.9], "corrected GPU energy range")
js = [r["gpu_j"] for r in d["power"]["runs"]]
es = [r["mrays_per_j_gpu"] for r in d["power"]["runs"]]
must(abs((max(js) / sorted(js)[1] - 1) * 100 - 7.9) < 0.2, "energy up-spread +8%")
must(abs((1 - min(js) / sorted(js)[1]) * 100 - 9.9) < 0.2, "energy down-spread -10%")
must(abs((max(es) / sorted(es)[1] - 1) * 100 - 11.0) < 0.2, "efficiency up-spread +11%")
must(abs((1 - min(es) / sorted(es)[1]) * 100 - 7.3) < 0.2, "efficiency down-spread -7%")
must(abs((sorted(js)[1] - min(js)) / sorted(js)[1] * 100 - 9.9) < 0.2, "energy spread computed")
# 32K JSON
r32 = json.loads(read("data/run_32k.json"))
f32 = r32["frame"]
must(f32["pixels"] == f32["width"] * f32["height"], "32K pixels = width*height")
must(f32["raw_bytes"] == f32["pixels"] * 4, "32K raw bytes = pixels*4")
must(f32["primary_rays"] == f32["pixels"] * r32["config"]["ssaa"], "32K primary rays = pixels*SSAA")
must(abs(f32["raw_bytes"] / r32["output"]["png_bytes"] - r32["output"]["compression_ratio"]) < 0.06,
     "32K compression ratio")
must(abs(f["raw_bytes"] / out["png_bytes"] - out["compression_ratio"]) < 0.01, "64K compression ratio")

# 3. logs vs JSON
def parse_log(path):
    t = read(path)
    gpu = re.search(r"Pure GPU Render Time\s*:\s*([\d.]+) s \(([\d.]+) ms\) \| ([\d.]+) Million rays/sec", t)
    wall = re.search(r"END-TO-END WALL TIME\s*:\s*([\d.]+) s", t)
    rss = re.search(r"Peak RSS = ([\d.]+) MB", t)
    raw = re.search(r"SHA256\s*:\s*([0-9a-f]{64})", t)
    det = re.search(r"Determinism\s*:\s*PASS \(BIT-EXACT\) \(([0-9a-f]{16})", t)
    neg = re.search(r"Neg Ctrl:\s*PASS \(DIVERGED RED\) \(seed 0->1 => ([0-9a-f]{16})", t)
    must(all([gpu, wall, rss, raw, det, neg]), f"{path}: all expected fields present")
    return dict(gpu_s=float(gpu.group(1)), mrays_s=float(gpu.group(3)),
                wall_s=float(wall.group(1)), rss_mb=float(rss.group(1)),
                raw_sha=raw.group(1), det=det.group(1), neg=neg.group(1))
for run, name in zip(cold, ["b1", "b2", "b3"]):
    L = parse_log(f"data/logs/monster_64k_{name}.log")
    for k in ("gpu_s", "mrays_s", "wall_s", "rss_mb"):
        must(abs(L[k] - run["peak_rss_mb" if k == "rss_mb" else k]) < 0.051, f"64K {name} log {k} matches JSON")
    must(L["raw_sha"] == out["raw_sha256"], f"64K {name} raw SHA matches JSON")
    must(L["det"] == d["integrity"]["determinism_hash_prefix"], f"64K {name} determinism prefix")
    must(L["neg"] == d["integrity"]["negative_control_hash_prefix"], f"64K {name} negative-control prefix")
L = parse_log("data/logs/monster_64k_sustained.log")
S = d["sustained"]
for k in ("gpu_s", "mrays_s", "wall_s"):
    must(abs(L[k] - S[k]) < 0.051, f"64K sustained log {k} matches JSON")
must(abs(L["rss_mb"] - S["peak_rss_mb"]) < 0.051, "64K sustained RSS matches JSON")
must(L["raw_sha"] == out["raw_sha256"], "64K sustained raw SHA")
L = parse_log("data/logs/monster_32k_clean.log")
for k, jk in [("gpu_s", "gpu_s"), ("mrays_s", "mrays_s"), ("wall_s", "wall_s")]:
    must(abs(L[k] - r32["run"][jk]) < 0.051, f"32K log {k} matches JSON")
must(abs(L["rss_mb"] - r32["run"]["peak_rss_mb"]) < 0.051, "32K log RSS matches JSON")
must(L["raw_sha"] == r32["output"]["raw_sha256"], "32K raw SHA matches JSON")
must(L["det"] == r32["integrity"]["determinism_hash_prefix"], "32K determinism prefix")
must(L["neg"] == r32["integrity"]["negative_control_hash_prefix"], "32K negative-control prefix")

# 4. docs carry the corrected numbers and do not carry the old wrong claims
readme, method, truths = read("README.md"), read("docs/method.md"), read("docs/hard-truths.md")
for text in (readme, method, truths):
    must("225.4" not in text and "±12%" not in text and "within 1.4%" not in text,
         "no stale 225.4 / ±12% / 1.4% claims")
for needle in ["225.3–269.9 J", "−10%/+8%", "−7%/+11%", "−20% throughput", "+25% wall",
               "28.20 s", "225.3 J", "32.992 s", "one sustained"]:
    must(needle in readme, f"README states {needle!r}")
must("27.89–28.20 s" not in readme and "−21%" not in readme and "two sustained" not in readme,
     "README drops stale range/21%/two-sustained wording")
for needle in ["19.7×", "20.3×", "225.3 J", "−10%/+8%", "−7%/+11%", "240 for 4K–32K", "256 for 64K",
               "no per-run scaling logs"]:
    must(needle in method, f"method states {needle!r}")
must("20.2×" not in method and "20.8×" not in method and "Same parameters at every size (band 256" not in method,
     "method drops stale ratios/band-256 wording")
for needle in ["20% slower", "225.3–269.9", "−10%/+8%"]:
    must(needle in truths, f"hard-truths states {needle!r}")
must("21% slower" not in truths and "±12%" not in truths and "225.4" not in truths,
     "hard-truths drops stale 21%/±12%/225.4 wording")

# 5. published PNG hashes appear in README and data README, full length
for text in (readme, read("data/README.md")):
    must(out["png_sha256"] in text, "64K PNG sha256 appears full-length")
    must(r32["output"]["png_sha256"] in text, "32K PNG sha256 appears full-length")

# 6. no absolute paths or personal identifiers in tracked text files
for path in sorted(listed):
    if path.endswith((".md", ".json", ".yml", ".yaml", ".txt", ".sha256")) or path == ".gitignore":
        t = read(path)
        must("/Users/" not in t and "dylan" not in t.lower(), f"no private path/user in {path}")

print("ALL PUBLIC CLAIMS VERIFIED")
