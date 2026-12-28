#!/usr/bin/env python3
"""Download one ProteinGym single-assay archive from Hugging Face.

Fetches exactly the chosen file (never the full benchmark
bundles), optionally verifying the byte size against the listing
value recorded at freeze time. The archive is written only when
the size check passes, so a truncated download cannot masquerade
as the frozen assay.
"""

from __future__ import annotations

import argparse
import sys
import urllib.error
import urllib.request
from pathlib import Path

BASE_URL = "https://huggingface.co/datasets/ProteinGym/ProteinGym2.0/resolve/main"


def fetch_assay(filename: str, out_path: Path, expected_bytes: int | None = None, opener=None) -> int:
    if "/" in filename or "\\" in filename or filename in {"", ".", ".."}:
        raise ValueError(f"filename must be a plain archive name, got {filename!r}")
    opener = opener or urllib.request.urlopen
    url = f"{BASE_URL}/{filename}"
    with opener(url) as response:
        data = response.read()
    if expected_bytes is not None and len(data) != expected_bytes:
        raise ValueError(
            f"size mismatch for {filename}: expected {expected_bytes} bytes, got {len(data)}"
        )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(data)
    return len(data)


def main() -> int:
    parser = argparse.ArgumentParser(description="Download one ProteinGym .pgdata assay archive.")
    parser.add_argument("filename", help="Plain archive name, e.g. GLPA_HUMAN_Elazar_2016.pgdata")
    parser.add_argument("output", help="Local output path")
    parser.add_argument("--expected-bytes", type=int, default=None, help="Expected byte size from the listing")
    args = parser.parse_args()

    try:
        size = fetch_assay(args.filename, Path(args.output), expected_bytes=args.expected_bytes)
    except (ValueError, urllib.error.URLError) as exc:
        print(f"FAIL: {exc}")
        return 1
    print(f"OK: downloaded {args.filename} ({size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
