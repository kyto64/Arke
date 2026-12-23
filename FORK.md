# Fork notes: kyto64/Arke

A personal fork of [Koimsurai/Arke](https://github.com/Koimsurai/Arke) (AGPL-3.0),
public so that the source of the modified build is available, as the license asks.

This file holds what the code can't tell: what was agreed, why, and what must not
change. How things work is in the code, the tests and the workflows named here. For
the fork's whole difference from upstream:

```sh
git fetch https://github.com/Koimsurai/Arke.git main
git diff FETCH_HEAD...fork
```

## What is different, and why

**Design files keep their type icon.** Photoshop (`.psd`, `.psb`) and Illustrator
(`.ai`) files show the icon of their type, not a picture of their content, so that a
design file can be told apart from the PNG exported from it when both sit in one
folder under the same name. Upstream shows the picture on purpose and has no setting
per file type, which is why this is a fork and not a request to upstream.

- It applies to the icons/grid view, the image shown while dragging, and the recycle
  bin's list. All three get their picture from `MediaKey::at`
  (`crates/app/src/media.rs`).
- The preview pane and Quick Look are not changed: they still show the content.
- Other types are not changed, `.epub` and the PNG next to the design file included.
- What counts is the result, not the place in the code: if upstream adds another way
  for these types to get a picture in one of these three places, it is excluded too.

**Updates come from this fork.** `release.toml` names this repository, and
`crates/app/src/update_sig.rs` holds the fork's own public key. A copy installed from
here updates itself from here, and can't install upstream's builds as an update, nor
the other way round.

**Publishing never replaces a file** (`cargo xtask publish`, `tools/xtask`). See
"Releases".

## Version numbers

Upstream `X.Y.Z` is released here as `X.(Y+100).Z`: 0.13.2 became 0.113.2. If that
version is taken, the last number goes up until it is above every fork release.

- The updater only orders plain `X.Y.Z` versions within a channel. A pre-release
  suffix would put a release in another channel, and build metadata is ignored, so
  neither can mark a fork release.
- A fork version must be above every fork release before it, or installed copies are
  not offered it. It must never equal an upstream version, or the tags collide.
- The range assumes that upstream doesn't reach minor version 100.
- The fork's tags sort above all of upstream's. Anything that asks for upstream's
  version must read upstream's tags only.

`.github/scripts/fork_bump_version.py` sets the version everywhere it is written.

## Releases

- Only Windows x64 is published.
- Nothing is published unless the fork's regression tests pass (the gate in
  `.github/workflows/fork-build.yml`).
- A published release is never changed: no file replaced, added or removed. Someone
  may have it already. (A release still in draft, from a run that stopped halfway, is
  completed.)
- Running fork-build again for a version that is out therefore moves the branch on to the
  next version by itself and publishes that. Windows builds are not reproducible: the same version built again comes out
  with other bytes.
- For the same reason, `cargo xtask publish` stops when a release has a file of the
  same name with other bytes. That guard is not to be weakened to make a run pass.
- Upstream's `release.yml` is not used.

### Installing

- The setup exe is what is handed out. Automatic update checks stay on: that is how
  new versions arrive.
- The installer has the same identity (`AppId`) as upstream's, so Windows takes the
  fork and the official Arke for one app. They can't be installed side by side: one
  installs over the other. Settings are shared and carry over.

### The signing key

The secret key is never committed, and where it is kept is not written down here.

- **Replacing it**: first publish a release, signed with the old key, that has both
  public keys built in (`KEYS` in `update_sig.rs` takes several). Sign with the new key
  only after installed copies have that release, and drop the old public key some
  releases later. A copy that skipped the release with both keys must be installed
  again by hand.
- **If it is lost**: installed copies accept nothing signed with another key, so
  updates can't bring them a new one. Make a new key, publish a release with it, and
  install that by hand on every machine. The signature check is not to be bypassed.

## Following upstream

`track-upstream` runs daily and follows upstream's newest stable tag; `fork-build`
publishes the result; installed copies update themselves. The normal path needs neither
Claude nor a person.

The branch `fork` is rebased and force-pushed each time. Work goes straight to it, without
pull requests.

**What may be resolved mechanically**: only conflicts in what the version step rewrites
right afterwards, that is, the version line in `Cargo.toml`, the version lines of Arke's
own crates in `Cargo.lock` (never a dependency's), and the three changelogs. Any other
conflict is resolved by reading what both sides mean, never by guessing.

### When it fails

Not having caught up with upstream's newest tag is a failure, and a failure opens an
issue:

| Issue | Meaning |
|---|---|
| `Arke 追従失敗: v…（競合）` | A conflict that needs reading. Nothing was pushed. |
| `track-upstream is failing` | The fork has not caught up for any other reason, which the issue gives. |
| `fork-build is failing` | A test, the signing check, the build or publishing failed. |

Muse, the owner's coordinating agent, checks for these issues daily and starts a Claude Code session (the "Arke 開発"
routine) with instructions on an issue. The session fixes the cause, pushes, runs
fork-build, confirms the release and closes the failure issue. If it can't, it writes
down where things stand, and Muse takes it to the owner. The routine is also used for
other work on this repository.

After a rebase by hand, set the version with `fork_bump_version.py`, push with
`--force-with-lease`, and start fork-build on `fork` by hand: track-upstream only does
these for a rebase of its own.

**Not detected**: GitHub Actions itself not running. No workflow can report that, and it
is rare enough to accept. GitHub can disable workflows on a fork while the settings and
the API still say they are enabled; starting one then fails with
`Actions has been disabled for this repository`. The button to enable them again is on
the Actions tab.

### What every rebase must keep

- Everything under "What is different" and the version range.
- The fork's regression tests: the ones fork-build's gate runs. An expectation is
  changed only when upstream made it factually wrong, with the reason recorded.

## What not to do

- Don't change upstream's files or documents beyond what the differences above need. Each such
  change is a conflict waiting for the next rebase. Fork-only text and scripts go in
  files of the fork's own.
- Don't turn off upstream's scheduled `ci` to silence it. It passes here too; what it finds is
  fixed.
- Don't keep a map of the code or of the difference in a document. The commands at the top show
  it as it is.
