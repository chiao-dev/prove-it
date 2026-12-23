# prove-it

[English](README.md) | 繁體中文

規格驅動的 AI 開發流程：從一句需求開始，到一個附上驗證證據的 PR 為止。

AI 寫的程式和測試來自同一份理解，測試通過只代表兩者一致，不代表符合需求。prove-it 要求每個「正確」的判斷都有可重現的執行結果，讓你審核需求與結果，而不必逐行讀程式碼。

## 運作方式

| 階段 | 內容 | 誰負責 |
|---|---|---|
| 規格 | 起草規格並找出漏洞；兩個看不到程式碼的 agent 各自解讀，比對出歧義 | AI |
| **批准** | 閱讀白話說明頁，回答有歧義的選擇題 | **你** |
| 測試 | 依規格寫測試，確認實作前會失敗，審查後鎖定 | AI |
| 實作 | 只能改產品程式碼，不能改規格或已鎖定的測試 | AI |
| 驗證 | 依序執行腳本關卡、smoke test、AI 審查 | 腳本與 AI |
| 交付 | 推送功能分支、開 PR，附上證據表 | AI |
| **合併** | 確認證據後合併 | **你** |

中途遇到需要取捨的問題時，會在 PR 上列為「需要你決定」。

### 如何避免假性通過

| 風險 | 對策 |
|---|---|
| 測試沒有真正驗證行為 | 測試必須先在實作前失敗；事後再故意改壞程式，確認測試會發現 |
| 為了通過而放寬測試 | 規格與測試鎖定後以雜湊比對，變更必須重走流程 |
| 程式與測試一起誤解規格 | 由看不到程式碼的 agent 獨立解讀規格 |
| AI 審查誤報 | 每個問題都要附上可執行的重現方式，否則不採計 |

腳本關卡全部通過後，才會啟動耗用 token 的 AI 審查。

## 安裝

需要 [Claude Code](https://claude.com/claude-code)、Python 3（含 PyYAML），以及 `gh` 或 `glab`。

```bash
git clone https://github.com/chiao-dev/prove-it.git
./prove-it/scripts/setup.sh
```

`setup.sh` 會檢查相依工具並安裝 plugin。完成後請重新啟動 Claude Code。

## 開始使用

在專案目錄開啟 Claude Code，第一次使用先完成設定：

```
/prove-it:init
```

它會詢問測試、lint、smoke test 等指令，並寫入 `specs/pipeline.yaml`。之後就可以交付需求：

```
/prove-it:run 在設定頁加入深色模式開關
```

iOS 與 Android 專案另有範本，可在設定前套用：

```bash
./prove-it/scripts/init-project.sh ios <專案路徑>
```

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
