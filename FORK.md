# Fork notes: kyto64/Arke (psd-icon)

A personal fork of [Koimsurai/Arke](https://github.com/Koimsurai/Arke) (AGPL-3.0),
kept public so the source of the modified build is available, as the license asks.

## What is different

On branch `psd-icon`, currently based on upstream tag `v0.13.2`:

- In the icons/grid view, Photoshop files (`.psd`, `.psb`) and Illustrator
  files (`.ai`) show their type icon instead of the thumbnail embedded in the
  file, as in File Explorer. This makes a design file easy to tell apart from
  the PNG exported from it when both sit in one folder with the same name.
  (`.psd` / `.psb` since fork 0.13.2, `.ai` added in fork 0.113.2.)
  Only the grid thumbnail route is changed (`crates/app/src/media.rs`,
  `MediaKey::at`). The preview pane and Quick Look still show the file's
  content, and `.epub` thumbnails are unchanged.
- Auto-update stays on, but follows this fork: `release.toml` names
  `kyto64/Arke` as the releases repository, and `crates/app/src/update_sig.rs`
  holds the fork's own minisign public key instead of upstream's. The matching
  secret key exists only as this repository's `MINISIGN_SECRET_KEY` Actions
  secret (never commit it). Releases published here are signed with it, so a
  copy installed from this fork updates itself from this fork — and cannot
  install upstream's builds, or vice versa.

## Version numbers (fork scheme)

The updater (`crates/app/src/update.rs`) compares plain semver triples only:
a pre-release suffix makes a release invisible to stable installs (different
channel), and build metadata (`+...`) is parsed away, so neither can mark a
fork-only release. A fork release therefore needs a triple that is (a) higher
than every installed fork build and (b) never equal to an upstream version,
or following upstream breaks (an upstream rebase released under the same
number would not be offered, and the tag name would collide).

Fork versions live in a reserved range: upstream `X.Y.Z` maps to
`X.(Y+100).Z` — e.g. upstream 0.13.2 → fork 0.113.2. (The first fork release,
before this scheme, was plain 0.13.2.) A fork version must be strictly
greater than both the mapped upstream base and the previous fork release;
if it is not (a fork-only respin on the same base), bump the last component
until it is. Upstream will not plausibly reach minor+100 before 1.0, so fork
tags (`v0.113.2`, ...) never collide with upstream tags, and installed copies
always see the next fork release as newer. The version lives in `Cargo.toml`
(`[workspace.package] version`); set it as part of the release commit, with a
matching section at the top of all three `CHANGELOG*.md` files.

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

## Following upstream (Claude Code sessions, dispatched per occurrence)

Day to day there is nothing to do. The flow has three parts:

1. **Detection (GitHub Actions).** The **track-upstream** workflow runs
   daily and only detects: when a newer upstream stable tag appears, it
   opens one issue titled "Upstream release detected: v…". It never
   rebases, tests or publishes anything itself.
2. **Tracking work (Claude Code).** Muse (fleet head) runs a daily
   check; when a detection issue is open, it writes a self-contained
   tracking instruction on a new issue and fires a Claude Code session
   (the "Arke 開発" routine bound to this repository, API trigger, no
   schedule of its own) for that occurrence, then tracks the session to
   closure. The session rebases `psd-icon` onto the new tag — resolving
   conflicts by reading what the conflicting code means, keeping the fork
   invariants below — sets the fork version (scheme above), runs the
   fork regression tests, pushes, dispatches **fork-build**, and
   confirms the release is published, reporting the result on its issue.
3. **Build and publish (GitHub Actions).** **fork-build** first runs the
   fork regression tests — in `crates/app/src/tests/thumbnails.rs`,
   `design_files_show_the_thumbnail_they_carry` (psd/psb/ai keep their type
   icon in the grid, a PNG still gets its thumbnail) and
   `design_files_still_preview_the_thumbnail_they_carry` (the preview pane
   and Quick Look still show a design file's thumbnail); in
   `crates/app/src/tests/source_checks.rs`,
   `fork_patch_and_update_target_stay_in_place` (preview path untouched,
   update target and key still the fork's) and
   `fork_version_stays_in_the_forks_reserved_range` (the workspace version
   is the mapped fork version, and the changelogs' newest section agrees)
   — and publishes the signed release only if they pass. Installed copies
   then update themselves.

Fork invariants every rebase must keep:

- the `psd` / `psb` / `ai` exclusion on the grid design route in
  `crates/app/src/media.rs` (`MediaKey::at`), with the preview pane and
  Quick Look untouched;
- `release.toml` naming `kyto64/Arke` and the fork's minisign public key
  in `crates/app/src/update_sig.rs`;
- the fork regression tests above, adjusted only when upstream changes
  make an assertion factually wrong (with the reason recorded).

A human is needed only when an issue appears here:

- "fork-build is failing" — a test, the signing check, the build or the
  publish failed and nothing was published by that run.
- A tracking session reporting it is stuck (a conflict it cannot resolve
  by meaning, or a test failure it cannot attribute) — see the manual
  procedure below.

### Manual procedure (fallback, and what the tracking session does)

```sh
git fetch upstream --tags        # upstream = https://github.com/Koimsurai/Arke.git
git checkout psd-icon
git rebase v<new-version>        # e.g. git rebase v0.14.0
```

Conflicts, if any, are expected only around the design-thumbnail block in
`crates/app/src/media.rs` and the `design_files_show_the_thumbnail_they_carry`
test in `crates/app/src/tests/thumbnails.rs`; keep the `psd` / `psb` / `ai`
exclusion and keep that test's expected thumbnails empty. Also keep the
fork's `release.toml` repo and the fork key in `update_sig.rs` if upstream
changes either file.
After rebasing, set the fork version in `Cargo.toml` by the scheme above
(mapped upstream base, bumped past the previous fork release if needed),
add the matching changelog sections, and commit that as the release commit.
Then force-push the branch and run the **fork-build** workflow again; it
publishes a signed release of the new version, and installed copies update
themselves from it:

```sh
git push --force-with-lease origin psd-icon
```
