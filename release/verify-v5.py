"""Validate release inputs without executing files from the build artifact."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import tempfile
from datetime import datetime
from time import time
from pathlib import Path

BUILD_WORKFLOW = ".github/workflows/v5-build.yml"
BOARD = "invizbox,invizbox-2"
STABLE_INDEX = "invizbox-2-stable.json"
UPGRADE_ABI = "invizbox-2-emmc-v1"
IMAGE_MAX = 256 * 1024 * 1024


def read_json(path):
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_run(run, repository, default_branch, run_id, channel):
    require(run.get("id") == int(run_id), "Build run ID differs.")
    require(run.get("path") == BUILD_WORKFLOW, "Unexpected build workflow.")
    require(run.get("conclusion") == "success", "Build run did not succeed.")
    require(run.get("head_branch") == default_branch, "Build is from another branch.")
    require(
        (run.get("head_repository") or {}).get("full_name") == repository,
        "Build is from another repository.",
    )
    require(
        re.fullmatch(r"[a-f0-9]{40}", run.get("head_sha", "")),
        "Build has no valid commit SHA.",
    )
    allowed_events = {"schedule"} if channel == "nightly" else {"push", "schedule", "workflow_dispatch"}
    require(run.get("event") in allowed_events, "Build event cannot publish to this channel.")


def release_tag(run, channel, rc_number, version):
    if channel == "nightly":
        day = datetime.fromisoformat(run["created_at"]).strftime("%Y%m%d")
        return f"{version}-nightly.{day}.{run['id']}"
    if channel == "rc":
        require(re.fullmatch(r"[1-9][0-9]*", rc_number), "Use a positive RC number.")
        return f"{version}-rc.{rc_number}"
    require(channel == "stable", "Unknown release channel.")
    return version


def verify_artifact(artifact, commit):
    details = read_json(artifact / "build.json")
    require(details.get("commit") == commit, "Artifact commit differs from the build run.")
    require(details.get("off_device") is True, "Off-device checks did not pass.")
    image = details.get("image", "")
    match = re.fullmatch(r"InvizBox-2-(v5(?:\.(?:0|[1-9][0-9]{0,5})){2})-[A-Za-z0-9._-]+-sysupgrade\.bin", image)
    require(match, "The artifact does not name an InvizBox 2 v5 sysupgrade image.")
    path = artifact / image
    require(1 <= path.stat().st_size <= IMAGE_MAX, "Image size exceeds the updater limit.")
    with path.open("rb") as file:
        header = file.read(4)
        require(header, "Firmware image is empty.")
        require(header != bytes.fromhex("d00dfeed"), "A RAM-only FIT cannot be released as sysupgrade.")
        file.seek(0)
        digest = hashlib.file_digest(file, "sha256").hexdigest()
    require(digest == details.get("sha256"), "Firmware image SHA-256 differs.")

    with tempfile.TemporaryDirectory(dir=artifact) as directory:
        metadata_file = Path(directory) / "metadata.json"
        result = subprocess.run(["fwtool", "-q", "-i", metadata_file, path], check=False)
        require(result.returncode == 0, "OpenWrt image metadata is missing or invalid.")
        metadata = read_json(metadata_file)
    key = "supported_devices"
    if metadata.get("compat_version", "1.0") != "1.0":
        key = "new_supported_devices"
    devices = metadata.get(key)
    require(isinstance(devices, list) and BOARD in devices, "Image metadata does not support InvizBox 2.")
    return image, digest, match[1]


def verify_hardware(qualification, commit, digest):
    require(qualification.get("commit") == commit, "Hardware test commit differs.")
    require(qualification.get("sha256") == digest, "Hardware test SHA-256 differs.")
    require(qualification.get("hardware_upgrade") is True, "Hardware upgrade test is missing.")
    require(qualification.get("recovery") is True, "Hardware recovery test is missing.")
    require(
        isinstance(qualification.get("evidence"), str)
        and qualification["evidence"].startswith("https://"),
        "Hardware tests need an evidence URL.",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("run", "artifact"))
    parser.add_argument("run_json", type=Path)
    parser.add_argument("artifact", type=Path, nargs="?")
    args = parser.parse_args()
    run = read_json(args.run_json)
    channel = os.environ["CHANNEL"]
    verify_run(run, os.environ["GITHUB_REPOSITORY"], os.environ["DEFAULT_BRANCH"],
               os.environ["BUILD_RUN"], channel)
    if args.step == "run":
        return

    image, digest, version = verify_artifact(args.artifact, run["head_sha"])
    tag = release_tag(run, channel, os.environ.get("RC_NUMBER", ""), version)
    if channel == "stable":
        qualification = Path("release") / f"{tag}-qualification.json"
        verify_hardware(read_json(qualification), run["head_sha"], digest)
        index = {"schema": 1, "board": BOARD, "abi": UPGRADE_ABI, "channel": "stable",
                 "version": tag, "image": image, "sha256": digest,
                 "bytes": (args.artifact / image).stat().st_size,
                 "expires": int(time()) + 60 * 86400}
        (args.artifact / STABLE_INDEX).write_text(
            json.dumps(index, sort_keys=True) + "\n", encoding="utf-8"
        )

    (args.artifact / "SHA256SUMS").write_text(f"{digest}  {image}\n", encoding="utf-8")
    outputs = {"tag": tag, "commit": run["head_sha"], "image": image,
               "prerelease": str(channel != "stable").lower()}
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as file:
        for name, value in outputs.items():
            file.write(f"{name}={value}\n")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        raise SystemExit(f"Release validation failed: {error}") from None
