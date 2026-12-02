#!/usr/bin/env python3
"""Copy the three brand SVGs from AetherBrowser/project at a commit.

Default ref is main. The commit recorded in assets/img/brand/SOURCE is the
version the site ships. Nothing else from that repository is kept.
"""

import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "assets" / "img" / "brand"
REPO = "AetherBrowser/project"
FILES = (
    "aether-color-positive-no-container.svg",
    "aether-color-negative-no-container.svg",
    "aether-symbol-color-no-container.svg",
)


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "aether-site"})
    with urllib.request.urlopen(request) as response:
        return response.read()


def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("ref", nargs="?", default="main")
    args = parser.parse_args()
    commit = json.loads(get(f"https://api.github.com/repos/{REPO}/commits/{args.ref}"))
    sha = commit["sha"]
    DEST.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        body = get(f"https://raw.githubusercontent.com/{REPO}/{sha}/logo/{name}")
        (DEST / name).write_bytes(body)
    (DEST / "SOURCE").write_text(sha + "\n", encoding="utf-8")
    print(sha)


if __name__ == "__main__":
    main()
