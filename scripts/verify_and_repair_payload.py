#!/usr/bin/env python3
"""Verify packed game payload chunks and repair a single-character transfer typo.

The expected digests were calculated from the original local payload chunks.
Only payload/game-04.txt is eligible for one-character repair; all other chunks
must already match. The final decompressed HTML SHA-256 is checked separately
by the workflow before Gradle runs.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAYLOAD = ROOT / "payload"
EXPECTED = {
    "game-00.txt": "6b07bd49725fd891452b7b5db266a7c4a0578e6f92b1bbb254a4f79365c9d8b3",
    "game-01.txt": "4b5704cfd0a83f46a3cb73bf71556bda763b78ccb08fb759b916372273fe621b",
    "game-02.txt": "6483b9576aff24f490f25dce45a69f94f3d273f1053c7c543413dc5326863626",
    "game-03.txt": "11a9fc9cdf635ee13e203368af59520f7d4b301871122c27cad4dda68a236a3b",
    "game-04.txt": "2865f17de899860673afacba85ee126de2d365ba51c73a8d21949ef834838928",
    "game-05.txt": "623817c01b9cf34d3e7d42f2b6961440cdbbb500ae4c4162cdc96617d7509c55",
    "game-06.txt": "18765da26b0a23fd21565bdfd48a1e7ababf47648d0bc41c265af8db6f137941",
    "game-07.txt": "6ceceeb54707953dd42cbb75192b5edeb17b1e09b026ffea9cafbac65f4fa7c1",
}
B64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/="


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def repair_one_character(data: bytes, expected: str) -> bytes:
    matches: list[bytes] = []
    for index, old in enumerate(data):
        for replacement in B64.encode("ascii"):
            if replacement == old:
                continue
            candidate = data[:index] + bytes((replacement,)) + data[index + 1 :]
            if digest(candidate) == expected:
                matches.append(candidate)
                if len(matches) > 1:
                    raise RuntimeError("More than one repair candidate matched; refusing to guess.")
    if len(matches) != 1:
        raise RuntimeError(
            "Could not uniquely repair game-04.txt with a single-character substitution. "
            "No game file was modified."
        )
    return matches[0]


def main() -> int:
    for name, expected in EXPECTED.items():
        path = PAYLOAD / name
        if not path.is_file():
            raise FileNotFoundError(f"Missing payload chunk: {path}")
        data = path.read_bytes().strip()
        actual = digest(data)
        if actual == expected:
            print(f"OK {name}")
            continue
        if name != "game-04.txt":
            raise RuntimeError(f"Checksum mismatch in {name}; refusing to build.")
        repaired = repair_one_character(data, expected)
        path.write_bytes(repaired + b"\n")
        print(f"Repaired one transfer character in {name} (verified by SHA-256).")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Payload verification failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
