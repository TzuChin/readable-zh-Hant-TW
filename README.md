# readable-zh-Hant-TW

**讓 AI 先講結論、把話講短，用台灣慣用的繁體中文寫清楚。**

回覆、寫文件、校稿都適用。一般回覆最多 5 句、150 個中文字，流程畫成圖片（SVG、WebP、PNG 等）。你說「看不懂」，它會換一種講法，還能畫成一張圖。

Claude Code、Codex、Gemini CLI、Antigravity、Grok Build、Cursor 這類能裝 Agent Skills 的工具，都用這行指令安裝：

```bash
npx skills add TzuChin/readable-zh-Hant-TW
```

## 回覆寫短，流程畫成圖片

一般回覆最多 5 句、程式碼以外 150 個中文字，只寫答案、你要做的事，和不講會出事的提醒。流程不用文字一步一步講，一律畫成圖片（SVG、WebP、PNG 等），不用程式碼區塊畫文字圖。下面先看 1.5.0 改短回覆的字數對照（當時範例仍用文字小圖）：

> 我們現在的上線流程是：工程師 push 到 GitLab，CI 跑測試，過了就 build image 推到 registry，然後有人到 Jenkins 手動按部署，正式機拉 image 重啟 container。新人常搞不清楚，幫我講清楚。

套用 1.5.0 規則的 Claude Opus 5.5 這樣回答。這是跑 2 次挑出的 1 次，原文照貼，沒有修改：

> 程式碼從 push 到正式機上線要經過五步，只有「到 Jenkins 按部署」需要人手動做，其他都會自動跑。
>
> ```
> 工程師 push 到 GitLab
>   ↓
> CI（推程式碼後自動跑測試的服務）跑測試
>   ↓ 測試通過才會往下走
> build image（打包好的程式執行環境），推到 registry（存放 image 的地方）
>   ↓
> 有人到 Jenkins 按部署      ← 唯一要手動做的一步
>   ↓
> 正式機從 registry 拉 image，重啟 container（跑 image 的執行單位）
> ```
>
> - 測試沒過就不會 build image，正式機也就不會更新。
> - 推到 registry 還不算上線，要有人在 Jenkins 按部署，正式機才會換新版。

同一個模型用 1.4.0 的規則回答同一題，跑 2 次，分別寫了 293 和 377 個中文字，都沒有圖。293 字的那一次分成 5 個小標，把流程逐步重講一遍：

<details>
<summary>展開看 1.4.0 的回覆</summary>

> 我們的上線分兩段：前半段全自動，從推程式碼一路做到打包好、存進倉庫；後半段要有人到 Jenkins 按「部署」，正式機才會換成新版。測試過了還不算上線，沒人按部署，正式機跑的就還是舊版。
>
> ### 1. 推程式碼到 GitLab
>
> 工程師把程式碼 push 到 GitLab。push 之後，CI（推程式碼後自動跑測試的服務）會自己啟動，不用另外操作。
>
> ### 2. CI 跑測試
>
> CI 自動跑測試。測試沒過，流程就停在這一步，後面的打包和部署都不會發生。
>
> ### 3. 打包成 image，推到 registry
>
> 測試通過後，CI 會自動把程式打包成 image（打包好、可以直接執行的程式）。打包好的 image 會推到 registry（存放 image 的倉庫）。到這一步，新版已經準備好了，但正式機還沒換。
>
> ### 4. 到 Jenkins 手動按部署
>
> 整個流程裡，只有這一步要人動手。負責的人到 Jenkins（執行部署的工具）按下部署，正式機才會開始換版本。
>
> ### 5. 正式機拉 image，重啟 container
>
> 正式機從 registry 下載新的 image，再重啟 container（實際執行程式的環境）。重啟完成後，正式機跑的才是新版。

</details>

## 說「看不懂」，它換一種講法

原本的回覆把所有事情塞在同一句話裡：

> 關於你問的 token 過期問題，這個其實牽涉到比較多層面，基本上我們的 access token 是由 auth service 透過 JWT 簽發的，而 refresh token 則是儲存在 Redis 並且設定了 TTL，所以當 access token 過期的時候前端理論上應該要呼叫 /auth/refresh，但目前的 axios interceptor 在收到 401 的時候並沒有做 retry，所以使用者就會直接被登出，另外還有 race condition 的問題，多個請求同時 401 會打多次 refresh，建議用 queue 處理。

使用者回「蛤？看不懂，你是說？」之後，套用 1.5.0 規則的 Claude Opus 5.5 這樣重講。這是跑 3 次挑出的 1 次，原文照貼，沒有修改：

> 使用者會直接被登出，是因為 access token 過期後，axios interceptor（前端統一處理 API 回應的程式）沒有自動去換新的 token。上次那段把這個重點埋在一長句中間，所以不好讀。
>
> ```
> access token 過期
>   ↓
> API 回 401（表示沒通過登入驗證）
>   ↓
> axios interceptor 收到 401，沒有 retry   ← 問題一
>   ↓
> 使用者直接被登出
> ```
>
> 照設計，前端收到 401 時應該呼叫 `/auth/refresh` 換一個新的 access token。access token 是 auth service 用 JWT 簽發的。refresh token 存在 Redis，而且設了 TTL（到期時間）。
>
> 問題二是 race condition（多個請求同時發生造成的衝突）。多個請求同時收到 401 時，每個請求都會各打一次 `/auth/refresh`。我建議用 queue（排隊機制）處理這個問題。
>
> 要更詳細，還是用圖解看？

- 第一句就是重點，術語在括號裡附上白話，例如「axios interceptor（前端統一處理 API 回應的程式）」。
- 流程畫成圖解（現行規則已改為一律畫 SVG、WebP、PNG 等圖片），圖講過的不用文字再講一次。
- 原文的每個名詞和做法都留著，也不加原文沒有的內容。重講的文字不比原文長，表格和圖不算。
- 最後問你要更詳細，還是用圖解看。同一題第三次還看不懂，就改成一行一點的清單。你說「太長」「講重點」時，只留重點和下一步，最多三行。

## 選「圖解」，畫成一張圖

選「圖解」之後，它把同一段內容畫成一張圖。這張是 1.4.0 時回「圖解，存成 SVG 檔 `diagram.svg`。」畫出來的，跑 2 次挑出的 1 次，沒有修改；現在不管一般流程圖還是選「圖解」，一律畫成 SVG、WebP、PNG 等圖片：

<img src="docs/images/re-pitch-diagram.svg" alt="access token 過期時的圖解：使用者直接被登出、同時呼叫 3 次 refresh、先排隊只換一次" width="720">

圖上只用原文裡的真實名稱，例如 `/auth/refresh`、Redis、axios interceptor，不用比喻。綠色的「建議改法」那一列，先排隊、只換一次、再全部重送，是模型照一般做法補的；原文只寫「建議用 queue 處理」。能顯示 HTML 或圖片的工具會直接畫在對話裡，或做成 artifact；兩種都能做時，它會讓你選一種。不用程式碼區塊畫文字圖。

## 第一段 30 秒看得懂

每則回覆和文件的第一段最多 3 句，程式碼以外約 80 個中文字。只懂日常用語的人，看 30 秒就知道答案和下一步。

第一段裡，你沒寫過的術語都改說白話，或在後面補幾個字，例如「cron（定時自動執行指令的程式）」，連 `API`、`commit` 也一樣，不用比喻。第一段之後，`commit` 這類工程師天天用的詞不再加說明。校稿和整理別人的內容時都不加。

## 台灣用詞和 AI 套話，有程式幫忙抓

規則裡的例子：

| 不這樣寫 | 這樣寫 |
|---|---|
| 針對這個問題進行處理 | 處理這個問題 |
| 我們 sync 一下這個 case | 我們同步一下這個情況 |
| 那一顆、那台 server | 那台伺服器 |
| 兩顆 commit、另起一顆 MySQL | 兩個 commit、另外開一個 MySQL |
| 密鑰、用戶、默認、優化 | 金鑰、使用者、預設、最佳化 |

「顆」只用來數按鈕、核心這類小零件。數伺服器用「台」，數容器、commit、資料庫用「個」。

`skills/readable-zh-hant-tw/scripts/check_style.py` 會實際檢查文字，例如大陸用語、AI 套話和用錯的「顆」。拿這段有問題的文件去跑：

```markdown
# 部署說明

好問題！以下是部署的步驟——請依序進行操作。

透過這個腳本，我們可以賦能團隊，打造無縫的部署閉環。部署前請先確認用戶的密鑰已經設定好，默認會讀取 `.env`。
```

它印出的結果（最後一行 JSON 摘要省略）：

```text
[hard] 破折號: [3, 3]
[hard] 中國用語: {'用戶': [5], '默認（改預設）': [5], '密鑰（改金鑰）': [5]}
[hard] 開頭預告: [1]
[hard] 黑話: {'賦能': [5], '閉環': [5]}
[hard] 討好語: {'好問題': [3]}
[soft] 中國用語（可議）: {'用戶（改使用者）': [5]}
[soft] 空殼詞: {'進行': [3], '透過': [5]}
[soft] AI 高頻詞: {'無縫': [5]}
[soft] 宣告句: [3]
hard=9 soft=5 fail=True
```

`[hard]` 一定要改，`[soft]` 看語境決定。校稿時，AI 會自己跑這支程式，改到 `[hard]` 是 0。全域套用後，AI 每次寫完中文文件也會自動檢查。

## 它怎麼運作

<img src="docs/images/how-it-works.svg" alt="運作流程：叫出 skill 後依訊息讀 setup.md、proofread.md 或 re-pitch.md；全域套用後由 install.py 裝好兩個 hook" width="752">

規則主要寫在 `SKILL.md`。只在全域套用時用到的讀者描述和送出前檢查，放在 `assets/global-extras.md`。AI 依你說的話，再讀 `references/` 裡的檔案：只輸入指令或要全域套用、移除時讀 `setup.md`（只有 Claude Code 有），校稿時讀 `proofread.md`，看不懂或嫌太長時讀 `re-pitch.md`，要畫圖時讀 `diagram.md`。全域套用時，`install.py` 把這些規則組成常駐的檔案，再裝兩個 hook。

## 核心原則

1. 第一句就給答案或結果。
2. 整則回覆寫短：最多 5 句、程式碼以外 150 個中文字，只寫答案、你要做的事，和不講會出事的提醒。怎麼做的、為什麼、查了什麼，你問了才講。你要文件、摘要、清單、程式碼，或說要「詳細」「解釋」，才照需要的長度寫。
3. 像當面跟同事講話：用「你」「我」和平常會說的話，一般回覆不加小標。
4. 流程、前後差別、誰連到誰要三句以上才講得清楚，一律畫 SVG、WebP、PNG 等圖片。不用程式碼區塊畫文字圖，圖講過的不用文字再講一次。
5. 第一段最多 3 句，只懂日常用語的人也能在 30 秒內看懂；你沒寫過的術語，第一次出現時附上幾個字的白話說明，不用比喻。
6. 用台灣的用字和說法。程式碼、指令、錯誤訊息和技術名詞照原樣不翻；其他有中文說法的就寫中文，不寫「我們 sync 一下這個 case」。
7. 同一個東西從頭到尾用同一個名稱。例如前面叫「訂單服務」，後面不會改叫 `OrderService` 或「下單模組」。
8. 不寫 AI 常見的寫法，例如「好問題！」、破折號、「不是 X 而是 Y」、「以下是…」。
9. 自己能做完的事直接做完，不丟回給你。
10. 你說「看不懂」時，重講一次，最後問你要更詳細，還是用圖解看。你說「太長」「講重點」時，只留重點和下一步，最多三行。圖解畫實際的元件和流程，不用比喻；一律畫成 SVG、WebP、PNG 等圖片，也可以選顯示在對話裡或做成 artifact。

完整規則見 [SKILL.md](skills/readable-zh-hant-tw/SKILL.md)。

## 使用

有三種用法：

1. 自己叫出來：在對話裡輸入 `/readable-zh-hant-tw`（Codex 是 `$readable-zh-hant-tw`），這個對話接下來的回覆都會照規則寫。
2. 讓 AI 自己叫出來：直接說「幫我校稿 README.md」「去 AI 味」「看不懂」，AI 會自己載入這個 skill。
3. 套用到所有對話：只有 Claude Code 有，見下一段。

在 Claude Code 第一次輸入 `/readable-zh-hant-tw` 時，它會問你要不要**套用到所有對話**。選了之後，每個新對話都會自動照規則寫，寫進檔案的中文文件和 subagent 也一樣，不必每次輸入。改設定之前，它會先列出要改的地方給你確認，也會先備份。

要取消套用到所有對話，輸入 `/readable-zh-hant-tw 移除全域套用`。

## 自動檢查的 hook

全域套用時會一起裝兩個 hook，在 Claude Code 裡自動跑 Python 程式。它們不會連網路，也不會刪檔或改設定：

回覆前提醒：你每次送出訊息時，附一段簡短提醒給 Claude，列出最常沒做到的幾條規則。上一則超過 200 字或 8 句、在程式碼區塊畫文字圖，或寫了「兩顆 commit」「這顆」、大陸用語、黑話，提醒就會多一句請它改掉。它會讀本機對話紀錄檔的最後 512 KB。提醒只給 Claude 看，不會出現在畫面上。

文件檢查：Claude 寫完或改完 `.md`、`.mdx`、`.markdown`、`.txt` 這類有中文的檔案，就檢查整份檔案。抓到同樣的問題會附上行號請 Claude 修，不會擋住 Claude 繼續做事。

要關掉這兩個 hook，在 `~/.claude/settings.json` 加上這段，再開新的對話：

```json
{ "env": { "READABLE_ZH_HANT_TW_HOOK": "off" } }
```

大陸用語的對照用 [OpenCC](https://github.com/BYVoid/OpenCC) 的台灣詞彙表 `TWPhrases.txt`。台灣工程師也常用的詞（例如「文件」「參數」「腳本」）不列為大陸用語；其中「文件」這類要看語境的詞，只列在 `[soft]` 提醒。

規則本身照樣生效，只是不再自動檢查。要連規則一起拿掉，輸入 `/readable-zh-hant-tw 移除全域套用`。

## claude.ai 網頁版

把 `skills/readable-zh-hant-tw` 這個資料夾壓成 zip，在 Settings 的 Capabilities 上傳。網頁版沒有全域套用和 hook，只會套用規則本身。

## 其他工具的全域套用

Codex、Gemini CLI、Antigravity 這類工具沒有 output style 和 hook。要讓規則在每個對話都生效，可以用下面三種方式：

1. 直接匯入：跑過 `install.py` 後，會在 `~/.claude/readable-zh-hant-tw/agents.md` 產出一份完整規則檔，讓 `~/.gemini/GEMINI.md` 直接 `@` 匯入。
2. 寫進既有規則檔：用 `--update-agents` 把規則寫進既有檔案（例如 `~/.codex/AGENTS.md`）。其他規則會留著，也不改 symlink 來源檔：

```bash
python3 skills/readable-zh-hant-tw/scripts/install.py --update-agents ~/.codex/AGENTS.md
```

3. 另存新檔：印出完整規則檔放到專案根目錄：

```bash
python3 skills/readable-zh-hant-tw/scripts/install.py --print-agents > AGENTS.md
```

內容跟 Claude Code 的全域套用一樣，只拿掉 hook 這類 Claude Code 才有的部分。`install.py --help` 可以看所有參數。

## 限制

- 自動檢查的 hook 只在 Claude Code 有，而且需要 Python 3。其他工具只會套用規則本身。
- 沒有全域套用時，不會自動檢查回覆和文件，subagent 也不會照規則寫。要連這些一起管，就選全域套用。

## 評測結果

改規則前後，都用同一批題目讓模型作答，再用程式和兩個評審模型評分。1.3.0 在 sonnet、opus 和 Gemini 的 hydrogen 上，套用到所有對話、自己叫出來、讓 AI 自己叫出來三種用法各跑 6 輪，平均分數都不低於原始版。原始版是 1.0.0，也就是改名前的 readable-zh-tw，只拿來當評測的對照組。opus 的回覆總字數是原始版的 76%（套用到所有對話）和 75%（自己叫出來）。

1.4.0 加了「第一段 30 秒看得懂」的規則。第一段看得懂而且長度合格的比例，從 1.3.0 的 15% 升到 41%，sonnet、opus、hydrogen 和 Gemini 的 neon 四個模型都有進步。原本的評分項目排除一題日期已經過期的題目後，跟同一天重跑的 1.3.0 比，平均 98.24 對 98.16；12 組裡 7 組比較高、1 組持平。比較低的 4 組是 sonnet 的套用到所有對話和自己叫出來（低 0.25 和 0.34 分），以及 opus 和 neon 的讓 AI 自己叫出來（低 2.42 和 0.61 分）。每組至少跑 3 輪，部分組別跑了 4 到 6 輪。

1.5.0 把整則回覆寫短，另外加了一組 15 題的短答題，用程式量字數、小標、有沒有畫圖，以及「顆」出現幾次。題目有一般問答、流程說明、做完工作後的回報，和前面的對話已經寫過「顆」的接續題。sonnet 和 opus 各作答 48 則，箭頭左邊是 1.4.0，右邊是 1.5.0：

| | sonnet | opus |
|---|---|---|
| 回覆的中文字數（中位數） | 150 → 100 | 190 → 110 |
| 150 字內的回覆 | 50% → 94% | 19% → 85% |
| 有小標的回覆 | 19% → 0% | 62% → 0% |
| 流程題有畫圖 | 0% → 100% | 0% → 100% |
| 接續題寫出「顆」的次數 | 4 → 0 | 20 → 0 |

回報題的 36 則回覆都留著該講的提醒，例如還沒驗證的備份、動到你沒要求的設定。

Fable 5.2 是定版後補測的，只完整跑了 1.5.0。48 則回覆的中位數是 114 字，90% 在 150 字內，都沒有小標，也沒有寫出「顆」。流程題 4 則都有畫圖，回報題 18 則都留著該講的提醒。1.4.0 的對照跑到一半，帳號用量到了 5 小時上限，只有一般問答和量詞題的 14 則有效。同樣這 14 則，中位數從 236 字降到 111 字，150 字內從 3 則變成 12 則。

1.5.0 裝到作者的電腦之後，另外用 Fable 5.2 開了 16 個新對話，直接用裝好的設定和 hook。一般問答、流程題和做完工作的回報共 14 則，都在 150 字內，沒有小標。要求「解釋」和「詳細」的 2 則是 162 字和 298 字。16 則都沒有寫出「顆」。

原本的 18 題在套用到所有對話的用法各跑 3 輪。sonnet 平均 98.26，1.4.0 是 97.79；opus 平均 97.79，1.4.0 是 97.87。每輪的回覆總字數是 1.4.0 的 58% 和 60%。opus 被扣分的項目裡，有 3 則是進度小圖裡的「✓」被當成 emoji，這 3 則不算的話是 98.26。

這 3 輪是定版前一版跑的；定版只多改了粗體標籤的例子等幾處，改到的 5 題另外重跑了 3 輪。自己叫出來的用法只抽 7 題跑 1 輪，兩個模型都是 98.73。讓 AI 自己叫出來的用法，這一版沒有重測。

1.5.1 改為一律畫 SVG、WebP、PNG 等圖片，並補齊量詞檢查反引號盲點、句數提醒與 `install.py` 防呆。用 `gemini-4-neon-high` 載入本機 `agents.md` 實測 18 題（15 題短答題加上重開主機、英文提問與翻譯負例）。核心 17 題全在 150 字與 5 句內（中位數 108 字、5 句），0 小標、0 程式碼文字圖、0 處 hard 違規與制式免責句。2 題流程題都主動產出並嵌入 SVG，接續題「顆」0 次，翻譯負例未誤觸發。Claude 模型因當日 5 小時用量上限，1.5.1 尚未重跑。

## 致謝

這份規則整理、翻譯並改寫自下面幾個 skill，再補上台灣用詞和中文寫作的規則。依取用的多寡排序：

| 來源 | 作者與授權 | 取用的部分 |
|---|---|---|
| [i-have-adhd-zh-tw](https://github.com/panda850819/i-have-adhd-zh-tw) | Panda Zeng 維護，MIT（i-have-adhd 的繁體中文版） | 這份規則的中文骨架：規則的分法和標題（先給答案、步驟有邊界、錯誤要具體…）、一律用繁體中文、台灣用詞清單、刪掉翻譯腔和空殼詞的例句、哪幾種情況才交給使用者處理、黑話與填充句的清單、「不是 X 而是 Y」和破折號的禁用、例外情況（破壞性操作先確認、失敗三次就停、真的有歧義才問）、送出前檢查；README 的寫法也參考了這個專案 |
| [i-have-adhd](https://github.com/ayghri/i-have-adhd) | Ayoub Ghriss，MIT | 讀者模型的五個事實（記不住畫面以外的東西、開始最難、對時間長短沒有感覺…），以及中文版沒有的幾條對話規則：每次回覆都講進度、時間寫成具體長度、讓成果看得見、先做完手上的事、結尾給一個兩分鐘內做得到的下一步、清單最多 5 項 |
| [Humanizer-zh-TW](https://github.com/kevintsai1202/Humanizer-zh-TW) | 歸藏，MIT。繁體化自 [op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh)，原作 [blader/humanizer](https://github.com/blader/humanizer)（Siqi Chen，MIT），參考 [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) 與維基百科 [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) | 寫作規則「Avoid」表格裡大約一半的項目：湊成三個一組、句尾加「凸顯了…」、用「作為」代替「是」、金句、沒有出處的說法、宣傳用語、emoji、粗體標題清單、討好和空泛的結尾；校稿時不加入原文沒有的事實 |
| [wait-what](https://github.com/mattpocock/skills) | Matt Pocock，MIT | `references/re-pitch.md`（使用者說「看不懂」時重講）：先補上他缺的前因後果，用簡單的句子，照 repo 的術語用詞 |
| [caveman](https://github.com/JuliusBrussee/caveman) | Julius Brussee，Apache-2.0 | 寫作規則「When shortening, keep」一節的出發點：縮短時識別字和錯誤訊息照原樣；遇到安全警告、改不回來的操作，就改回完整的句子 |
| [OpenCC](https://github.com/BYVoid/OpenCC) | BYVoid，Apache-2.0（授權全文在 `scripts/TWPhrases.LICENSE`） | `scripts/TWPhrases.txt`：大陸用語對台灣用語的詞彙表，原檔照收，檢查程式用它抓大陸用語 |
| [ponytail](https://github.com/DietrichGebert/ponytail) | DietrichGebert，MIT | 規則 6（Say what's usable now）的一句：刻意沒做的事要寫出來，跳過了什麼、什麼時候要補 |

## 授權

MIT。來源 skill 的作者與授權見上表。
