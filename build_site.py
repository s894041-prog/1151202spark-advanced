# 把學員材料包的 Markdown 轉成網站頁面（每段程式碼區塊自動加「複製」按鈕）
# 用法：python build_site.py   （在本資料夾執行；改完 md 重跑即可）
import re
from pathlib import Path
import markdown

ROOT = Path(__file__).parent
PKG = ROOT / "學員材料包"
SITE = ROOT / "site"
SITE.mkdir(exist_ok=True)

# 老師建好 Google 表單後，把複製連結填在這裡
FORM_COPY_URL = ""   # 例如 https://docs.google.com/forms/d/表單ID/copy

def link(kind, fid):
    return f"https://docs.google.com/{kind}/d/{fid}/copy"

TEMPLATES = {
    1: [("📊 研習報名回覆（假資料）", link("spreadsheets", "1sdr-WE6NwVcY4CSHZom12xZ-NwYbPNtWYdBKYtynpw0")),
        ("📄 研習手冊範本", link("document", "1DMF2dM8_dNUB00nQGjVW2jJJvYdgDbNiJ_6BnupbXf0"))],
    2: [("📊 校外教學預算表", link("spreadsheets", "1K7HXMCOlvO-5W1Wdu1ZuVts8IWSAVtO1icPtraUxilw")),
        ("📄 校外教學企劃書範本", link("document", "1JCbQgTtiZZI5-m3UjsI3nQJNhf1IU0GRFCu93GEGMWg"))],
    3: [("📄 活動紀錄與新聞稿素材", link("document", "1qosafBRh0IDxA9dNVYvQGS0yfZ6dxoflA91J8punqzw")),
        ("🖼️ 成果簡報範本", link("presentation", "13-vnWA-CfR5d3x1oGo6Gwussv35BNNBq2wWODWYcX8A"))],
}
UNITS = [
    (1, "活動報名一條龍", "單元1_活動報名/操作步驟.md", "表單 → 試算表 → 文件 → Gmail 草稿 → 日曆"),
    (2, "校外教學規劃", "單元2_校外教學/操作步驟.md", "Gemini／旅遊 → 我的地圖 → 預算表 → 企劃書"),
    (3, "成果發表三件套", "單元3_成果發表/操作步驟.md", "活動紀錄 → 新聞稿 → 簡報 → Vids 短片"),
]
OTHER = [
    ("tools", "工具串接速查卡", "工具串接速查卡.md"),
    ("redlines", "紅線檢核表（Workspace 版）", "紅線檢核表_Workspace版.md"),
    ("skill", "Skill：工作流規劃助手", "skills/SKILL_工作流範本.md"),
    ("form", "表單題目設計", "單元1_活動報名/表單題目設計.md"),
]
# md 檔名 → 網站頁面（讓文內相對連結點得開）
MD_TO_PAGE = {"表單題目設計.md": "form.html", "操作步驟.md": "unit1.html"}

CSS = """
:root{--bg:#0f172a;--panel:#1e293b;--line:#334155;--text:#e2e8f0;--mute:#94a3b8;--accent:#38bdf8;--accent2:#a78bfa;--warn:#fbbf24}
*{box-sizing:border-box}
body{margin:0;font-family:"Noto Sans TC","Microsoft JhengHei",sans-serif;background:var(--bg);color:var(--text);line-height:1.75}
.wrap{max-width:880px;margin:0 auto;padding:28px 20px 70px}
nav{display:flex;flex-wrap:wrap;gap:14px;font-size:.92rem;margin-bottom:22px;padding-bottom:12px;border-bottom:1px solid var(--line)}
a{color:var(--accent)} nav a{text-decoration:none}
h1{color:var(--accent);margin:.2em 0 .3em} h2{color:var(--accent2);margin-top:1.8em;border-bottom:1px solid var(--line);padding-bottom:4px}
h3{color:var(--accent);margin-top:1.5em}
blockquote{margin:12px 0;padding:6px 14px;border-left:4px solid var(--warn);background:rgba(251,191,36,.08);color:#fde68a}
table{border-collapse:collapse;width:100%;font-size:.9rem;margin:12px 0}
th,td{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top} th{background:var(--panel);color:var(--accent)}
code{background:var(--panel);padding:1px 6px;border-radius:5px;font-size:.92em}
.codebox{position:relative;margin:12px 0}
.codebox pre{margin:0;background:#0b1220;border:1px solid var(--line);border-radius:10px;padding:14px 16px;padding-right:80px;overflow-x:auto;white-space:pre-wrap;word-break:break-word;font-size:.88rem;line-height:1.6}
.codebox pre code{background:none;padding:0}
.copy{position:absolute;top:8px;right:8px;background:var(--accent);color:#0f172a;border:0;border-radius:8px;padding:6px 12px;font-weight:700;cursor:pointer;font-size:.8rem}
.copy.done{background:#34d399}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px 20px;margin:14px 0}
.btns{display:flex;flex-wrap:wrap;gap:10px;margin:10px 0}
.btn{display:inline-block;background:var(--accent);color:#0f172a;font-weight:700;padding:10px 18px;border-radius:10px;text-decoration:none}
.btn.alt{background:transparent;color:var(--accent);border:1px solid var(--accent)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px}
.mute{color:var(--mute);font-size:.88rem}
input[type=checkbox]{transform:scale(1.2);margin-right:6px}
footer{margin-top:40px;color:var(--mute);font-size:.82rem;border-top:1px solid var(--line);padding-top:12px}
"""
JS = """
document.querySelectorAll('.codebox').forEach(b=>{
  const btn=b.querySelector('.copy'),code=b.querySelector('code');
  btn.addEventListener('click',async()=>{
    try{await navigator.clipboard.writeText(code.innerText)}catch(e){
      const r=document.createRange();r.selectNodeContents(code);const s=getSelection();s.removeAllRanges();s.addRange(r);document.execCommand('copy');s.removeAllRanges();}
    btn.textContent='已複製 ✓';btn.classList.add('done');
    setTimeout(()=>{btn.textContent='複製';btn.classList.remove('done')},1600);
  });
});
"""
FOOT = "<footer>本網頁與教材部分內容由生成式 AI 協助產生，經講師審閱｜全程僅使用公開資料與虛構測試素材，不含任何個人資料或機密文書。</footer>"

def nav():
    items = [("index.html", "首頁")] + [(f"unit{n}.html", f"單元{n}") for n, *_ in UNITS] + \
            [(f"{k}.html", t.split("（")[0].replace("Skill：", "Skill ")) for k, t, _ in OTHER if k != "form"]
    return "<nav>" + "".join(f'<a href="{h}">{t}</a>' for h, t in items) + "</nav>"

def render_md(text):
    # 去掉 md 最前面的 H1（頁面自己放標題）以外維持原樣
    html = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists", "attr_list"])
    for md_name, page_name in MD_TO_PAGE.items():
        html = html.replace(f'href="{md_name}"', f'href="{page_name}"')
    # 程式碼區塊加複製按鈕
    html = re.sub(r"<pre><code([^>]*)>(.*?)</code></pre>",
                  r'<div class="codebox"><button class="copy">複製</button><pre><code\1>\2</code></pre></div>',
                  html, flags=re.S)
    # md 內相對連結（.md）改成對應頁面的不處理；外部連結開新分頁
    html = re.sub(r'<a href="(https?://[^"]+)"', r'<a target="_blank" rel="noopener" href="\1"', html)
    return html

def page(title, body):
    return f"""<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}｜Google Workspace 混合實戰</title>
<style>{CSS}</style></head><body><div class="wrap">{nav()}{body}{FOOT}</div><script>{JS}</script></body></html>"""

def template_buttons(n):
    out = '<div class="card"><b>① 先建立你的副本（點了會跳到「建立副本」畫面，按確定即可）</b><div class="btns">'
    for label, url in TEMPLATES[n]:
        out += f'<a class="btn" target="_blank" rel="noopener" href="{url}">{label}</a>'
    if n == 1:
        if FORM_COPY_URL:
            out += f'<a class="btn" target="_blank" rel="noopener" href="{FORM_COPY_URL}">📝 報名表單</a>'
        else:
            out += '<span class="mute">（📝 報名表單：講師現場提供連結）</span>'
    out += "</div></div>"
    return out

# 單元頁
for n, name, rel, flow in UNITS:
    md = (PKG / rel).read_text(encoding="utf-8")
    html = render_md(md)
    # 在 H1 後插入範本按鈕
    html = html.replace("</h1>", "</h1>" + template_buttons(n), 1)
    (SITE / f"unit{n}.html").write_text(page(f"單元{n}｜{name}", html), encoding="utf-8")

for key, title, rel in OTHER:
    md = (PKG / rel).read_text(encoding="utf-8")
    (SITE / f"{key}.html").write_text(page(title, render_md(md)), encoding="utf-8")

# 首頁
cards = ""
for n, name, rel, flow in UNITS:
    cards += f'<div class="card"><h3 style="margin-top:0">單元 {n}｜{name}</h3><p class="mute">{flow}</p><a class="btn" href="unit{n}.html">開始 →</a></div>'
home = f"""<h1>Google Workspace 混合實戰</h1>
<p class="mute">Gemini 進階課程｜表單 × 試算表 × 文件 × 簡報 × 地圖 × Gmail × 日曆 × Vids × 旅遊 × 相簿</p>
<div class="card"><b>每個單元的節奏</b>
<ol><li><b>畫資料流地圖</b>：來源 → 整理 → 成品 → 送出</li>
<li><b>分步跟做</b>：同一個 Gemini 對話，一句一句交辦、接力</li>
<li><b>一次跑</b>：新開對話，把整條流程合成一句話，和分步結果比一比</li>
<li><b>抓錯挑戰</b>：每單元至少找出 2 個 AI 的錯</li></ol><p class="mute">整堂課只用一個視窗：gemini.google.com。試算表、文件、Gmail 是「看成果、檢查」的地方。</p></div>
<div class="grid">{cards}</div>
<div class="card"><b>課堂守則</b>
<ul><li>只用假資料與公開資料；不貼學生、家長、同事真實資料</li>
<li>AI 只產「草稿」；寄信、公告、對外發布由人按</li>
<li>AI 給的人數、金額、日期、價格、連結，一定回原始來源核對</li></ul>
<div class="btns"><a class="btn alt" href="redlines.html">紅線檢核表</a><a class="btn alt" href="tools.html">工具串接速查卡</a><a class="btn alt" href="skill.html">Skill 範本</a><a class="btn alt" href="../簡報/index.html">互動簡報</a></div></div>"""
(SITE / "index.html").write_text(page("首頁", home), encoding="utf-8")
print("ok", sorted(p.name for p in SITE.iterdir()))
