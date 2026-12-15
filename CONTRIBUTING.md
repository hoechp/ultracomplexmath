# Contributing

Use Python 3.12+. Keep code and documentation in English and preserve attribution to Philipp Kolodziej. Start with [project scope](docs/scope.md) and the [research roadmap](docs/research/roadmap.md).

## Set up and verify

```sh
python -m pip install -r requirements-dev.lock -r requirements-plot.lock -r requirements-arrays.lock
python -m pip install --no-build-isolation -e .
python -m pytest
python -m ruff check .
python -m ruff format --check .
python -m mypy
python tools/check_docs.py
python -m tools.api_reference
python -m tools.check_evidence --current build/current.json
python -m tools.imports
python -m tools.loop_probe
python -m examples.labs --output build/labs
python -m tools.check_labs build/labs
python -m tools.bundle_labs
python tools/research_probe.py
python tools/frontier_probe.py
python tools/geometric_structure_probe.py
python tools/novelty_probe.py
python -m build --no-isolation
python -m tools.check_distribution
```

For cross-platform changes run `python -m tools.check_portability` on Windows. The checker starts a new interpreter for each of `PYTHONUTF8=0` and `PYTHONUTF8=1`, reads the documentation, generates each lab in a temporary directory, compares content and checks CLI JSON.

For packaging changes, install the wheel in a fresh virtual environment. From outside the checkout run `python /path/to/checkout/tools/check_package.py --core-only`, then install the plot and array dependencies and run the same check without the flag. Keep the checkout off `PYTHONPATH` during both runs.

[Architecture and imports](docs/architecture/README.md) explains the dependency tests. The package version comes from `src/ultracomplexmath/__init__.py`. To verify the three pip lists, use uv 0.13.15 and `python tools/check_locks.py`. After an intentional dependency change run `uv lock`, then `python tools/check_locks.py --write` and review all three diffs.

To test the actual browser calculations, install Playwright separately in a development environment and run `python -m tools.check_browser --browser /path/to/chrome`. This opens a headless, offline profile. The [gallery](docs/gallery/README.md) has the individual generation commands.

## Release the offline experiments

1. Rebuild the catalogue from reviewed templates with `python -m examples.labs`. The normal verification command above writes to `build/labs` instead. Inspect every difference before updating shipped pages.
2. Run `python -m tools.bundle_labs --write` and review the archive contents. Its file name follows the package version. Check the extracted copy with `python -m tools.check_browser --gallery PATH --browser PATH_TO_CHROME`. Keep the 0BSD notice and the checksum list.
3. Once the files are available on GitHub, pin the gallery and raw download links to that commit, record the ZIP digest on the [gallery page](docs/gallery/README.md) and verify the downloads. Leave published snapshots immutable.

## Mathematical contributions

1. State the identity, coefficient domain, branches and singular cases.
2. Test against an independent derivation or reference. Small-component accuracy needs componentwise checks; a body-dominated norm can conceal a lost derivative.
3. Keep exact equality, numerical tolerance and geometric equivalence separate.
4. Distinguish noninvertibility, nondifferentiability, branch choice and conditioning. Never replace a zero-divisor error with a silent NaN or pseudoinverse.
5. Update the appropriate guide and release notes. Mark proposed APIs as proposals until they are implemented.

Keep the core dependency-free. Plotting belongs in the optional layer. Avoid mutable mathematical constants and executable input in formula parsers. Parser length/depth limits are calculator guardrails, not an isolation boundary.

## Documentation and evidence

[The documentation index](docs/README.md) must reach every guide within two local links. The checker discovers all Markdown files in the root and under `docs/`, including the gallery. Each page has its own Python namespace. Executable `python`, `python3` and `py` fences on that page run in order. Use `text` for fragments and explicitly identify the missing inputs. The complete check needs the arrays extra for the NumPy example. Code using `examples` needs a checkout.

Follow [GitHub's math syntax](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/writing-mathematical-expressions). Use dollar signs for inline mathematics. Put matrices, cases and multiline displays inside a `math` code fence so Markdown preserves the row breaks. Use `\mathrm` for named operators. Inside table cells prefer `\vert` for a vertical bar. Check matrices and multiline equations in the rendered page.

User guides cover shipped features; `docs/research/` covers gaps, derivations and proposals. New examples need stated model assumptions and independent checks, not unsupported physical novelty or performance claims. Research probes are bounded experiments, not general solvers. Keep the [archived reports](docs/evidence/README.md) intact. Generate fresh reports under `build/`. A full Git clone can check their historical source hashes with `python -m tools.check_evidence --history`.

Historical mathematical fixtures are stored in `tests/fixtures`. `tools/legacy_probe.py` and `tools/legacy_extended_probe.py` can recapture them from a separately available Java checkout. The old migration inventory is accessible in Git history and does not constrain the current project scope.

The owner selected 0BSD. Routine development does not add PyPI credentials, automated release publishing or deployment.
