#!/bin/sh
# 建置時以 student 身分執行：建立 BookSwap 專案的 Git 歷史。
# Howard 把 secret.env（金流 API 測試金鑰、測試資料庫密碼）提交進來，之後又刪掉，但歷史還在。
# 作者與時間固定，每次建置的提交編號都一樣。答案只在 Git 歷史裡，grep 搜不到。
set -e
cd /home/student
mkdir bookswap
cd bookswap
git init -q -b main

c() {  # c <作者> <日期時間> <訊息>
  mail="$(echo "$1" | tr 'A-Z' 'a-z')@bookswap.example"
  GIT_AUTHOR_NAME="$1" GIT_AUTHOR_EMAIL="$mail" GIT_COMMITTER_NAME="$1" GIT_COMMITTER_EMAIL="$mail" \
  GIT_AUTHOR_DATE="$2" GIT_COMMITTER_DATE="$2" git -c commit.gpgsign=false commit -q -m "$3"
}

cat > README.md <<'TXT'
# BookSwap 校園二手書
學長姐的課本，學弟妹接手。期末專題。
TXT
cat > app.py <<'TXT'
import os

PAY_API_KEY = os.environ.get("PAY_API_KEY")
DB_PASSWORD = os.environ.get("DB_PASSWORD")


def list_books():
    return ["微積分", "計算機概論", "線性代數"]
TXT
git add . && c Patty "2026-11-20T20:00:00+08:00" "建立專案：BookSwap"

cat > config.example.env <<'TXT'
# 設定檔範本：複製成 secret.env 後填入真的金鑰和密碼
PAY_API_KEY=請填入金流測試金鑰
DB_PASSWORD=請填入資料庫密碼
TXT
git add . && c Howard "2026-11-21T21:10:00+08:00" "新增設定檔範本"

cat > books.html <<'TXT'
<h2>書單</h2>
<ul><li>微積分</li><li>計算機概論</li></ul>
TXT
git add . && c Martina "2026-11-22T19:30:00+08:00" "新增書單頁"

cat > secret.env <<'TXT'
# 測試環境設定（方便大家直接跑）
PAY_API_KEY=sk_test_51BkSw7Lr2Tq0Vn4KQ7
DB_PASSWORD=metis{aGlzdG9yeV9rZWVwc19zZWNyZXRz}
TXT
git add . && c Howard "2026-11-24T23:45:00+08:00" "加入測試環境設定，大家可以直接跑"

sed -i 's#<li>計算機概論</li>#<li>計算機概論</li><li>線性代數</li>#' books.html
git add . && c Martina "2026-11-25T20:05:00+08:00" "書單加上線性代數"

cat >> README.md <<'TXT'

## 執行方式
1. 複製 config.example.env 為 secret.env，填入金鑰和密碼
2. python3 app.py
TXT
git add . && c Rayson "2026-11-26T21:20:00+08:00" "README 加上執行方式"

git rm -q secret.env
echo "secret.env" > .gitignore
git add .gitignore && c Howard "2026-11-27T09:15:00+08:00" "移除 secret.env，加入 .gitignore"

cat > search.py <<'TXT'
def search(books, word):
    return [b for b in books if word in b]
TXT
git add . && c Rayson "2026-11-28T22:00:00+08:00" "新增搜尋功能"

sed -i 's#書單</h2>#書單（依科系分類）</h2>#' books.html
git add . && c Martina "2026-11-29T19:40:00+08:00" "書單標題加上分類說明"
