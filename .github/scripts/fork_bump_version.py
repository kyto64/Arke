# Set the fork version mechanically (kyto64/Arke, fork branch): Cargo.toml
# [workspace.package] and a new top section in each of the three changelogs.
# The format is pinned by the fork_version_stays_in_the_forks_reserved_range
# test (the newest changelog section must be the workspace version).
#
# Used by track-upstream (after rebasing onto a new upstream tag) and by
# fork-build (when the version it would publish is already released: the
# re-run moves on to the next fork version instead, issue #6).
#
#   fork_bump_version.py <fork version> <upstream version> <YYYY-MM-DD> [rebase|rebuild] [previous fork version]
import re
import sys

candidate, upstream, today = sys.argv[1], sys.argv[2], sys.argv[3]
reason = sys.argv[4] if len(sys.argv) > 4 else "rebase"
previous = sys.argv[5] if len(sys.argv) > 5 else ""
if reason not in ("rebase", "rebuild"):
    sys.exit("reason must be rebase or rebuild, not %r" % reason)

src = open("Cargo.toml", encoding="utf-8").read()
head, sep, rest = src.partition("[workspace.package]")
assert sep, "Cargo.toml has no [workspace.package]"
rest, n = re.subn(r'(?m)^version = "[^"]*"', 'version = "%s"' % candidate, rest, count=1)
assert n == 1, "no version line in [workspace.package]"
open("Cargo.toml", "w", encoding="utf-8").write(head + sep + rest)

if reason == "rebase":
    sections = {
        "CHANGELOG.md": ("Fixes",
            "- Fork build (kyto64/Arke, branch fork): rebased onto upstream v%s. "
            "The fork differences are unchanged (see FORK.md)." % upstream),
        "CHANGELOG.zh-TW.md": ("修正",
            "- Fork 建置（kyto64/Arke，分支 fork）：已 rebase 至上游 v%s。fork 的差異維持不變（見 FORK.md）。" % upstream),
        "CHANGELOG.zh-CN.md": ("修复",
            "- Fork 构建（kyto64/Arke，分支 fork）：已 rebase 至上游 v%s。fork 的差异保持不变（见 FORK.md）。" % upstream),
    }
else:
    sections = {
        "CHANGELOG.md": ("Fixes",
            "- Fork build (kyto64/Arke, branch fork): built again on upstream v%s, as a new version "
            "because v%s was released already. The fork differences are unchanged (see FORK.md)."
            % (upstream, previous)),
        "CHANGELOG.zh-TW.md": ("修正",
            "- Fork 建置（kyto64/Arke，分支 fork）：以上游 v%s 重新建置；v%s 已發布，因此以新版本發布。fork 的差異維持不變（見 FORK.md）。"
            % (upstream, previous)),
        "CHANGELOG.zh-CN.md": ("修复",
            "- Fork 构建（kyto64/Arke，分支 fork）：基于上游 v%s 重新构建；v%s 已发布，因此以新版本发布。fork 的差异保持不变（见 FORK.md）。"
            % (upstream, previous)),
    }
for name, (fixes, line) in sections.items():
    lines = open(name, encoding="utf-8").read().split("\n")
    idx = next(i for i, l in enumerate(lines) if l.startswith("## "))
    block = ["## %s (%s)" % (candidate, today), "", "### " + fixes, "", line, ""]
    lines[idx:idx] = block
    open(name, "w", encoding="utf-8").write("\n".join(lines))
print("fork version set to", candidate)
