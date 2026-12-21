# metis-git-leaked-password

METIS 關卡：**Git 10｜密碼推上去了**

- 負責人：Patty（沿用金鑰外洩系列修改）
- 觀念：推上 Git 的金鑰和密碼，就算刪掉也要當作外洩，要作廢並換新
- 練什麼：`git log -p`（查歷史裡的秘密）＋到後台作廢、換新
- 難度／時間：困難／8 分鐘
- 大小：2 題，全關約 8 步

## 映像（兩個目標）

| 目標 | 映像 |
|---|---|
| 開發電腦（Linux 主機） | `ghcr.io/<你的GitHub帳號>/metis-git-leaked-password-laptop:v1.0.0` |
| 金鑰管理後台（網站） | `ghcr.io/<你的GitHub帳號>/metis-git-leaked-password-admin:v1.0.0` |

**兩個套件都要到 GitHub → Packages 設成 Public。**

## 在關卡編輯器怎麼填

| 欄位 | 填什麼 |
|---|---|
| 關卡代碼 | git-leaked-password |
| 標題 | Git｜密碼推上去了 |
| 難度／預估時間 | 困難／8m |
| 標籤 | git, secret, incident-response |

**目標**

| 主機名稱 | 類型 | 映像 | 其他 |
|---|---|---|---|
| `bookswap-dev.local` | Linux 主機 | `…-laptop:v1.0.0` | student／/bin/bash，sudo 不勾 |
| `keys-admin.local` | 網站（port 80） | `…-admin:v1.0.0` | 會出現在學生的隨身工具 |

攻擊機不勾。

**任務說明**
```
期末專題 BookSwap 的開發人員 Howard，為了讓大家方便測試，把設定檔推進了 Git。發現後他已經把檔案刪掉，還加了 .gitignore，覺得應該沒事了。

推上 Git 的金鑰和密碼，就算刪掉，也要當作已經外洩。請查出哪些秘密被推上去了，並到金鑰管理後台處理。

操作：走到電腦前按 E 開啟開發電腦 bookswap-dev.local 的終端機，一開始就在專案資料夾 ~/bookswap 裡；按 TAB 打開隨身工具裡的「金鑰管理後台」。打指令前請切換成英文輸入法；畫面停住按 q，指令卡住按 Ctrl+C。
答案格式：metis{...}
```

**題目 01：查出外洩的資料庫密碼（40 分）**
- 說明：`Howard 推進 Git 的設定檔裡，有一組測試資料庫的密碼。找出這組密碼。`
- 答案：`metis{aGlzdG9yeV9rZWVwc19zZWNyZXRz}`
- 提示 1（0.1）：`檔案刪掉了，但 Git 會記住每一次修改。用 git log -p 看每一次提交改了什麼，找設定檔被加進來的那一次。`
- 提示 2（0.3）：`輸入 git show 2f14e71（「加入測試環境設定」那筆），+ 開頭的 DB_PASSWORD= 後面就是答案。config.example.env 只是範本，不是真的密碼。`

**題目 02：作廢並換新外洩的秘密（60 分）**
- 說明：`到金鑰管理後台，把被推上 Git 的金鑰和密碼都作廢並換新，沒外洩的不要動，最後按「完成處置」。`
- 答案：`metis{cmV2b2tlX3RoZW5fcm90YXRl}`
- 提示 1（0.1）：`設定檔裡有兩個秘密：PAY_API_KEY 和 DB_PASSWORD。把它們的最後 4 個字元，跟後台的「末四碼」比對。`
- 提示 2（0.3）：`末四碼 4KQ7（金流 API：測試環境）和 XRz}（測試資料庫 bookswap_db）兩列，先按「作廢」，再按「產生新金鑰」或「重設密碼」，最後按「完成處置」。`

**後台會檢查**

| 操作 | 結果 |
|---|---|
| 兩個外洩的都作廢並換新，其他不動 | 顯示答案與處置順序 |
| 還有外洩的沒作廢 | 列出還能使用的秘密 |
| 只作廢、沒換新 | 提醒測試環境不能用，要換新 |
| 作廢了沒外洩的（正式環境、Howard 本機測試、報表服務） | 服務中斷，請還原預設 |

陷阱：「Howard 本機測試」的擁有者也是 Howard，但它沒出現在 Git 歷史裡，不能動；`config.example.env` 只是範本。

**參考解法**
```
git log -p                 # 或 git log --oneline → git show 2f14e71
# 找到 PAY_API_KEY=…4KQ7、DB_PASSWORD=metis{…}（第 1 題）
# 金鑰管理後台：4KQ7、XRz} 兩列 → 作廢 → 產生新金鑰／重設密碼 → 完成處置（第 2 題）
```

**破關學習點**：秘密一旦推上 Git，刪檔案和加 .gitignore 都來不及，第一步是作廢並換新；之後再清 Git 歷史，並用 .gitignore、gitleaks 預防。

## 地圖建議
- 兩個房間：「專題教室」（起點）＋「機房」。
- 專題教室：起點、開啟入口電腦（連 `bookswap-dev.local`）、便利貼「Howard：檔案刪掉了，應該沒事吧？」。
- 題目 01 綁兩個房間中間的門；題目 02 綁機房裡的作答電腦（答對後開啟選「不開啟」）。

## 映像裡有什麼

| 目標 | 內容 |
|---|---|
| 開發電腦 | `~/bookswap`（9 筆提交，secret.env 曾被加入後刪除）、`~/notes.txt`、`~/guide` |
| 金鑰管理後台 | `admin/app.py`：5 組金鑰與密碼，依「是否出現在 Git 歷史」判斷外洩；答案只在通過檢查後由伺服器送出 |

- 開終端機不印歡迎畫面，直接進入 `~/bookswap`。
- 作者與時間固定，提交編號固定（提示裡的 `2f14e71` 不會變）。改了 `make-repo.sh` 內容，提示要跟著改。
- 改了金鑰或密碼的值，`admin/app.py` 裡的末四碼也要跟著改。

## 本機確認
```
docker build -f laptop/Dockerfile -t lp-laptop .
docker build -f admin/Dockerfile -t lp-admin .
docker run --rm -p 8080:80 lp-admin       # 瀏覽 http://localhost:8080
```
