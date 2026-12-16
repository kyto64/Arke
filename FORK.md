# Fork notes: kyto64/Arke (psd-icon)

A personal fork of [Koimsurai/Arke](https://github.com/Koimsurai/Arke) (AGPL-3.0),
kept public so the source of the modified build is available, as the license asks.

## What is different

On branch `psd-icon`, currently based on upstream tag `v0.13.2`:

- In the icons/grid view, Photoshop files (`.psd`, `.psb`) show their type icon
  instead of the thumbnail embedded in the file, as in File Explorer. This makes
  a PSD easy to tell apart from the PNG exported from it when both sit in one
  folder with the same name.
  Only the grid thumbnail route is changed (`crates/app/src/media.rs`,
  `MediaKey::at`). The preview pane and Quick Look still show the PSD's content,
  and `.ai` / `.epub` thumbnails are unchanged.
- Auto-update stays on, but follows this fork: `release.toml` names
  `kyto64/Arke` as the releases repository, and `crates/app/src/update_sig.rs`
  holds the fork's own minisign public key instead of upstream's. The matching
  secret key exists only as this repository's `MINISIGN_SECRET_KEY` Actions
  secret (never commit it). Releases published here are signed with it, so a
  copy installed from this fork updates itself from this fork — and cannot
  install upstream's builds, or vice versa.

## Building and releasing

GitHub Actions → **fork-build** → Run workflow (on branch `psd-icon`).
It builds the Windows x64 installer, signs every file with the fork key
(`cargo xtask publish`), and publishes a GitHub Release on this fork.
The setup exe is also attached to the run as the artifact
`arke-psd-icon-setup-x64` (the portable exe as `arke-psd-icon-portable-x64`).
The upstream `release.yml` is not used.

## Installing / distribution notes

- Distribute the **setup exe** (`arke-<version>-setup.exe`, from this fork's
  Releases): run it and follow the installer, like the official build
  (per-user install, Start menu entry, listed under Settings → Apps).
  Settings are kept in `%APPDATA%\Arke` and are shared with the official
  build, so an existing official install's settings carry over.
- Leave automatic update checks **on**: the installed copy checks this fork's
  releases and verifies them with the fork's key. A new fork release (below)
  is picked up and installed by Arke itself.

## Following upstream

```sh
git fetch upstream --tags        # upstream = https://github.com/Koimsurai/Arke.git
git checkout psd-icon
git rebase v<new-version>        # e.g. git rebase v0.14.0
```

Conflicts, if any, are expected only around the design-thumbnail block in
`crates/app/src/media.rs` and the `design_files_show_the_thumbnail_they_carry`
test in `crates/app/src/tests/thumbnails.rs`; keep the `psd` / `psb` exclusion
and drop the PSD entry from that test's expected thumbnails. Also keep the
fork's `release.toml` repo and the fork key in `update_sig.rs` if upstream
changes either file.
After rebasing, force-push the branch and run the **fork-build** workflow
again; it publishes a signed release of the new version, and installed
copies update themselves from it:

```sh
git push --force-with-lease origin psd-icon
```
