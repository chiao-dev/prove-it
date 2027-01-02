"""pr-review(S12½)的狀態檔與 S13 那句話;pr-review 與 runs 共用。

狀態放 git 目錄(不放 evidence):不弄髒工作樹,worktree 移除時一起消失。
路徑一律從規格位置推,runs 常從主 checkout 對 linked worktree 的規格下指令。
"""

from __future__ import annotations

import json
import pathlib
import subprocess

from _common import integration_branch, repo_root, write_json
from _state import branch_fingerprint

GIT_TIMEOUT = 30


def git_text(root: pathlib.Path, *args: str, timeout: int = GIT_TIMEOUT) -> str:
    """git 的 stdout(去掉結尾換行);任何失敗都是 RuntimeError。"""
    try:
        proc = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, errors="replace",
                              timeout=timeout)
    except (subprocess.TimeoutExpired, OSError) as exc:
        raise RuntimeError(f"git {args[0]}: {exc}") from exc
    if proc.returncode != 0:
        raise RuntimeError(f"git {args[0]}: {proc.stderr.strip()[:200] or f'exit {proc.returncode}'}")
    return proc.stdout.rstrip("\n")


def locate(spec_path: pathlib.Path) -> tuple[pathlib.Path, pathlib.Path]:
    """(worktree 根, state.json 的絕對路徑)。"""
    spec_path = spec_path.resolve()
    root = repo_root(spec_path.parent).resolve()
    rel = f"pr-review/{spec_path.parent.name}/state.json"
    return root, pathlib.Path(git_text(root, "rev-parse", "--path-format=absolute", "--git-path", rel))


def load(path: pathlib.Path) -> dict:
    """沒有狀態檔 → {};讀不懂 → ValueError / OSError。"""
    if not path.exists():
        return {}
    data = json.loads(path.read_text())
    if not isinstance(data, dict) or not isinstance(data.get("state"), str):
        raise ValueError("內容不是預期的格式")
    return data


def save(path: pathlib.Path, state: str, **fields) -> None:
    write_json(path, {"state": state, **fields})


def fingerprint(root: pathlib.Path) -> str:
    """本卡自己的改動(HEAD 版本):併 main、只改 evidence 或 policy.yaml 都不變。"""
    return branch_fingerprint(root, git_text(root, "rev-parse", "HEAD^{tree}"), integration_branch(root))[0]


def s13_note(spec_path: pathlib.Path) -> str:
    """接在 S13 狀態文字後面的那段。review 不擋 merge,所以任何問題都只能變成 ⚠,不能丟例外。"""
    try:
        root, path = locate(spec_path)
        state = load(path)
        if not state:
            return "⚠ 沒跑 PR review"
        kind, reason = state["state"], state.get("reason")
        if kind not in ("posted", "post_failed"):
            return "⚠ PR review 沒做完" + (f":{reason}" if reason else "")
        count = f"必修 {state['must_fix']} 條"
        if state.get("unverified_must_fix"):
            count += f";另有 {state['unverified_must_fix']} 條必修主張證據對不上"
        # 舊狀態檔沒有 review_ran,只有明確的 False 才算沒跑起來
        not_run = "/code-review 沒跑起來 · " if state.get("review_ran") is False else ""
        if kind == "post_failed":
            note = f"⚠ review 留言沒貼上:{reason} · {not_run}{count}"
        elif not_run:
            note = f"⚠ PR review 沒做完:{not_run}{count} {state['url']}"
        else:
            note = f"PR review:{count} {state['url']}"
        try:
            if fingerprint(root) != state.get("fingerprint"):
                note = f"⚠ review 審的是舊版 · {note}"
        except RuntimeError as exc:
            note = f"⚠ 判斷不出 review 是不是舊版({exc}) · {note}"
        return note
    except Exception as exc:  # noqa: BLE001
        return f"⚠ PR review 狀態讀不出來:{exc!r}"
