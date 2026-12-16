# Release boundary

This repository is a **result and evidence** publication, not an open-source
release of the renderer.

It is also a defensive disclosure: the measurements, the method, and the
artifacts are public so the result can be cited and checked. No patent
application is intended or pending on this work.

## Public

| Item | Why |
|---|---|
| Headline metrics | The claim being made. |
| Verbatim run logs | Lets a reader check every number without trusting a summary. |
| 64K and 32K PNGs | The artifact itself; release assets, hash-verifiable. |
| 1080p preview and native 1:1 crop | Visual evidence at readable sizes. |
| Method and timing definitions | Without these, the numbers are not comparable. |
| SHA-256 manifest | Detects silent replacement of artifacts. |
| Determinism / negative-control results | Shows the harness can fail. |
| Accuracy comparison against a double reference | Shows the FP32 output is not drifting. |

## Private

| Item | Why it stays private |
|---|---|
| Metal renderer source and shaders | Core implementation. |
| Distance estimator and sampling pattern | The renderer's main technical differentiator. |
| Strip scheduler and buffer rotation | The memory-bound mechanism behind the conservation claim. |
| Parallel PNG writer | Implementation of the streaming encoder. |
| Scene / ledger data and generator | Source data and scene construction. |
| Compiled binary | Ships the implementation in another form. |
| Full raw RGBA frame | 8.49 GB; not needed to audit the result. |

## Rule

Publish what can be checked. Withhold what would turn the repository into a
build recipe. The logs are verbatim: numbers are not rounded for presentation,
and no failed run is hidden.

Two editorial rules apply to the logs:

1. The banner line carries the project tag only; it contains no host name,
   user name, or absolute path.
2. The per-buffer split of the streaming ring is replaced with
   `[buffer split redacted]`. The ring total is kept. No measured value was
   edited, rounded, or removed.

If a number in a log and a number in the README disagree, the log wins.

## Reproducing what is public

A reader can:

- verify every published hash against the release PNGs;
- re-derive Mrays/s, raw/RSS, J per ray, and Mrays/J from the logs and JSON;
- re-run the double-precision comparison if they rebuild an equivalent
  pipeline from the method;
- check that the negative controls move the metric.

A reader cannot rebuild the renderer from this repository. That is the
boundary.

## Contact

Implementation questions, ports, or collaboration: open an issue in this
repository.
