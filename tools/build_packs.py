# Builds one zip for each version.
# Usage: python tools/build_packs.py
# Writes HimeNODES-full.zip, -light.zip, -superlight.zip and -all.zip to downloads/.
# Every zip has the same nodes. Only the tag files, example recipes and example workflows change.

import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "downloads"
VERSIONS = ("full", "light", "superlight")
# Version in the file name: hime_tags_<version>_*, redHime_<version>.*, *_<version>.json
VERSION_PATTERN = re.compile(r"hime_tags_([^_]+)_|.*_(full|light|superlight)\.(?:txt|webp|json)$")

FILES = sorted(
    path
    for pattern in (
        "*.py", "*.txt", "README.md",
        "options/**/*.txt", "options/**/*.toml", "web/js/*.js",
        "example_workflows/*.json", "CHARACTERS/redHime_*", "CHARACTERS/.gitkeep", "SCENES/.gitkeep",
    )
    for path in ROOT.glob(pattern)
)


def belongs(path, version):
    match = VERSION_PATTERN.match(path.name)
    return version == "all" or match is None or version in match.groups()


DIST.mkdir(exist_ok=True)
for version in (*VERSIONS, "all"):
    target = DIST / f"HimeNODES-{version}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as pack:
        for path in FILES:
            if belongs(path, version):
                pack.write(path, Path("HimeNODES") / path.relative_to(ROOT))
    print(f"{target.name}: {target.stat().st_size // 1024} KB")
