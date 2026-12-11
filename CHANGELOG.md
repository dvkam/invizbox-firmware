# Changelog

## 4.4.1 · InvizBox 2

4.4.1 is the last official release listed in the [InvizBox firmware repository](https://github.com/invizbox/firmware/releases/tag/4.4.1). This fork’s stable baseline uses the firmware source at [vendor commit 1f4b2ce](https://github.com/invizbox/firmware/commit/1f4b2ce687a84d6a3904d8fef909c9467c3ade2b). The release commit adds this changelog.

### Upstream changes since 4.2.3

InvizBox’s GitHub release has an empty description. These entries come from the firmware and its pinned feed changes.

- Added the MediaTek MT76x2 USB Wi-Fi module to the InvizBox 2 image and a fallback path for reading the USB Wi-Fi radio’s MAC address.
- Updated the beacon interval on both Wi-Fi radios and the DTIM period on selected access points. Added a configuration migration for devices upgrading from releases before 4.4.0.
- Updated the shipped DNS blocklists.
- Updated the administration interface, including VPN provider help and onboarding assets. Updated the status API to report recent OpenVPN authentication failures.
- Advanced the pinned [InvizBox OpenWrt tree](https://github.com/invizbox/openwrt/commit/b434a4a0b5c2e75448d7b68bff16477d86ca0d6d) and [InvizBox package feed](https://github.com/invizbox/feed/commit/bef0a9b386ae5836ee43b90499f55560f316c210).

### Local build verification

A local InvizBox 2 sysupgrade rebuild from the vendor source booted on an InvizBox 2 and reported firmware 4.4.1 and kernel 5.4.188. The wired administration interface and a manually enabled Clear Wi-Fi network were verified. The VPN profiles still require a valid provider configuration. This tag publishes the source. It records the checksum of the tested local rebuild for reference.

| Local rebuild | SHA-256 |
| --- | --- |
| InvizBox-2-4.4.1-sysupgrade.bin | e36eebb0c0d1b3665c0c1b0a26598f61eb707839d16c1e03987c29bacbf1a29b |
