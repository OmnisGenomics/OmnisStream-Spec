"""Check one source archive and its wheel against this checkout."""

import argparse
import re
import tarfile
import tomllib
import zipfile
from email.parser import BytesParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LICENSES = ("LICENSE", "NOTICE")


def require(ok: bool, error: str) -> None:
    if not ok:
        raise SystemExit(error)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dist", type=Path)
    dist = parser.parse_args().dist
    project = tomllib.loads((HERE / "pyproject.toml").read_text("utf-8"))["project"]
    stem = f"{project['name'].replace('-', '_')}-{project['version']}"
    bindings = (HERE / "src/omnisstream/v1/manifest_pb2.py").read_text("utf-8")
    version = re.search(r"^# Protobuf Python Version: (\S+)", bindings, re.MULTILINE)
    if not version:
        raise SystemExit("Cannot determine generated protobuf version")
    runtime = f"protobuf>={version[1]}"
    require(runtime in project["dependencies"], f"Expected {runtime} in pyproject.toml")

    wheels = list(dist.glob("*.whl"))
    sources = list(dist.glob("*.tar.gz"))
    require(len(wheels) == len(sources) == 1, "Expected exactly one wheel and one sdist")
    info = f"{stem}.dist-info"
    with zipfile.ZipFile(wheels[0]) as wheel, tarfile.open(sources[0], "r:gz") as src:
        for name in LICENSES:
            expected = (ROOT / name).read_bytes()
            require((HERE / name).read_bytes() == expected, f"Stale validator {name}")
            wheel_path = f"{info}/licenses/{name}"
            source_path = f"{stem}/{name}"
            require(wheel.namelist().count(wheel_path) == 1, f"Expected one wheel {name}")
            require(src.getnames().count(source_path) == 1, f"Expected one sdist {name}")
            require(wheel.read(wheel_path) == expected, f"Bad wheel {name}")
            require(src.extractfile(source_path).read() == expected, f"Bad sdist {name}")
        for kind, raw in (
            ("wheel", wheel.read(f"{info}/METADATA")),
            ("sdist", src.extractfile(f"{stem}/PKG-INFO").read()),
        ):
            meta = BytesParser().parsebytes(raw)
            require(meta["License-Expression"] == "Apache-2.0", f"Bad {kind} license")
            require(sorted(meta.get_all("License-File", [])) == list(LICENSES),
                    f"Bad {kind} notices")
            require(runtime in meta.get_all("Requires-Dist", []), f"Missing {kind} {runtime}")
    print(f"{stem} wheel and sdist verified for Apache-2.0 and {runtime}")


if __name__ == "__main__":
    main()
