#!/usr/bin/env python3
"""Check that the fixes in this repo really start from the commits listed in TASKS.md.

    python3 check_bases.py

A patch records the git hash of every file before the change. This script asks the GitHub API for the
files of each listed commit and compares the hashes. It needs the network, but no login; if GITHUB_TOKEN
is set, it is used. The exit code is 1 if a file does not match.
"""
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def tasks():
    """(project, GitHub repo, commit) from the table in TASKS.md"""
    row = re.compile(r"^\| ([\w-]+) \| \[[^\]]+\]\(https://github\.com/([^/]+/[^/]+)/tree/([0-9a-f]{40})\)", re.M)
    return row.findall((ROOT / "TASKS.md").read_text())


def files_before(project):
    """{(path, short git hash)} of every existing file that a fix for this project changed"""
    found, path = set(), None
    for patch in ROOT.glob(f"step*/fixes/{project}-*.patch"):
        if not re.fullmatch(re.escape(project) + r"-[ABCD]s?\d", patch.stem):
            continue  # directus-requests is not directus
        for line in patch.read_text(errors="replace").splitlines():
            if line.startswith("diff --git a/"):
                path = line[len("diff --git a/"):].split(" b/")[0]
            m = re.match(r"index ([0-9a-f]+)\.\.", line)
            if m and path:
                if set(m[1]) != {"0"}:  # all zeros: a new file
                    found.add((path, m[1]))
                path = None
    return found


def upstream(repo, commit):
    request = urllib.request.Request(f"https://api.github.com/repos/{repo}/git/trees/{commit}?recursive=1")
    if os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(request, timeout=60) as answer:
        return {f["path"]: f["sha"] for f in json.load(answer)["tree"]}


bad = 0
for project, repo, commit in tasks():
    before, tree = files_before(project), upstream(repo, commit)
    wrong = sorted(p for p, h in before if not tree.get(p, "").startswith(h))
    bad += bool(wrong) or not before
    print(f"{project:18} {repo:28} {commit[:10]}  {len(before) - len(wrong)} of {len(before)} files match", *wrong)
sys.exit(1 if bad else 0)
