# Fork notes: kyto64/Arke (psd-icon)

A personal fork of [Koimsurai/Arke](https://github.com/Koimsurai/Arke) (AGPL-3.0),
kept public so the source of the modified build is available, as the license asks.

## What is different

One patch, on branch `psd-icon`, currently based on upstream tag `v0.13.2`:

- In the icons/grid view, Photoshop files (`.psd`, `.psb`) show their type icon
  instead of the thumbnail embedded in the file, as in File Explorer. This makes
  a PSD easy to tell apart from the PNG exported from it when both sit in one
  folder with the same name.
- Only the grid thumbnail route is changed (`crates/app/src/media.rs`,
  `MediaKey::at`). The preview pane and Quick Look still show the PSD's content,
  and `.ai` / `.epub` thumbnails are unchanged.

## Building

GitHub Actions → **fork-build** → Run workflow (on branch `psd-icon`).
The main artifact is the Windows x64 installer, `arke-psd-icon-setup-x64`
(`arke-<version>-setup.exe`); the portable exe is attached too, as
`arke-psd-icon-portable-x64`.
The upstream `release.yml` is not used: its publish job signs with the official
minisign key, which this fork does not have.

## Installing / distribution notes

- Distribute the **setup exe**: run `arke-<version>-setup.exe` and follow the
  installer, like the official build (per-user install, Start menu entry,
  listed under Settings → Apps). Settings are kept in `%APPDATA%\Arke` and are
  shared with the official build, so an existing official install's settings
  carry over.
- **Turn off automatic update checks in Arke's settings after installing.**
  This build still points at the upstream releases repository, and an official
  update would silently replace the patched build with the official one,
  bringing back PSD thumbnails. Updates for this fork are manual: rebuild from
  a newer upstream tag (below) and run the new setup exe again.

## Following upstream

```sh
git fetch upstream --tags        # upstream = https://github.com/Koimsurai/Arke.git
git checkout psd-icon
git rebase v<new-version>        # e.g. git rebase v0.14.0
```

Conflicts, if any, are expected only around the design-thumbnail block in
`crates/app/src/media.rs` and the `design_files_show_the_thumbnail_they_carry`
test in `crates/app/src/tests/thumbnails.rs`; keep the `psd` / `psb` exclusion
and drop the PSD entry from that test's expected thumbnails.
After rebasing, force-push the branch and run the **fork-build** workflow again:

```sh
git push --force-with-lease origin psd-icon
```
