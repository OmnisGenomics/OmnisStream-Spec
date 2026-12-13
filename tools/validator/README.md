# OmnisStream Reference Validator

This reference implementation checks OmnisStream manifests against local payloads.
It requires Python 3.11 or newer. The checked-in protobuf bindings require
`protobuf>=6.30.2`.

## Install (recommended: virtualenv)

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e tools/validator
```

## Usage

Validate a protobuf manifest against local part payload bytes:

```bash
omnisstream-validate path/to/manifest.pb --base-dir path/to/vector-dir
```

For digest-addressed repositories (where `relative_path` is empty/absent in the manifest), pass the
repository root as `--base-dir`:

```bash
omnisstream-validate repo/objects/my-object/versions/<version>/manifest.pb --base-dir repo
```

The validator also accepts canonical JSON manifests (as produced in `test-vectors/*/manifest.json`):

```bash
omnisstream-validate path/to/manifest.json --base-dir path/to/vector-dir
```

## Exit codes

- `0`: valid
- `1`: invalid (validation or digest mismatch)
- `2`: usage / I/O error

## Tests

```bash
python -m unittest discover -s tools/validator/tests
```

## Release checks

Run these commands from the repository root with an empty output directory.
The build creates a source archive and builds the wheel from that archive.

```bash
python -m pip install build
python -m build --outdir dist tools/validator
python tools/validator/check_release.py dist
```

Keep the validator's `LICENSE` and `NOTICE` copies identical to the repository
originals. When regenerating the protobuf bindings, update the runtime minimum
in `pyproject.toml` and test the wheel with that version and the latest release.
The check verifies both packages' metadata and bundled license files.
