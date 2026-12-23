# Fork notes: kyto64/Arke (fork)

A personal fork of [Koimsurai/Arke](https://github.com/Koimsurai/Arke) (AGPL-3.0),
kept public so the source of the modified build is available, as the license asks.

## What is different

On branch `fork` (the default branch), currently based on upstream tag `v0.13.2`:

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

GitHub Actions → **fork-build** → Run workflow (on branch `fork`).
It builds the Windows x64 installer, signs every file with the fork key
(`cargo xtask publish`), and publishes a GitHub Release on this fork.
The setup exe is also attached to the run as the artifact
`arke-fork-setup-x64` (the portable exe as `arke-fork-portable-x64`).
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

## Following upstream (automated; Claude only for exceptions)

Day to day there is nothing to do, and the normal path involves no
Claude at all:

```
upstream Koimsurai/Arke releases vX.Y.Z
        |
        v
track-upstream (GitHub Actions, daily)
  1. detects the new stable tag, comparing upstream's own tags only —
     never this fork's v0.1xx.z release tags, which sort above them all
     (no new tag -> no-op; the fork release for the mapped version
     already exists -> no-op)
  2. rebases branch `fork` onto the tag
  3. sets the fork version mechanically (scheme above): Cargo.toml,
     Cargo.lock and a new top section in all three CHANGELOG*.md, as a
     `release(fork):` commit
  4. pushes with --force-with-lease and dispatches fork-build
        |
        v
fork-build (GitHub Actions)
  5. if the branch's version is released already (a re-run), moves on
     to the next fork version (above every existing release, normally
     patch + 1) with the same kind of `release(fork):` commit, pushed
     to the branch; existing releases are never touched
  6. runs the fork regression tests (below); only if they pass:
  7. builds, signs and publishes the GitHub Release
        |
        v
installed copies update themselves from this fork's releases
```

The rebase in step 2 is a plain `git rebase`. The only conflicts it
ever resolves mechanically are in the files whose version-owned parts
step 3 rewrites anyway: `Cargo.toml`'s version line and the version
lines of Arke's own crates in `Cargo.lock` (kept from the upstream side,
then overwritten; a dependency's version is never resolved this way) and
the three changelogs (both sides of a conflicting hunk are kept, then
the new section is prepended).

### Exceptions (this is where Claude comes in)

- A rebase conflict anywhere else: track-upstream aborts the rebase
  untouched, pushes nothing, and opens an issue titled
  "Arke 追従失敗: v…（競合）" listing the conflicted files and what
  changed on each side.
- A fork-build failure (a regression test, the signing check, the
  build, the publish): fork-build opens "fork-build is failing"
  (or comments on it if already open). Nothing was published.
- A track-upstream failure itself opens "track-upstream is failing".

Muse (fleet head) runs a daily check that watches those issues. When
one is open and no session is already on it, Muse writes a
self-contained exception-handling instruction on a new issue and fires
a Claude Code session (the "Arke 開発" routine bound to this
repository, API trigger, no schedule of its own). The session resolves
the conflict by reading what the conflicting code means — or diagnoses
and fixes the test/build failure — pushes, re-dispatches fork-build,
and confirms the release, reporting on its issue and closing the
failure issue. If the session cannot fix it either, it leaves the state
on the failure issue and Muse's daily check reports it to the owner.
A human is needed only after that point.

Fork invariants every rebase must keep (the fork-build gate tests
enforce the first three):

- the `psd` / `psb` / `ai` exclusion on the grid design route in
  `crates/app/src/media.rs` (`MediaKey::at`), with the preview pane and
  Quick Look untouched;
- `release.toml` naming `kyto64/Arke` and the fork's minisign public key
  in `crates/app/src/update_sig.rs`;
- the fork regression tests — in `crates/app/src/tests/thumbnails.rs`,
  `design_files_show_the_thumbnail_they_carry` (psd/psb/ai keep their
  type icon in the grid, a PNG still gets its thumbnail) and
  `design_files_still_preview_the_thumbnail_they_carry` (the preview
  pane and Quick Look still show a design file's thumbnail); in
  `crates/app/src/tests/source_checks.rs`,
  `fork_patch_and_update_target_stay_in_place` (preview path untouched,
  update target and key still the fork's) and
  `fork_version_stays_in_the_forks_reserved_range` (the workspace
  version is the mapped fork version, and the changelogs' newest
  section agrees) — adjusted only when upstream changes make an
  assertion factually wrong (with the reason recorded);
- the fork version staying in the reserved range (scheme above).

### Manual procedure (fallback, and what the exception session does)

```sh
git fetch upstream --tags        # upstream = https://github.com/Koimsurai/Arke.git
git checkout fork
git rebase v<new-version>        # e.g. git rebase v0.14.0
```

Conflicts, if any, are expected only around the design-thumbnail block
in `crates/app/src/media.rs` and the
`design_files_show_the_thumbnail_they_carry` test in
`crates/app/src/tests/thumbnails.rs`; keep the `psd` / `psb` / `ai`
exclusion and keep that test's expected thumbnails empty. Also keep the
fork's `release.toml` repo and the fork key in `update_sig.rs` if
upstream changes either file.
After rebasing, set the fork version in `Cargo.toml` by the scheme
above (mapped upstream base, bumped past the previous fork release if
needed), add the matching changelog sections, and commit that as the
release commit. Then force-push the branch and run the **fork-build**
workflow again; it publishes a signed release of the new version, and
installed copies update themselves from it:

```sh
git push --force-with-lease origin fork
```
