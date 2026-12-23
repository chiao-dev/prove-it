# 開發指南

## 專案結構

```
prove-it/
├── .claude-plugin/                 plugin.json(版本、指令)、marketplace.json
├── commands/                       slash commands,要在 plugin.json 的 commands 登記才會載入
├── skills/workflow-orchestrator/
│   ├── SKILL.md                    流程規範,唯一的依據
│   ├── PIPELINE.md                 簡介
│   └── references/                 規格範本、派遣 prompt
├── agents/                         各站 agent 的定義;實際用哪個模型看 scripts/gates/dispatch
├── scripts/
│   ├── gates/                      關卡腳本與測試
│   ├── bench/recall                審查召回率測試
│   ├── setup.sh                    安裝 plugin
│   └── init-project.sh             在專案套用範本
├── templates/                      AGENTS.md、CI、iOS 與 Android 範本
└── docs/
```

專案有兩份設定:`AGENTS.md` 給 AI 讀,`specs/pipeline.yaml` 給關卡腳本讀。

## 測試

```bash
scripts/gates/tests/run                      # 完整測試,約 4 分鐘
scripts/gates/tests/mutate --only runs       # 變異測試:故意改壞腳本,確認測試會發現
```

`mutate` 的驗收標準是**沒有存活的變異**,不是測試條數。使用時注意:

- 它會暫時改寫 `scripts/gates/` 下的檔案和 `scripts/bench/recall`,執行期間不要編輯或 commit
- 每個變異都會跑一次完整測試,全部跑完要很久。平常用 `--only`,交付前再全部跑一次
- `--only` 後面寫清單裡的短名,例如 `runs`、`_common.py`、`../bench/recall`。寫成 `scripts/gates/runs` 會選到 0 個變異,卻照樣回報成功;結果顯示 `0/0 被殺` 就是名稱寫錯
- 沒有 `--help`;不認得的參數會被忽略,直接開始執行

新增或修改關卡時:

- 「該擋的有擋」和「該過的有過」都要測
- 測試案例要能讓檢查失敗;用本來就會通過的輸入,證明不了檢查有效

## 試用開發中的版本

```bash
claude --plugin-dir <worktree>
```

只影響這次開啟的 session,並優先於已安裝的版本。

## 發佈新版本

安裝的是整合分支上的版本,會複製到 `~/.claude/plugins/cache`,切換本機分支不會影響它。

1. 在 PR 裡調高 `.claude-plugin/plugin.json` 的 `version`。沒有調高的話,已安裝的 plugin 不會更新
2. merge 後更新本機的 plugin,並確認運作正常:

   ```bash
   claude plugin marketplace update prove-it
   claude plugin update prove-it@prove-it
   ```

3. 打 tag

## 文件

- `README.md`(英文)與 `README.zh-TW.md`(中文)內容要一致,修改時一起更新
- `docs/` 與 `SKILL.md` 只維護中文版
