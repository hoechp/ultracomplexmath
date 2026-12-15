# Which results belong to which version?

[Documentation](../README.md) · [Archive index](archive.json) · [Checking the gallery](../gallery/README.md) · [Research methods](../research/references.md)

## Reading the archived evidence

The index anchors each report at the last commit that changed its contents before
[the review](https://github.com/hoechp/ultracomplexmath/tree/f76a0c3af13ddbfad9881394cdeeca92431774c8).
The revision identifies a reproducible snapshot of the files. It cannot prove which machine ran a command.
The index lists related artifacts **at that revision**, including historical versions of files whose paths have since been reused.

| Archived record | Snapshot | Scope | Source hashes verified there | Different at review |
| --- | --- | --- | ---: | ---: |
| [gallery/verification.json](../../docs/gallery/verification.json) | [41dfe65](https://github.com/hoechp/ultracomplexmath/tree/41dfe65a414cffc0889541e84bc41891a2e8dcdd) | Mode evolution, conservation, nine roots and local linearization | — | — |
| [gallery/applications-verification.json](../../docs/gallery/applications-verification.json) | [2a3caef](https://github.com/hoechp/ultracomplexmath/tree/2a3caeffb29244e6f0289f0b0ea01d131c557155) | Wave, robot and interference examples | — | — |
| [gallery/assets/impact-report.json](../../docs/gallery/assets/impact-report.json) | [9493efa](https://github.com/hoechp/ultracomplexmath/tree/9493efa07c3473ec62f1af2f980f5bd305656c4c) | Two-layer optics, impedance, damping and packed derivatives | 9 | 3 |
| [gallery/assets/ultrafield-report.json](../../docs/gallery/assets/ultrafield-report.json) | [8fb8f1a](https://github.com/hoechp/ultracomplexmath/tree/8fb8f1ad854ac6afe0db94b71983fcf546327d1a) | Wave and surface grids, animation and seams | 4 | 1 |
| [research/verification.json](../../docs/research/verification.json) | [fee69d9](https://github.com/hoechp/ultracomplexmath/tree/fee69d99a90198b0b02945f897f0d84b06dfb122) | Function identities and API inventory at 0.4.0 | — | — |
| [research/frontier-verification.json](../../docs/research/frontier-verification.json) | [c28132e](https://github.com/hoechp/ultracomplexmath/tree/c28132ef1314a96465bb55279e35ebe8d578965f) | Characteristic two, exact motion, derivatives and roots | 4 | 1 |
| [research/geometric-verification.json](../../docs/research/geometric-verification.json) | [88dc787](https://github.com/hoechp/ultracomplexmath/tree/88dc78733910bc0a63239a051817c411dcd3eed7) | Geometry, optical cells, polarization and analytic equations | 5 | 3 |
| [research/novelty-verification.json](../../docs/research/novelty-verification.json) | [c28132e](https://github.com/hoechp/ultracomplexmath/tree/c28132ef1314a96465bb55279e35ebe8d578965f) | Rank grids, critical jets and reciprocal comparisons | 8 | 1 |

All **30** listed source SHA-256 values match Git blobs at the linked snapshots.
Nine differ at the review commit. A dash means the original report declared no source hashes.
The digest of the archived JSON itself protects all recorded decisions, parameters and results.
The index's `parameter_keys` point to relevant sections in each report, including nested observations.
A command name identifies the experiment. Flags and machine details absent from the record remain unknown.
`pre_review_commit` and `base_commit` in older reports identify comparison baselines.

For example, the 0.4.0 API inventory says `roots: false`. That was true at that snapshot.
[Root families](../polar-motion.md) arrived in 0.6.0. The historical impedance plot records
the older reconstruction error. The [current model](../formula-compression.md) reads the two derivatives separately.

## Check archived and current results

Run from the root of an editable checkout.

```sh
python -m tools.check_evidence
python -m tools.check_evidence --history
python -m tools.check_evidence --current build/current.json --full
python -m examples.labs --output build/labs
python -m tools.check_labs build/labs
```

- The default check verifies each record against the index, including its scope keys. Only `--history` needs a full Git clone. It also checks the declared source hashes, artifact paths and the nine differences at review using canonical Git blobs.
- `--current` runs the five numerical probes in this checkout, records the Python and package versions and hashes the package, example, test and probe sources with LF line endings. `--full` selects the larger rank grid. The new JSON is separate from the archive.
- Regenerate browser data with the arrays extra. Page structure and script logic must match exactly. [The comparison](../../tools/check_labs.py) accounts for rounded engineering data, near-zero coefficients and cancellation in finite differences. A changed path, decision or physical parameter outside those bounds fails the check. Open the regenerated pages in an offline browser for the [independent readout test](../../tools/check_browser.py).
- For static figures, the [render commands](../gallery/README.md) write fresh model parameters, environment versions, source digests and metrics beside the figures in `build/`. Compare the measurements. Pixel bytes can vary with platform fonts and plotting versions.
