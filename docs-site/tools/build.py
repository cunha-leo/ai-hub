#!/usr/bin/env python3
"""Gera docs-site/public a partir de docs-site/src.

Uso (na raiz do repo):  python3 docs-site/tools/build.py [--no-thumbs]
Requisitos: python3, markdown, Pillow. Miniaturas: playwright + chromium/chrome.
O resultado (public/) é versionado, então o Docker não precisa de etapa de build.
"""
import html, json, os, re, shutil, sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "src", ROOT / "public"
NO_THUMBS = "--no-thumbs" in sys.argv

# ---------------------------------------------------------------- conteúdo
ARTEFATOS = [
    dict(slug="crm-agora", file="crm-agora.html", titulo="CRM · Agora",
         grupo="Protótipos", desc="Protótipo navegável do CRM do que entra agora: dashboard, conversas, funil, contatos e alertas.",
         tags=["CRM", "Protótipo"]),
    dict(slug="crm-futuro", file="crm-futuro.html", titulo="CRM · Futuro",
         grupo="Protótipos", desc="Mesmo CRM com tudo o que fica reservado para as próximas fases: módulos, pagamentos, motor de IA.",
         tags=["CRM", "Protótipo"]),
    dict(slug="mapa-vivo", file="mapa-vivo.html", titulo="Mapa vivo do CRM",
         grupo="Mapas", desc="Mapa vivo (v4) do CRM: como as peças se ligam e o que já está decidido ou em debate.",
         tags=["CRM", "Mapa"]),
    dict(slug="orquestracao", file="orquestracao.html", titulo="Orquestração e agentes",
         grupo="Mapas", desc="Como as IAs e os agentes se coordenam sobre o Hub, com regras e limites.",
         tags=["IA", "Orquestração"]),
    dict(slug="mapa-estrutura-hub", file="mapa-estrutura-hub.html", titulo="Mapa da estrutura do Hub",
         grupo="Mapas", desc="Mapa das pastas e dos documentos do Hub-UpexFlow.",
         tags=["Hub", "Mapa"]),
    dict(slug="modelo-interativo", file="modelo-interativo.html", titulo="Modelo interativo do banco",
         grupo="Banco", desc="Versão visual e interativa do banco: schemas, tabelas e como se ligam.",
         tags=["Banco", "Modelo"]),
]

DOCS = [
    dict(slug="briefing-crm", file="briefing-crm.md", titulo="Briefing do CRM UpexFlow",
         desc="Documento-mestre de 12/11/2026: o que foi debatido, decidido, o que está aberto e o próximo passo.",
         tags=["CRM", "Briefing"]),
    dict(slug="escopo-agora-futuro", file="escopo-agora-futuro.md", titulo="Escopo Agora × Futuro e orquestração",
         desc="O que entra agora, o que fica preparado para depois e o desenho da orquestração de IA.",
         tags=["CRM", "Escopo"]),
    dict(slug="banco-v3-para-v4", file="banco-v3-para-v4.md", titulo="Banco: revisão v3 → v4",
         desc="Proposta escrita do que muda do banco v3 para o v4. Ainda não existe SQL da v4.",
         tags=["Banco", "Proposta"]),
    dict(slug="hub-schema-v3", file="hub-schema-v3.sql", titulo="Roteiro do banco · schema v3 (SQL)",
         desc="Rascunho em SQL do banco do Hub: tabelas, relações e regras, em texto corrido. Nada foi executado na VPS.",
         tags=["Banco", "SQL"], sql=True),
]

SERVICOS = [
    dict(nome="DeepSeek Harness", url="https://deepseek.upexflow.com", nota="Login único (Authelia + 2FA)", unico=True),
    dict(nome="Login único", url="https://authai.upexflow.com", nota="Authelia · conta e segurança", unico=True),
    dict(nome="n8n", url="https://n8n.upexflow.com", nota="Login próprio", unico=False),
    dict(nome="Evolution", url="https://evolution.upexflow.com", nota="Login próprio", unico=False),
    dict(nome="EasyPanel", url="https://vps.upexflow.com", nota="Login próprio · VPS", unico=False),
]

# ---------------------------------------------------------------- visual
LOGO = ('<svg viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="8" fill="#b96c46"/>'
        '<path d="M9 8v9.5a7 7 0 0 0 14 0V8" fill="none" stroke="#0d100e" stroke-width="3.2" stroke-linecap="round"/>'
        '<circle cx="16" cy="9" r="0" fill="#0d100e"/></svg>')

CSS = r"""
:root{--bg:#0d100e;--bg2:#111310;--panel:#23241f;--panel2:#1d1f1c;--paper:#d2c1b1;--paper-hi:#dacabb;
--oxide:#b96c46;--oxide2:#c67a53;--ink:#201d19;--text:#e7dfd7;--muted:#aaa198;--line:rgba(225,213,201,.18);
--green:#262d27;--serif:"Upex Editorial",Georgia,"Times New Roman",serif;--sans:"Upex Sans","Segoe UI",system-ui,Arial,sans-serif;--frame:1120px}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.6 var(--sans);-webkit-font-smoothing:antialiased}
a{color:var(--oxide2);text-decoration:none}a:hover{text-decoration:underline}
.skip{position:absolute;left:-999px}.skip:focus{left:12px;top:12px;background:var(--paper);color:var(--ink);padding:8px 12px;border-radius:8px;z-index:99}
.frame{max-width:var(--frame);margin:0 auto;padding:0 24px}
header.top{position:sticky;top:0;z-index:20;background:rgba(13,16,14,.88);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
header.top .frame{display:flex;align-items:center;gap:16px;height:60px}
.brand{display:flex;align-items:center;gap:10px;color:var(--text);font-weight:600;letter-spacing:.01em}
.brand svg{width:28px;height:28px}.brand small{color:var(--muted);font-weight:400;margin-left:2px}
.spacer{flex:1}.lock{font-size:12px;color:var(--muted);border:1px solid var(--line);padding:3px 10px;border-radius:99px}
.btn{display:inline-flex;align-items:center;gap:8px;border:1px solid var(--line);background:var(--panel2);color:var(--text);
padding:8px 14px;border-radius:10px;font:inherit;font-size:14px;cursor:pointer}
.btn:hover{border-color:var(--oxide);text-decoration:none}.btn.primary{background:var(--oxide);border-color:var(--oxide);color:#fff}
.btn.primary:hover{background:var(--oxide2)}
.hero{padding:56px 0 24px}.eyebrow{color:var(--oxide2);font-size:13px;letter-spacing:.14em;text-transform:uppercase}
h1,h2,h3{font-family:var(--serif);font-weight:600;line-height:1.2}
.hero h1{font-size:clamp(32px,5vw,48px);margin:.3em 0}.hero p{color:var(--muted);max-width:60ch;margin:0}
section{padding:32px 0}section>.frame>h2{font-size:26px;margin:0 0 4px}.sub{color:var(--muted);margin:0 0 20px}
.tools{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:20px;align-items:center}
.search{flex:1;min-width:220px;background:var(--panel2);border:1px solid var(--line);color:var(--text);border-radius:10px;padding:10px 14px;font:inherit}
.search:focus{outline:2px solid var(--oxide);outline-offset:1px}
.chip{border:1px solid var(--line);background:transparent;color:var(--muted);padding:6px 14px;border-radius:99px;font:inherit;font-size:14px;cursor:pointer}
.chip[aria-pressed=true]{background:var(--oxide);border-color:var(--oxide);color:#fff}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:20px}
.card{background:var(--panel2);border:1px solid var(--line);border-radius:16px;overflow:hidden;display:flex;flex-direction:column;
transition:transform .15s,border-color .15s}.card:hover{transform:translateY(-3px);border-color:var(--oxide)}
.thumb{display:block;aspect-ratio:16/10;background:var(--paper);overflow:hidden;border-bottom:1px solid var(--line)}
.thumb img{width:100%;height:100%;object-fit:cover;object-position:top;display:block}
.thumb.doc{display:flex;align-items:center;justify-content:center;background:var(--green);color:var(--paper);font:600 44px var(--serif)}
.cbody{padding:16px 18px 18px;display:flex;flex-direction:column;gap:8px;flex:1}
.card h3{margin:0;font-size:19px}.card p{margin:0;color:var(--muted);font-size:14.5px;flex:1}
.tags{display:flex;gap:6px;flex-wrap:wrap}.tag{font-size:12px;color:var(--paper);background:var(--green);padding:2px 9px;border-radius:99px}
.cact{display:flex;gap:8px;margin-top:6px}
.srv{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:12px}
.srv a{display:block;background:var(--panel2);border:1px solid var(--line);border-radius:14px;padding:14px 16px;color:var(--text)}
.srv a:hover{border-color:var(--oxide);text-decoration:none}.srv b{display:block}.srv span{font-size:13px;color:var(--muted)}
.srv .dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--oxide2);margin-right:8px}
.srv .dot.own{background:var(--muted)}
.empty{color:var(--muted);padding:24px 0;display:none}
footer{border-top:1px solid var(--line);margin-top:40px;padding:28px 0;color:var(--muted);font-size:13px}
/* viewer */
body.viewer{height:100vh;display:flex;flex-direction:column}
.vbar{display:flex;align-items:center;gap:12px;padding:8px 16px;background:var(--bg2);border-bottom:1px solid var(--line)}
.vbar h1{font-size:16px;margin:0;font-family:var(--sans);font-weight:600}
.vframe{flex:1;border:0;width:100%;background:#fff}
/* doc */
.docwrap{display:grid;grid-template-columns:260px minmax(0,1fr);gap:40px;padding:36px 0}
.toc{position:sticky;top:76px;align-self:start;max-height:calc(100vh - 96px);overflow:auto;font-size:14px;border-left:1px solid var(--line);padding-left:16px}
.toc ul{list-style:none;margin:0;padding-left:12px}.toc>div>ul{padding-left:0}.toc a{color:var(--muted);display:block;padding:3px 0}
.toc a:hover{color:var(--oxide2)}
article{min-width:0;max-width:78ch}article h1{font-size:34px;margin-top:0}article h2{font-size:25px;margin-top:2em;padding-top:.6em;border-top:1px solid var(--line)}
article h3{font-size:20px;margin-top:1.6em}article p,article li{color:#d8d0c7}
article code{background:var(--panel);padding:2px 6px;border-radius:6px;font-size:.88em}
article pre{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px;overflow:auto;font-size:13px;line-height:1.55}
article pre code{background:none;padding:0}
article table{border-collapse:collapse;width:100%;display:block;overflow:auto;margin:1em 0}
article th,article td{border:1px solid var(--line);padding:8px 12px;text-align:left;vertical-align:top}article th{background:var(--panel)}
article blockquote{margin:1em 0;padding:.4em 1em;border-left:3px solid var(--oxide);background:var(--panel2);color:var(--muted)}
article hr{border:0;border-top:1px solid var(--line);margin:2em 0}
.sqlbar{display:flex;gap:10px;align-items:center;margin:0 0 14px}
@media(max-width:860px){.docwrap{grid-template-columns:1fr}.toc{position:static;max-height:none;border:0;padding:0}.lock{display:none}}
@media(prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
@media print{header.top,.toc,footer{display:none}body{background:#fff;color:#000}article p,article li{color:#000}}
"""

def page(title, body, *, rel="", extra_head="", cls=""):
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>{html.escape(title)} · UpexFlow Docs</title>
<link rel="icon" href="{rel}assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{rel}assets/style.css">{extra_head}</head>
<body class="{cls}"><a class="skip" href="#main">Pular para o conteúdo</a>
{body}</body></html>"""

def header(rel="", right=""):
    return f"""<header class="top"><div class="frame"><a class="brand" href="{rel}index.html">{LOGO}<span>UpexFlow<small> · Docs</small></span></a>
<span class="spacer"></span>{right}<span class="lock">Área privada</span></div></header>"""

FOOT = '<footer><div class="frame">UpexFlow · biblioteca provisória de peças visuais e documentação. Acesso protegido por login único.</div></footer>'

# ---------------------------------------------------------------- build
def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    for d in ("assets", "artefatos/raw", "docs", "thumbs"):
        (OUT / d).mkdir(parents=True)
    (OUT / "assets/style.css").write_text(CSS, encoding="utf-8")
    (OUT / "assets/favicon.svg").write_text(LOGO.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1), encoding="utf-8")

    # artefatos: original em /raw, página-visualizadora em /artefatos
    for a in ARTEFATOS:
        shutil.copy(SRC / "artefatos" / a["file"], OUT / "artefatos/raw" / a["file"])
        body = f"""{header('../', f'<a class="btn" href="../index.html">← Biblioteca</a>')}
<div class="vbar"><h1>{html.escape(a['titulo'])}</h1><span class="spacer"></span>
<a class="btn" href="raw/{a['file']}" target="_blank" rel="noopener">Abrir em tela cheia ↗</a></div>
<main id="main" style="display:contents"><iframe class="vframe" src="raw/{a['file']}" title="{html.escape(a['titulo'])}"></iframe></main>"""
        (OUT / "artefatos" / a["file"]).write_text(page(a["titulo"], body, rel="../", cls="viewer"), encoding="utf-8")

    # documentos
    for d in DOCS:
        raw = (SRC / "docs" / d["file"]).read_text(encoding="utf-8")
        if d.get("sql"):
            content = (f'<h1>{html.escape(d["titulo"])}</h1><p>{html.escape(d["desc"])}</p>'
                       '<div class="sqlbar"><button class="btn" id="cp" type="button">Copiar SQL</button></div>'
                       f'<pre><code id="sql">{html.escape(raw)}</code></pre>'
                       '<script>document.getElementById("cp").onclick=function(){navigator.clipboard.writeText(document.getElementById("sql").textContent);this.textContent="Copiado ✓"}</script>')
            toc = '<div><ul><li><a href="#main">Topo</a></li></ul></div>'
        else:
            md = markdown.Markdown(extensions=["toc", "tables", "fenced_code", "sane_lists"],
                                   extension_configs={"toc": {"toc_depth": "2-3", "permalink": False}})
            content = md.convert(raw)
            toc = md.toc
        body = f"""{header('../', '<a class="btn" href="../index.html">← Biblioteca</a>')}
<main id="main" class="frame"><div class="docwrap"><nav class="toc" aria-label="Nesta página">{toc}</nav><article>{content}</article></div></main>{FOOT}"""
        (OUT / "docs" / f"{d['slug']}.html").write_text(page(d["titulo"], body, rel="../"), encoding="utf-8")

    thumbs(ARTEFATOS)

    # índice
    def card_art(a):
        has = (OUT / "thumbs" / f"{a['slug']}.webp").exists()
        img = (f'<img src="thumbs/{a["slug"]}.webp" alt="" loading="lazy" width="720" height="450">' if has
               else f'<span>{html.escape(a["titulo"][:1])}</span>')
        tags = "".join(f'<span class="tag">{t}</span>' for t in a["tags"])
        return f"""<article class="card" data-g="{a['grupo']}" data-q="{html.escape((a['titulo']+' '+a['desc']+' '+' '.join(a['tags'])).lower())}">
<a class="thumb" href="artefatos/{a['file']}" aria-label="Abrir {html.escape(a['titulo'])}">{img}</a>
<div class="cbody"><div class="tags">{tags}</div><h3>{html.escape(a['titulo'])}</h3><p>{html.escape(a['desc'])}</p>
<div class="cact"><a class="btn primary" href="artefatos/{a['file']}">Abrir</a><a class="btn" href="artefatos/raw/{a['file']}" target="_blank" rel="noopener">Tela cheia ↗</a></div></div></article>"""

    def card_doc(d):
        tags = "".join(f'<span class="tag">{t}</span>' for t in d["tags"])
        return f"""<article class="card" data-g="Documentos" data-q="{html.escape((d['titulo']+' '+d['desc']+' '+' '.join(d['tags'])).lower())}">
<a class="thumb doc" href="docs/{d['slug']}.html" aria-hidden="true" tabindex="-1">{'SQL' if d.get('sql') else 'MD'}</a>
<div class="cbody"><div class="tags">{tags}</div><h3>{html.escape(d['titulo'])}</h3><p>{html.escape(d['desc'])}</p>
<div class="cact"><a class="btn primary" href="docs/{d['slug']}.html">Ler</a></div></div></article>"""

    srv = "".join(
        f'<a href="{s["url"]}" target="_blank" rel="noopener"><b><span class="dot {"" if s["unico"] else "own"}"></span>{s["nome"]}</b><span>{s["nota"]}</span></a>'
        for s in SERVICOS)
    chips = "".join(f'<button class="chip" type="button" aria-pressed="false" data-f="{g}">{g}</button>'
                    for g in ("Protótipos", "Mapas", "Banco", "Documentos"))
    body = f"""{header('', '<a class="btn" href="#servicos">Serviços</a>')}
<main id="main"><div class="frame">
<div class="hero"><div class="eyebrow">Biblioteca privada</div><h1>Peças visuais e documentação</h1>
<p>Protótipos, mapas e o texto que descreve cada decisão do CRM e do Hub. Tudo aqui é provisório e fica atrás do login único.</p></div>
</div>
<section id="biblioteca"><div class="frame"><h2>Biblioteca</h2><p class="sub">Clique num cartão para abrir. Use <kbd>/</kbd> para buscar.</p>
<div class="tools"><input id="q" class="search" type="search" placeholder="Buscar por nome, tema ou etiqueta…" aria-label="Buscar">
<button class="chip" type="button" aria-pressed="true" data-f="Todos">Todos</button>{chips}</div>
<div class="grid" id="grid">{''.join(card_art(a) for a in ARTEFATOS)}{''.join(card_doc(d) for d in DOCS)}</div>
<p class="empty" id="empty">Nada encontrado para essa busca.</p></div></section>
<section id="servicos"><div class="frame"><h2>Serviços</h2><p class="sub">Atalhos. Os pontos laranja usam o login único; os cinza têm login próprio e abrem como sempre.</p>
<div class="srv">{srv}</div></div></section></main>{FOOT}
<script>
(function(){{var f="Todos",q=document.getElementById("q"),cards=[].slice.call(document.querySelectorAll(".card")),chips=[].slice.call(document.querySelectorAll(".chip"));
function run(){{var t=q.value.trim().toLowerCase(),n=0;cards.forEach(function(c){{var ok=(f==="Todos"||c.dataset.g===f)&&(!t||c.dataset.q.indexOf(t)>-1);c.style.display=ok?"":"none";if(ok)n++}});document.getElementById("empty").style.display=n?"none":"block"}}
chips.forEach(function(b){{b.onclick=function(){{f=b.dataset.f;chips.forEach(function(x){{x.setAttribute("aria-pressed",x===b)}});run()}}}});
q.oninput=run;document.addEventListener("keydown",function(e){{if(e.key==="/"&&document.activeElement!==q){{e.preventDefault();q.focus()}}}})}})();
</script>"""
    (OUT / "index.html").write_text(page("Biblioteca", body), encoding="utf-8")
    (OUT / "healthz").write_text("ok\n")
    print("ok:", sum(1 for _ in OUT.rglob("*") if _.is_file()), "arquivos em", OUT)


def thumbs(items):
    if NO_THUMBS:
        return
    try:
        from playwright.sync_api import sync_playwright
        from PIL import Image
        import io
    except ImportError:
        print("aviso: sem playwright/Pillow; cards ficarão sem miniatura"); return
    exe = next((p for p in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser") if os.path.exists(p)), None)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=exe, args=["--no-sandbox"]) if exe else p.chromium.launch(args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 1440, "height": 900})
        for a in items:
            pg.goto((OUT / "artefatos/raw" / a["file"]).as_uri()); pg.wait_for_timeout(900)
            im = Image.open(io.BytesIO(pg.screenshot())).convert("RGB").resize((720, 450), Image.LANCZOS)
            im.save(OUT / "thumbs" / f'{a["slug"]}.webp', quality=82)
        b.close()


if __name__ == "__main__":
    build()
