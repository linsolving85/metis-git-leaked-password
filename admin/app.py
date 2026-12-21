"""BookSwap 金鑰管理後台（METIS 關卡：Git｜密碼推上去了）。

判斷外洩的依據：在 Git 歷史裡出現過的金鑰或密碼，就當作已經外洩（學生比對末四碼）。
只用 Python 標準函式庫。狀態存在記憶體裡（每位學生各自一個容器）。
按下「完成處置」時由伺服器檢查，全部正確才顯示答案，答案不會出現在網頁原始碼裡。
"""
import html
import os
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

FLAG = "metis{cmV2b2tlX3RoZW5fcm90YXRl}"
PORT = int(os.environ.get("PORT", "80"))

# leaked=True：在 Git 歷史（secret.env）裡出現過的秘密。
KEYS = [
    {"id": "prod", "name": "金流 API：正式環境", "type": "API 金鑰", "tail": "9F3A", "owner": "Patty",
     "use": "正式上線的網站付款", "last": "11/29 10:02", "leaked": False, "critical": True},
    {"id": "staging", "name": "金流 API：測試環境", "type": "API 金鑰", "tail": "4KQ7", "owner": "Howard",
     "use": "大家本機測試付款", "last": "11/29 09:12", "leaked": True},
    {"id": "howard", "name": "Howard 本機測試", "type": "API 金鑰", "tail": "M2X9", "owner": "Howard",
     "use": "Howard 自己電腦上的測試", "last": "11/29 08:31", "leaked": False},
    {"id": "db", "name": "測試資料庫 bookswap_db", "type": "資料庫密碼", "tail": "XRz}", "owner": "Howard",
     "use": "測試環境的資料庫", "last": "11/29 09:44", "leaked": True},
    {"id": "report", "name": "報表服務", "type": "API 金鑰", "tail": "7C21", "owner": "Rayson",
     "use": "每天早上產生銷售報表", "last": "11/29 06:00", "leaked": False},
]
STATE = {}  # id -> "active" | "revoked" | "rotated"
NEW_TAIL = {}
MSG = {"kind": None, "text": "", "done": False}


def reset():
    STATE.clear()
    NEW_TAIL.clear()
    for k in KEYS:
        STATE[k["id"]] = "active"
    MSG.update(kind=None, text="", done=False)


reset()


def check():
    """回傳 (是否通過, 錯誤訊息)。"""
    for k in KEYS:
        if not k["leaked"] and STATE[k["id"]] != "active":
            if k.get("critical"):
                return False, (f"「{k['name']}」被作廢了！正式網站的付款全部失敗。"
                               "它沒有外洩，不需要處理。請按「還原預設」重來。")
            return False, (f"「{k['name']}」沒有外洩，卻被作廢了，用它的服務會中斷。"
                           "它的末四碼沒有出現在 Git 歷史裡。請按「還原預設」重來。")
    still = [k["name"] for k in KEYS if k["leaked"] and STATE[k["id"]] == "active"]
    if still:
        return False, ("還有外洩的秘密可以使用：" + "、".join(still) +
                       "。比對 Git 歷史裡出現過的金鑰和密碼，末四碼一樣的都要處理。")
    norot = [k["name"] for k in KEYS if k["leaked"] and STATE[k["id"]] == "revoked"]
    if norot:
        return False, ("外洩的秘密都作廢了，但「" + "、".join(norot) +
                       "」還沒換新，測試環境現在不能用。請按「產生新金鑰」或「重設密碼」。")
    return True, ""


PAGE = """<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>BookSwap 金鑰管理後台</title>
<style>
:root{--bg:#f3f4f6;--card:#fff;--ink:#1f2937;--muted:#6b7280;--line:#e5e7eb;--brand:#1e3a5f;--ok:#047857;--okbg:#ecfdf5;--bad:#b91c1c;--badbg:#fef2f2;--warn:#92400e;--warnbg:#fffbeb}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,"Noto Sans TC","Microsoft JhengHei",sans-serif;background:var(--bg);color:var(--ink);line-height:1.6}
header{background:var(--brand);color:#fff;padding:14px 20px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px}
header b{font-size:18px}header span{font-size:13px;opacity:.85}
main{max-width:920px;margin:0 auto;padding:20px;display:grid;gap:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px}
h2{margin:0 0 10px;font-size:17px}p{margin:6px 0}.muted{color:var(--muted);font-size:14px}
table{width:100%;border-collapse:collapse;font-size:15px}td,th{padding:8px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}
code{background:#f3f4f6;padding:1px 6px;border-radius:4px;font-family:ui-monospace,Consolas,monospace}
button{border:0;border-radius:6px;padding:7px 12px;font-size:14px;cursor:pointer;background:var(--brand);color:#fff}
button.ghost{background:#fff;color:var(--ink);border:1px solid #cbd5e1}button.del{background:#fff;color:var(--bad);border:1px solid #fca5a5}
button.done{background:var(--ok);font-size:16px;padding:11px 20px}
.tag{display:inline-block;font-size:13px;padding:2px 8px;border-radius:999px}
.active{background:var(--okbg);color:var(--ok)}.revoked{background:var(--badbg);color:var(--bad)}.rotated{background:#eff6ff;color:#1d4ed8}
.msg{border-radius:8px;padding:12px 14px}.bad{background:var(--badbg);color:var(--bad)}.ok{background:var(--okbg);color:var(--ok)}
.flag{font-family:ui-monospace,Consolas,monospace;font-size:18px;background:#fff;border:1px dashed var(--ok);padding:8px 12px;display:inline-block;margin:6px 0;word-break:break-all}
ol,ul{margin:6px 0 0 20px;padding:0}li{margin:3px 0}
</style></head><body>
<header><b>BookSwap 金鑰管理後台</b><span>登入者：組長 Patty · 期末專題 BookSwap</span></header>
<main>
<section class="card">
<h2>處置說明</h2>
<p>Howard 把設定檔推進 Git，雖然後來刪掉了，但歷史還查得到。推上去的秘密，就要當作已經外洩，第一步是讓它<b>失效</b>。</p>
<ol>
<li>比對 Git 歷史裡出現過的金鑰和密碼：<b>末四碼一樣的</b>，就是已經外洩的。</li>
<li>按「作廢」讓舊的失效，再按「產生新金鑰」（密碼是「重設密碼」）換新的給服務使用。</li>
<li>沒有外洩的不要動，尤其是正式環境。</li>
<li>全部處理好後，按最下面的「完成處置」。</li>
</ol>
</section>
{result}
<section class="card">
<h2>金鑰與密碼清單</h2>
<table><tr><th>名稱</th><th>類型</th><th>末四碼</th><th>擁有者</th><th>用途</th><th>最後使用</th><th>狀態</th><th>操作</th></tr>{rows}</table>\n<p class="muted">末四碼是金鑰或密碼的最後 4 個字元。</p>
<form method="post" action="/reset" style="margin-top:10px"><button class="ghost">還原預設</button></form>
</section>
<section class="card">
<h2>完成處置</h2>
<p class="muted">系統會檢查：外洩的都已作廢並換新、沒有外洩的都維持正常。</p>
<form method="post" action="/done"><button class="done">完成處置</button></form>
</section>
</main></body></html>"""

DONE = """<section class="card msg ok">
<h2>✅ 處置完成：外洩的秘密都已失效</h2>
<p>在 Git 歷史裡出現過的兩個秘密都已作廢並換新，其他服務維持正常。</p>
<p>結案編號：</p><div class="flag">{flag}</div>
<p><b>金鑰外洩的處置順序：</b></p>
<ol>
<li><b>作廢：</b>先讓外洩的金鑰失效，攻擊者拿到也沒用（你剛剛做的）。</li>
<li><b>換新：</b>產生新金鑰給服務使用，服務才不會中斷（你剛剛做的）。</li>
<li><b>清歷史：</b>用 git filter-repo 等工具，把秘密從 Git 歷史和所有分支移除。</li>
<li><b>預防：</b>用 .gitignore 排除設定檔，提交前用 gitleaks 掃描，金鑰改放環境變數或密碼管理工具。</li>
</ol>
<p>記住：金鑰或密碼一旦推上 Git，就當作已經外洩，第一步永遠是作廢與換新。</p>
</section>"""

LABEL = {"active": "正常使用中", "revoked": "已作廢", "rotated": "已換新"}


def render():
    rows = []
    for k in KEYS:
        st = STATE[k["id"]]
        tail = k["tail"] if st == "active" else (NEW_TAIL.get(k["id"], "——") if st == "rotated" else k["tail"])
        if st == "active":
            op = (f"<form method='post' action='/revoke'><input type='hidden' name='id' value='{k['id']}'>"
                  "<button class='del'>作廢</button></form>")
        elif st == "revoked":
            op = (f"<form method='post' action='/rotate'><input type='hidden' name='id' value='{k['id']}'>"
                  f"<button>{'重設密碼' if k['type'] == '資料庫密碼' else '產生新金鑰'}</button></form>")
        else:
            op = "<span class='muted'>已完成</span>"
        rows.append(f"<tr><td>{html.escape(k['name'])}</td><td>{k['type']}</td><td><code>…{html.escape(tail)}</code></td>"
                    f"<td>{html.escape(k['owner'])}</td><td>{html.escape(k['use'])}</td><td>{k['last']}</td>"
                    f"<td><span class='tag {st}'>{LABEL[st]}</span></td><td>{op}</td></tr>")
    if MSG["done"]:
        result = DONE.replace("{flag}", FLAG)
    elif MSG["kind"]:
        result = f"<section class='card msg {MSG['kind']}'>{MSG['text']}</section>"
    else:
        result = ""
    return PAGE.replace("{result}", result).replace("{rows}", "".join(rows))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_page(self, body, code=200):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if urlparse(self.path).path != "/":
            self.send_page("<p>找不到頁面，<a href='/'>回金鑰管理後台</a></p>", 404)
            return
        self.send_page(render())

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        form = parse_qs(self.rfile.read(min(length, 10000)).decode("utf-8", "replace"))
        kid = (form.get("id") or [""])[0]
        path = urlparse(self.path).path
        if path == "/revoke" and STATE.get(kid) == "active":
            STATE[kid] = "revoked"
            MSG.update(kind=None, done=False)
        elif path == "/rotate" and STATE.get(kid) == "revoked":
            STATE[kid] = "rotated"
            NEW_TAIL[kid] = secrets.token_hex(2).upper()
            MSG.update(kind=None, done=False)
        elif path == "/reset":
            reset()
        elif path == "/done":
            ok, err = check()
            MSG.update(done=ok, kind=None if ok else "bad", text="" if ok else "❌ 還沒處理好：" + html.escape(err))
        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
