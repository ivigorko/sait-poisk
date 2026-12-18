"""Порядок выхода статей и ручной выбор до следующей публикации."""

import subprocess
from datetime import date
from io import BytesIO

import yaml


def blog_history(root):
    """Читаем только версии с изменениями статуса или закрепления, от старых к новым."""
    if not (root / ".git").exists():
        return

    def git(*args, data=None):
        return subprocess.check_output(["git", *args], cwd=root, input=data)

    log = git(
        "log",
        "--first-parent",
        "--diff-merges=first-parent",
        "--reverse",
        "--no-renames",
        "--raw",
        "--no-abbrev",
        "--format=%H",
        "-G",
        r"^(status|featured):",
        "--",
        "content/blog/*.md",
    )
    groups = []
    blobs = []
    for line in log.splitlines():
        if not line:
            continue
        if not line.startswith(b":"):
            groups.append([])
            continue
        change, path = line.split(b"\t", 1)
        oid, action = change.split()[-2:]
        groups[-1].append((path.split(b"/")[-1][:-3].decode(), action))
        if action != b"D":
            blobs.append(oid)
    if not blobs:
        return
    files = BytesIO(git("cat-file", "--batch", data=b"\n".join(blobs) + b"\n"))
    for group in groups:
        changes = {}
        for slug, action in group:
            if action == b"D":
                changes[slug] = None
                continue
            size = int(files.readline().split()[-1])
            raw = files.read(size).decode("utf-8-sig").replace("\r\n", "\n")
            files.read(1)
            meta = yaml.safe_load(raw.partition("\n---\n")[0]) or {}
            changes[slug] = (
                meta.get("featured") is True
                if meta.get("status") == "published"
                else None
            )
        yield changes


def order_posts(items, history):
    """None означает отсутствие публикации, True и False хранят выбор редактора."""
    published = {}
    flags = {}
    selected = None
    current = {item["slug"]: item.get("featured") is True for item in items}

    def apply(changes, revision):
        nonlocal selected
        new = {
            s for s, flag in changes.items() if flag is not None and s not in published
        }
        pins = [s for s, flag in changes.items() if flag and not flags.get(s)]
        if new:
            selected = None
        elif pins:
            selected = min(pins)
        elif selected in changes and not changes[selected]:
            selected = None
        for slug, flag in changes.items():
            if flag is None:
                published.pop(slug, None)
            else:
                published.setdefault(slug, revision)
            flags[slug] = flag

    revision = 0
    for revision, changes in enumerate(history, 1):
        apply(changes, revision)
    # Учитываем ещё не опубликованные на GitHub изменения в локальном просмотре.
    apply(current, revision + 1)
    items.sort(
        key=lambda i: (
            i["slug"] != selected,
            -published[i["slug"]],
            -date.fromisoformat(i["date"]).toordinal(),
            i["slug"],
        )
    )
