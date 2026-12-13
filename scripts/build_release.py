"""Rebuild the AstrBot release ZIP from regular files in one Git commit."""

import argparse
import hashlib
import io
from pathlib import Path
import re
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


PLUGIN = "astrbot_plugin_little_canary"
RELEASE_FILES = (
    ".astrbot-plugin/i18n/en-US.json",
    ".astrbot-plugin/i18n/zh-CN.json",
    ".gitignore",
    "LICENSE",
    "README.md",
    "main.py",
    "metadata.yaml",
    "requirements.txt",
    "service_protocol.py",
    "views/screen/index.html",
    "views/screen/screen.css",
    "views/screen/screen.js",
)


def git(*args: str) -> bytes:
    return subprocess.check_output(("git", *args))


def build_archive(commit: str) -> bytes:
    if re.fullmatch(r"[0-9a-f]{40}", commit) is None:
        raise ValueError("Expected a full Git commit SHA")
    if git("cat-file", "-t", commit).strip() != b"commit":
        raise ValueError("Expected a Git commit")

    buffer = io.BytesIO()
    with ZipFile(buffer, "w") as archive:
        for path in RELEASE_FILES:
            entry = git("ls-tree", commit, "--", path)
            if not entry.startswith(b"100644 blob "):
                raise ValueError(f"Expected a regular release file: {path}")
            member = ZipInfo(f"{PLUGIN}/{path}")
            member.create_system = 3
            member.external_attr = 0o100644 << 16
            archive.writestr(member, git("show", f"{commit}:{path}"), ZIP_DEFLATED)
    return buffer.getvalue()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("commit", help="Full Git commit SHA")
    parser.add_argument("output", type=Path)
    parser.add_argument("--expected-sha256")
    args = parser.parse_args()
    try:
        archive = build_archive(args.commit)
        digest = hashlib.sha256(archive).hexdigest()
        if args.expected_sha256 is not None and args.expected_sha256 != digest:
            raise ValueError(f"ZIP digest mismatch; rebuilt SHA-256 is {digest}")
        with args.output.open("xb") as output:
            output.write(archive)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
    print(digest)


if __name__ == "__main__":
    main()
