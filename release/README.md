# InvizBox 2 v5 releases

This workflow publishes images from the InvizBox 2 v5 build. The build workflow and flashable v5 image are still pending. The OpenWrt board port currently targets a RAM-only image.

## Build handoff

The build workflow must be named Build InvizBox 2 v5 and live at .github/workflows/v5-build.yml. Run it on the default branch. After the off-device checks pass, upload an Actions artifact named invizbox-2-v5-release with the sysupgrade image and build.json.

The image filename must start with the InvizBox 2 stable tag, such as InvizBox-2-v5.0.0-, and end with -sysupgrade.bin. build.json contains the full Git commit in commit, the filename in image, its SHA-256 in sha256, and the boolean off_device set to true only after the checks pass. The release workflow checks all four fields, verifies the OpenWrt image metadata names the InvizBox 2, and generates SHA256SUMS. A RAM-only FIT image cannot enter any channel.

## Release channels

- Scheduled builds publish prereleases named v5.0.0-nightly.YYYYMMDD.RUN. Use the UTC build date and Actions run ID. Set the repository variable ENABLE_V5_NIGHTLIES to true after wiring up the v5 build.
- Run the release workflow manually with channel rc, a successful build run ID, and a positive RC number. Use 1 for v5.0.0-rc.1. GitHub marks it as a prerelease.
- Run it manually with channel stable after hardware upgrade and recovery tests on the exact candidate image. Commit a qualification record named after the stable tag, such as release/v5.0.0-qualification.json, to the default branch with commit and sha256 matching the tested image, hardware_upgrade and recovery set to true, and an HTTPS test record URL in evidence. Select the same build run ID to publish v5.0.0 as Latest.

The workflow rejects failed builds, pull-request builds, and duplicate tags. Keep the candidate artifact available until its hardware tests are complete.

## Signed stable updates

Provision the release public key in the device image and add its matching
usign private key as the INVIZBOX_STABLE_SIGNING_KEY repository secret.
Set INVIZBOX_STABLE_SIGNING_PUBLIC_KEY to the same public key as a repository
variable. The workflow verifies the signature against this key.
Stable publishing stops if the signing key is missing.

The stable release attaches invizbox-2-stable.json and its signature after
the off-device and hardware gates pass. The index names the exact image and
SHA-256 and expires after 60 days. Nightly and RC releases use their existing
prerelease path. The initial v5 install requires the qualified migration
from legacy firmware. Subsequent stable v5 builds can use the updater.

If the current stable release remains available past 60 days, sign a new
index for the same qualified image with the offline signer and replace only
the index and signature assets. Keep the existing release tag and image.
