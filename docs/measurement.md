# 量測與調整

跑卡用不到,是人決定「這道關還該不該留、模型要不要換」時看的。

## 命中率:`runs --yield`

`dashboard` 每跑一次追加一筆到 `specs/_yield.jsonl`(append-only,跨功能累積):
每道關過或擋、需要注意的標籤、審查提出/證實幾條。`runs --yield` 彙整成「每道關擋下 / 跑過」,
**跑過 ≥5 次從沒擋過東西的會被點名** —— 那是問「它還該不該留」的時候。

- 每筆另記 `review_state`(G9/10 為什麼沒過:`upstream_red` 腳本或 smoke 沒過所以沒派、`not_dispatched`、
  `invalid_dispatch`、`stale` 審查過期、`findings_pending`、`pass`)與 `trigger`。舊紀錄沒有這兩欄,不回填
- `waivers` 記這次證據表套用的豁免(id、關、類別、時間),被豁免的關在 `gates` 記**沒過**(它確實擋了)。
  依關、依類別統計,同一筆豁免只算一次;**同一關 30 天內被豁免 ≥3 次會點名** —— 該檢討這關的規則了
- 每個「站 × 車道 × 起始模型」第一次就過的比例與升級率;**升級率超過 30% 會點名**,提示把那格調高一級
- **lite 砍過頭的訊號**:lite 卡的 G10 must_fix 平均條數(基準約 3)與 G10 重派次數明顯上升 → 把對應的關加回 lite

## 成本與時間:`runs --cost`

不另外記帳 —— 直接讀 Claude Code 自己留的 session 紀錄(`~/.claude/projects/<專案>/`),
依「卡 × 站 × 模型」列 input / output / cache 讀 / cache 寫:

- 同一則回應在紀錄裡會拆成好幾行、帶一樣的 usage,依 `(message.id, requestId)` 去重
- subagent 靠派遣的 `description`(`<站> <agent> <卡名>`)歸屬;主 session 看 `cwd` 在不在 `.worktrees/<卡>`,
  在根目錄的才用 status.json history 的時間區段。對不上的歸「未歸屬」,不猜;未歸屬佔比太高代表歸屬方法不可靠
- 紀錄格式不是公開介面:必要欄位缺了、或冒出新的 `*_tokens` 欄位,就報錯不算 0
- 訂閱制只記 token 數,不換算金額;不同模型吃額度的速度不同,跨模型比較要另外加權
- 紀錄會被 `cleanupPeriodDays`(預設 30 天)清掉,要留基準就把它調高
- 時間:每張卡 history 首筆到末筆的總長,與 `blocked_on: human` 區段的佔比

## 召回考題:`scripts/bench/recall`

換審查的模型、effort 或 prompt 之前與之後各跑一次,看還抓不抓得到當初那些 must_fix ——
「換便宜的模型審得一樣好」只能這樣驗。

```bash
scripts/bench/recall inventory --repo <專案> > q.json      # 盤點題目(不花 token)
scripts/bench/recall validate q.json [--setup "npm ci"]    # 原本的回歸測試:修正前要紅、修正後要綠(不花 token)
scripts/bench/recall run q.json --model fable --effort xhigh --setup "npm ci" --out r.json [--only <卡@樹>] [--limit N]
```

- `--setup` 在每棵新建的樹先跑一次。要裝依賴的專案一定要給:沒給的話 repro 只會因為缺依賴非零,整輪判定是假的。
  setup 失敗就直接停;結果的 config 會記下用了什麼
- 題目 = 歷史上 fixed 的 G10 must_fix,輸入是「修正前的樹 + 規格」(來自派遣時留的 `refs/pipeline/dispatch/…`);
  負樣本 = 派過 G10、零 must_fix 的乾淨卡
- 判定全機械:審查者每條 must_fix 交一條 repro,在修正前的樹上非零、修正後為零 → 命中;負樣本上非零 → 誤擋。
  測試假綠類不交 repro:改壞清單每一條由 `mutation … try` 在兩棵樹上各跑一次,修正前存活、修正後被殺 → 命中;任一邊判不了 → 判不準
- validate 判不成立(踢出分母)只有兩種:回歸測試真的跑了、修正前卻綠;修正後的樹本身不綠。
  驗不了的 —— 測試假綠類、回歸測試放在 `specs/` 底下、修正後的樹找不到那個檔 —— 標 null,照計入
- 一份輸入有多條已知 finding 時只數命中條數(上限 = 已知條數),不逐條對到是哪一條
- 審查者用 headless `claude -p` 跑 `agents/code-adversary.md`,隔離使用者層級的 hook 與 plugin;
  結果記 model、effort、prompt 版本(agent 定義 + bench prompt 的雜湊)與實際用到的模型
- 一次 G10 審查的 cache 讀取中位數約 4.8M token(用 fable 量的,有的方案要另外計費)—— 整輪要先確認再跑

## 漏網:`/prove-it:escape`

上線後才發現的 bug,講一句話,orchestrator 追查所屬卡、本該哪一關擋到、為何沒擋到,確認後用
`scripts/gates/escape add` 寫進 `specs/_escapes.jsonl`,自己一個小 PR。召回考題量「抓不抓得到已知的蟲」,
這裡量「哪些蟲根本沒被抓過」—— 兩個都要看。

- 嚴重度、本該擋到的關、為何沒擋到都是固定選項,才統計得出哪一類最常漏(`scripts/gates/escape list`)
- 追查不出來就填 `unknown`,不要猜;不是 pipeline 的卡造成的填 `--card none --why outside`

## 模型表

`config-check` 印出生效的「站 × 車道」模型表(預設在 `_config.DEFAULTS`,專案用 `pipeline.yaml` 的 `models` 覆寫)。
目前的預設是一次換掉 7 格的,每一站自己的過關率與升級率分得開,但整張卡的指標 —— 每張卡成本、證據表次數、
G10 must_fix 條數、漏網 —— 變差時分不出是哪一站。那時從最可疑的一格開始,在專案的 `pipeline.yaml` 寫回舊值,
每退一格跑幾張卡再看,不要一次全退。舊值:S3 lite fable、S4 第二個讀者 opus、S7 lite opus、S8 / S9c / S12 兩條車道都 opus。

S3 full 與 G10 的預設在 2026-12-23 從 fable 換成 opus:Fable 在有的方案要另外計費。召回考題只用 fable 量過,
**opus 還沒量** —— 漏網變多先懷疑這裡。要用 fable 的專案在 `models` 寫 `S3: {full: fable}`、`G10: {lite: fable, full: fable}`。

升級最高到 opus,不會自動用到 Fable。派遣一律走 `agents/` 底下的精簡定義 ——
實測開機費 `general-purpose` 31,554 token,`spec-reader`(零工具)3,137,差距九成是 tool schema。

