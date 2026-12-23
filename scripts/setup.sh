#!/usr/bin/env bash
# Setup prove-it on a new machine.
#
# Usage:
#   ./scripts/setup.sh
#
# What it does:
#   1. Checks required tools (claude, git, node/npm, gh or glab, python3 + PyYAML);
#      for each missing one, asks whether to install it (default: no)
#   2. Moves old symlinks (~/.claude/{skills,commands,agents} → this repo) into a backup
#   3. Installs the pipeline as the Claude Code plugin prove-it@prove-it,
#      then checks the eli5 skill (S5 說明頁) the same way
#   4. Prints next steps for project-level AGENTS.md and memory

set -euo pipefail

CLAUDE_DIR="${CLAUDE_DIR:-$HOME/.claude}"
REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
BACKUP_DIR="$CLAUDE_DIR/backups/setup-$(date +%Y%m%d-%H%M%S)"
BACKUP_USED=0

backup_path() {
  # Move an existing path into BACKUP_DIR (created lazily so empty runs leave no folder).
  local src="$1"
  if [ "$BACKUP_USED" -eq 0 ]; then
    mkdir -p "$BACKUP_DIR"
    BACKUP_USED=1
  fi
  mv "$src" "$BACKUP_DIR/$(basename "$src")"
  echo "    Backed up: $src -> $BACKUP_DIR/$(basename "$src")"
}

echo "==> prove-it setup"
echo "    Repo:   $REPO_DIR"
echo "    Target: $CLAUDE_DIR"
echo ""

missing=0

ask_install() {
  # ask_install <名稱> <安裝指令>:互動終端機才問,預設不裝;不是終端機就只印指令。
  # 裝失敗只印訊息、回傳非零,不中斷 setup。
  local what="$1" cmd="$2" ans=""
  if [ ! -t 0 ]; then
    echo "    要裝 $what 請跑:$cmd"
    return 1
  fi
  read -r -p "    要裝 $what 嗎?($cmd)[y/N] " ans || ans=""
  case "$ans" in
    y|Y|yes|YES) ;;
    *) echo "    略過 $what"; return 1 ;;
  esac
  if bash -c "$cmd"; then
    return 0
  fi
  echo "    [FAILED] $what 沒裝成功(錯誤訊息見上);請手動處理"
  return 1
}

need_tool() {
  # need_tool <指令> <安裝指令>:有就印 ok;沒有就問要不要裝,沒裝成就記 missing
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "    [MISSING] $1"
    if ! ask_install "$1" "$2" || ! command -v "$1" >/dev/null 2>&1; then
      missing=1
      return 1
    fi
  fi
  echo "    [ok]      $1 ($(command -v "$1"))"
}

# 1. Check tool dependencies
echo "==> Checking tool dependencies..."
need_tool claude "brew install --cask claude-code" || true
need_tool git "brew install git" || true
need_tool node "brew install node" && need_tool npm "brew install node" || true
# 推 PR 用:GitHub 用 gh、GitLab 用 glab,有一個就好
if command -v gh >/dev/null 2>&1 || command -v glab >/dev/null 2>&1; then
  for tool in gh glab; do
    command -v "$tool" >/dev/null 2>&1 && echo "    [ok]      $tool ($(command -v "$tool"))"
  done
else
  echo "    (gh / glab 裝一個就好:GitHub 用 gh,GitLab 用 glab)"
  before=$missing
  if need_tool gh "brew install gh" || need_tool glab "brew install glab"; then
    missing=$before   # 不裝 gh、改裝 glab 也算齊
  fi
fi
# 關卡腳本讀 specs/pipeline.yaml 要 PyYAML
if need_tool python3 "brew install python"; then
  if python3 -c 'import yaml' 2>/dev/null; then
    echo "    [ok]      PyYAML"
  else
    echo "    [MISSING] PyYAML"
    pip_cmd="python3 -m pip install --user pyyaml"
    # Homebrew 等 PEP 668 受管的 Python(3.12+)拒絕一般 pip install;關卡腳本用 #!/usr/bin/env python3,
    # venv 接不上,只能裝進使用者目錄
    if python3 -c 'import os,sysconfig; raise SystemExit(not os.path.exists(os.path.join(sysconfig.get_path("stdlib"), "EXTERNALLY-MANAGED")))' 2>/dev/null; then
      pip_cmd="python3 -m pip install --user --break-system-packages pyyaml"
    fi
    ask_install PyYAML "$pip_cmd" &&
      python3 -c 'import yaml' 2>/dev/null || missing=1
  fi
fi
echo ""
if ! command -v claude >/dev/null 2>&1; then
  echo "    沒有 claude 就裝不了 plugin,先停在這裡。See README.md."
  exit 1
fi

# 2. 舊版是 symlink 進 ~/.claude;和 plugin 並存會載入兩份,搬進備份
for dst in "$CLAUDE_DIR/skills/workflow-orchestrator" "$CLAUDE_DIR/commands/workflow.md" \
           "$CLAUDE_DIR/commands/workflow" "$CLAUDE_DIR"/agents/*.md; do
  if [ -L "$dst" ] && [[ "$(readlink "$dst")" == "$REPO_DIR"/* ]]; then
    backup_path "$dst"
  fi
done

# 3. 裝成 plugin。裝的是 GitHub 上整合分支的那一版,複製進 ~/.claude/plugins/cache ——
#    這個工作樹怎麼切分支都不影響線上。換版本:plugin.json 的 version 調高、merge,
#    再跑 claude plugin marketplace update prove-it && claude plugin update prove-it@prove-it
#    開發中的分支用 claude --plugin-dir <worktree> 試,只影響那一個 session。
SOURCE="${WORKFLOW_MARKETPLACE:-$(git -C "$REPO_DIR" remote get-url origin)}"
# 不用 grep -q:它找到就提早結束,claude 還在寫就吃 SIGPIPE,pipefail 下整條判成沒找到
if claude plugin marketplace list 2>/dev/null | grep -x '  ❯ prove-it' >/dev/null; then
  echo "==> Marketplace already added: prove-it"
else
  claude plugin marketplace add "$SOURCE"
fi
plugin_status() {
  # plugin_status <名稱@marketplace | 名稱@>:每個符合的 plugin 印一行「名稱 enabled|disabled」,沒有就不印。
  # 完整名稱精確比對(prove-it@prove-it 不能吃到 …-dev);以 @ 結尾才比前綴(任一 marketplace 的 eli5)。
  # plugin list 也列停用的,要看 Status 行(同步 / 內建的顯示 ✔ loaded)。awk 讀完整份輸出不會讓
  # claude 吃 SIGPIPE;plugin list 失敗就當沒裝,不讓 set -e 默默結束 setup
  claude plugin list 2>/dev/null |
    awk -v p="$1" '$1 == "❯" {name = ((p ~ /@$/) ? index($2, p) == 1 : $2 == p) ? $2 : ""}
      name && /Status:/ {print name, (/✔ (enabled|loaded)/ ? "enabled" : "disabled"); name=""}' ||
    true
}
wf=$(plugin_status prove-it@prove-it)
if grep -q ' enabled$' <<<"$wf"; then
  echo "==> Plugin already installed: prove-it@prove-it"
elif [ -n "$wf" ]; then
  echo "    [DISABLED] prove-it@prove-it"
  ask_install "prove-it plugin(啟用)" "claude plugin enable prove-it@prove-it" || missing=1
else
  claude plugin install prove-it@prove-it
fi
echo "    (重啟 Claude Code session 才會載入;指令是 /prove-it:run、/prove-it:spec …)"
echo ""

# S5 說明頁用 eli5 skill 產
eli5=$(plugin_status eli5@)
if grep -q ' enabled$' <<<"$eli5"; then
  echo "==> eli5 skill already installed"
elif [ -n "$eli5" ]; then
  echo "    [DISABLED] eli5 skill(S5 說明頁用)"
  ask_install "eli5 skill(啟用)" "claude plugin enable ${eli5%% *}" || missing=1
else
  echo "    [MISSING] eli5 skill(S5 說明頁用)"
  ask_install "eli5 skill" "claude plugin install eli5 --marketplace anthropics/claude-plugins-community" || missing=1
fi
echo ""

echo "==> Done."
if [ "$missing" -eq 1 ]; then
  echo "    還有沒裝的東西(見上面 [MISSING] / [DISABLED]),裝好再跑一次 setup.sh。See README.md."
fi
if [ "$BACKUP_USED" -eq 1 ]; then
  echo "    Pre-existing paths were backed up to: $BACKUP_DIR"
  echo "    Delete that directory once you've confirmed the plugin works."
fi
echo ""
echo "Next steps:"
echo "  - For each project repo, copy and customize the template:"
echo "      cp $REPO_DIR/templates/project-AGENTS.md.template <repo>/AGENTS.md"
echo "  - Restore project memory (private repo):"
echo "      mkdir -p ~/.claude/projects/-Users-\$(whoami)-<project>"
echo "      git clone <your-private-memory-repo> ~/.claude/projects/-Users-\$(whoami)-<project>/memory"
echo "  - Restart Claude Code so it picks up the plugin."
