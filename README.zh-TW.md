# prove-it

[English](README.md) | 繁體中文

規格驅動的 AI 開發流程：從一句需求開始，到一個附上驗證證據的 PR 為止。

AI 寫的程式和測試來自同一份理解，測試通過只代表兩者一致，不代表符合需求。prove-it 要求每個「正確」的判斷都有可重現的執行結果，讓你審核需求與結果，而不必逐行讀程式碼。

## 運作方式

| 階段 | 內容 | 誰負責 |
|---|---|---|
| 規格 | 起草規格，找出漏洞與歧義 | AI |
| **批准** | 閱讀白話說明頁，回答有歧義的選擇題 | **你** |
| 測試 | 在實作前依規格寫好測試，審查後鎖定 | AI |
| 實作 | 只能改產品程式碼，不能改規格或已鎖定的測試 | AI |
| 驗證 | 依序執行腳本關卡、smoke test、AI 審查 | 腳本與 AI |
| 交付 | 推送功能分支、開 PR，附上證據表 | AI |
| PR review | 只拿到 diff 與規格的全新 agent 審查 PR，結果留言在 PR 上；內容未實跑重現，只供參考、不擋合併 | AI |
| **合併** | 確認證據後合併 | **你** |

規格沒有涵蓋到的問題會列在 PR 上：

- **需要你決定**：影響到高風險範圍，等你回答後才會繼續
- **合併即代表同意**：其他問題預設接受，不會擋下流程，請在合併前看過

### 依風險調整檢查

一般畫面、列表、設定等低風險需求走精簡流程。涉及權限、個資、金流、不可逆資料、資安或核心入口時，才執行全部檢查。無法判斷時，以高風險處理。

### 如何避免假性通過

| 風險 | 對策 | 適用範圍 |
|---|---|---|
| 測試沒有真正驗證行為 | 留下測試在實作前失敗的紀錄，逐條核對 | 高風險 |
| | 審查懷疑測試有漏洞時，故意改壞程式，確認測試會發現 | 全部 |
| 為了通過而放寬測試 | 規格與測試鎖定後以雜湊比對，變更必須重走流程 | 全部 |
| 程式與測試一起誤解規格 | 由看不到程式碼的 agent 獨立解讀規格 | 高風險 |
| AI 審查誤報 | 每個問題都要附上可執行的重現方式，否則不採計 | 全部 |

沒有執行的檢查會在證據表上標明，不會顯示成已通過。

腳本關卡全部通過後，才會啟動耗用 token 的 AI 審查。

## 安裝

需要：

- [Claude Code](https://claude.com/claude-code)
- git、Node.js、Python 3（含 PyYAML）
- `gh` 或 `glab`
- `eli5` skill，用來產生規格說明頁

```bash
git clone https://github.com/chiao-dev/prove-it.git
./prove-it/scripts/setup.sh
```

`setup.sh` 會安裝 plugin，並逐一詢問是否安裝缺少的項目。完成後請重新啟動 Claude Code。

## 開始使用

每個專案第一次使用時，先完成步驟 1 和 2。

**1. 準備專案檔案**

```bash
cp -n ./prove-it/templates/project-AGENTS.md.template <專案路徑>/AGENTS.md
./prove-it/scripts/init-project.sh ios <專案路徑>    # 或 android
```

`AGENTS.md` 說明專案的架構與規則，請依專案填寫。`init-project.sh` 會建立 `test-writer` 與 `rd-implementer` 兩個 skill，告訴 AI 這個技術棧如何寫測試與實作。其他技術棧沒有範本，需要自行在 `.claude/skills/` 建立這兩個 skill。

**2. 設定指令**

在專案目錄開啟 Claude Code，執行：

```
/prove-it:init
```

它會詢問測試、lint、smoke test 等指令，並寫入 `specs/pipeline.yaml`。

**3. 交付需求**

```
/prove-it:run 在設定頁加入深色模式開關
```

> **支援的測試框架：** 高風險流程需要解析測試輸出，目前只支援 Swift Testing 與 Vitest。使用其他框架（包括 Android 範本）時，高風險需求會停在測試階段。

## 指令

| 指令 | 用途 |
|---|---|
| `/prove-it:run <需求>` | 執行完整流程 |
| `/prove-it:init` | 設定專案 |
| `/prove-it:spec` | 只撰寫規格 |
| `/prove-it:test` | 依已批准的規格撰寫測試 |
| `/prove-it:implement` | 依已鎖定的測試實作 |
| `/prove-it:verify` | 執行關卡、smoke test 與審查 |
| `/prove-it:dashboard` | 產生證據表 |
| `/prove-it:runs` | 查看所有進行中的功能與進度 |
| `/prove-it:escape <描述>` | 登記上線後才發現的 bug，追查是哪一關漏掉 |

## 文件

- [流程規範](skills/workflow-orchestrator/SKILL.md)：每個階段的完整規則
- [量測與調整](docs/measurement.md)：關卡命中率、token 成本、模型設定
- [開發指南](docs/development.md)：專案結構、測試、發佈新版本

## 授權

[MIT](LICENSE)
