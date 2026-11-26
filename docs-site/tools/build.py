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
    dict(slug="proximos-passos", file="proximos-passos.md", titulo="Próximos passos e lembretes",
         desc="Itens combinados para o tempo certo: avisos por WhatsApp no n8n, Evolution 2.4 final e regra de documentação.",
         tags=["VPS", "Lembretes"]),
    dict(slug="lmsc-ideia", file="lmsc-ideia.md", titulo="LMSC · a ideia registrada",
         desc="O app antigo de vocabulário em inglês (Lexicon Memory Studio Cunha): o que fazia, o que faltou e o que levar para a próxima versão.",
         tags=["LMSC", "Ideia"]),
    dict(slug="deskcomm-crm", file="deskcomm-crm.md", titulo="Deskcomm CRM e o benchmark de CRMs",
         desc="Decisão de usar o Deskcomm (UpexFlow Desk) agora, Tomik como referência e o caminho para o CRM UpexFlow 2.0.",
         tags=["CRM", "Deskcomm"]),
    dict(slug="hub-schema-v3", file="hub-schema-v3.sql", titulo="Roteiro do banco · schema v3 (SQL)",
         desc="Rascunho em SQL do banco do Hub: tabelas, relações e regras, em texto corrido. Nada foi executado na VPS.",
         tags=["Banco", "SQL"], sql=True),
]

FERRAMENTAS = [
    dict(nome="DeepSeek Harness", url="https://deepseek.upexflow.com", ico="bot", unico=True,
         desc="Ambiente de trabalho com IA (DeepSeek): sessões e workspaces para pensar, escrever e programar com apoio de IA."),
    dict(nome="Login único", url="https://authai.upexflow.com", ico="key", unico=True,
         desc="O porteiro do ecossistema: sua conta, senha e segundo fator (2FA). Uma entrada vale para tudo que fica protegido."),
    dict(nome="n8n", url="https://n8n.upexflow.com", ico="flow", unico=False,
         desc="Onde vivem as automações e os fluxos que ligam os sistemas entre si."),
    dict(nome="Evolution", url="https://evolution.upexflow.com", ico="chat", unico=False,
         subs=[("v2.4.0 (principal)", [("Manager", "https://evolution.upexflow.com/manager"), ("API", "https://evolution.upexflow.com")]), ("v2.3.7 (reserva, desligada)", [("Manager", "https://evolutiontst.upexflow.com/manager"), ("API", "https://evolutiontst.upexflow.com")])],
         desc="Conexão com o WhatsApp (Evolution API), usada pelas automações. A v2.4.0 é a principal; a v2.3.7 fica desligada como reserva."),
    dict(nome="EasyPanel", url="https://vps.upexflow.com", ico="server", unico=False,
         desc="Painel da VPS: serviços, domínios, deploys e logs de tudo o que roda no servidor."),
]
SITES = [
    dict(nome="UpexFlow", url="https://upexflow.com", ico="globe",
         desc="O hub: a página principal da marca, que apresenta o ecossistema e leva a cada frente."),
    dict(nome="Services", url="https://services.upexflow.com", ico="layers",
         desc="UpexFlow Services: a primeira camada, com os serviços que a UpexFlow oferece."),
    dict(nome="Automations", url="https://automations.upexflow.com", ico="zap",
         desc="UpexFlow Automation: as automações, simples de propósito, para depois medir e precificar."),
]

# Mapa da VPS: projetos do EasyPanel e o que cada serviço faz.
VPS_PROJETOS = [
    dict(nome="ai-hub", ico="key", resumo="A porta de entrada e o ambiente de trabalho com IA. É aqui que mora o login único e esta biblioteca.",
         servicos=[
             ("authelia", "App", "ligado", "O porteiro: login com senha e segundo fator (2FA) em authai.upexflow.com. Protege o Harness e esta biblioteca."),
             ("authelia-skin", "App", "ligado", "A \"pele\" do login: um nginx na frente do Authelia que aplica o visual novo, a logo e o botão de tema. É por ele que authai passa em produção; authtst usa o mesmo serviço e fica como ambiente de teste. Não apagar."),
             ("docs", "App", "ligado", "Esta biblioteca (docs.upexflow.com): site estático com protótipos, documentos e este mapa. Só abre depois do login único."),
             ("dsh", "App", "ligado", "DeepSeek Harness: ambiente de trabalho com IA (deepseek.upexflow.com), também atrás do login único."),
         ]),
    dict(nome="upexflow", ico="globe", resumo="As ferramentas de automação e comunicação do ecossistema: n8n, WhatsApp (Evolution) e seus bancos.",
         servicos=[
             ("n8n", "App", "ligado", "Onde vivem as automações e os fluxos que ligam os sistemas (n8n.upexflow.com). Tem login próprio."),
             ("evolution-api-v24", "App", "ligado", "Evolution API 2.4.0 (versão principal), a conexão com o WhatsApp. Responde em evolution.upexflow.com e é usada pelas automações."),
             ("evolution-v24-db", "Postgres", "ligado", "Banco de dados da Evolution 2.4: guarda instâncias, contatos e mensagens."),
             ("evolution-v24-redis", "Redis", "ligado", "Memória rápida (cache) da Evolution 2.4."),
             ("evolution-api", "App", "desligado", "Evolution API 2.3.7, a versão anterior. Fica desligada como reserva, para religar se a 2.4 falhar (evolutiontst.upexflow.com)."),
             ("evolution-api-db", "Postgres", "desligado", "Banco da Evolution 2.3.7. Desligado junto com a reserva."),
             ("evolution-api-redis", "Redis", "desligado", "Cache da Evolution 2.3.7. Desligado junto com a reserva."),
         ]),
    dict(nome="upexnote", ico="doc", resumo="O UpexNote, aplicativo pessoal de produtividade (uma das camadas da UpexFlow).",
         servicos=[
             ("upexnote-api", "App", "ligado", "A API central do UpexNote (FastAPI, em api.upexflow.com): identidade, recuperação de senha, MFA, telemetria consentida e suporte. Veja o grupo UpexNote no menu."),
             ("upexnote-db", "Postgres", "ligado", "Banco Postgres central do UpexNote: dados de transcrição e identidade, mais os schemas de suporte e do Data Studio."),
         ]),
]
VPS_PECAS = [
    ("EasyPanel", "O painel (vps.upexflow.com) onde se criam serviços, domínios, deploys e logs. Organiza tudo em projetos."),
    ("Docker Swarm", "O motor por baixo: cada serviço do EasyPanel roda como um contêiner Docker."),
    ("Traefik", "O recepcionista de tráfego: recebe cada endereço (HTTPS) e manda para o serviço certo. É ele que pergunta ao Authelia se você já fez login."),
    ("DNS (Hostinger)", "A agenda de endereços: cada subdomínio (docs, authai, evolution...) aponta para o IP da VPS (72.61.2.64)."),
    ("GitHub (cunha-leo/ai-hub)", "Repositório privado com o código do Authelia, do skin, do Harness, do Traefik, desta biblioteca e dos scripts. O EasyPanel faz o deploy a partir dele."),
]
VPS_TIPOS = [
    ("App", "Um programa próprio rodando em contêiner (n8n, Evolution, API...)."),
    ("Postgres", "Banco de dados relacional: guarda os dados de forma permanente."),
    ("Redis", "Memória rápida, usada como cache e filas. Pode ser reconstruída sem perda."),
]

# Grupo UpexNote: páginas de documentação do produto (fonte em src/upexnote/*.md).
UPEXNOTE = [
    dict(slug="visao-geral", titulo="Visão geral", ico="doc", desc="O que é o UpexNote, por que existe e o que já faz."),
    dict(slug="produto", titulo="Produto e princípios", ico="layers", desc="Para quem é, o que está entregue e as regras que não mudam."),
    dict(slug="arquitetura", titulo="Arquitetura", ico="zap", desc="Aplicativo, worker local, API central e as prateleiras do produto."),
    dict(slug="transcricao", titulo="Transcrição e motores", ico="bot", desc="Raw e clean, os motores testados e o papel de cada um."),
    dict(slug="versao-r031", titulo="Release R03.1 FULL", ico="doc", desc="Personal/Internal, catálogo multimodelos, validações e limites de 26/11/2026."),
    dict(slug="recorder-desktop", titulo="Recorder Desktop · em desenvolvimento", ico="flow", desc="Captura local, recuperabilidade, bandeja Windows e balão flutuante; R04 ainda não homologado."),
    dict(slug="saas-web-r04", titulo="SaaS Premium Web · R04 em desenvolvimento", ico="flow", desc="Novo aplicativo React/TypeScript, API autenticada, Biblioteca e Caderno; desenvolvimento e testes sem deploy."),
    dict(slug="importacao-url", titulo="Importação por URL (YouTube)", ico="flow", desc="Vídeos, legendas existentes, áudio e integração com a Biblioteca."),
    dict(slug="caderno", titulo="Caderno", ico="lib", desc="A camada de edição e estudo: notas, anotações, glossário e exportação."),
    dict(slug="administracao", titulo="Administração", ico="db", desc="Usuários, auditoria, telemetria, suporte e a ferramenta de consulta ao banco."),
    dict(slug="dados", titulo="Dados e privacidade", ico="key", desc="Onde cada dado fica, quem vê o quê e as regras de segurança."),
    dict(slug="vps", titulo="Na VPS e operação", ico="server", desc="O que roda no servidor, backups e firewall."),
    dict(slug="roadmap", titulo="Roadmap", ico="map", desc="Entregue, backlog, fila posterior e ideias."),
    dict(slug="linha-do-tempo", titulo="Linha do tempo", ico="proto", desc="A evolução por versões, de julho a outubro de 2026."),
    dict(slug="continuidade", titulo="Documentos e continuidade", ico="doc", desc="Como retomar o trabalho: fontes de verdade, mapa de documentos e regras."),
]

ICONS = {
    "home": '<path d="M3 11.5 12 4l9 7.5"/><path d="M5 10v10h5v-6h4v6h5V10"/>',
    "lib": '<rect x="3" y="4" width="7" height="16" rx="1.5"/><rect x="13" y="4" width="8" height="7" rx="1.5"/><rect x="13" y="14" width="8" height="6" rx="1.5"/>',
    "bot": '<rect x="4" y="8" width="16" height="11" rx="3"/><path d="M12 4v4M9 13h.01M15 13h.01M9 16.5h6"/>',
    "key": '<circle cx="8" cy="14" r="4"/><path d="m11 11 8-8M16 6l3 3M14 8l2 2"/>',
    "flow": '<circle cx="6" cy="6" r="2.5"/><circle cx="18" cy="12" r="2.5"/><circle cx="6" cy="18" r="2.5"/><path d="M8.5 6H12a3 3 0 0 1 3 3v.5M8.5 18H12a3 3 0 0 0 3-3v-.5"/>',
    "chat": '<path d="M4 5h16v11H9l-5 4z"/>',
    "server": '<rect x="3" y="4" width="18" height="6" rx="1.5"/><rect x="3" y="14" width="18" height="6" rx="1.5"/><path d="M7 7h.01M7 17h.01"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    "layers": '<path d="m12 3 9 5-9 5-9-5z"/><path d="m3 13 9 5 9-5"/>',
    "zap": '<path d="M13 3 5 14h6l-1 7 8-11h-6z"/>',
    "proto": '<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8M12 17v4"/>',
    "map": '<path d="m3 6 6-2 6 2 6-2v14l-6 2-6-2-6 2z"/><path d="M9 4v14M15 6v14"/>',
    "db": '<ellipse cx="12" cy="6" rx="8" ry="3"/><path d="M4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
    "doc": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5 19 19M5 19l1.5-1.5M17.5 6.5 19 5"/>',
    "collapse": '<path d="m14 7-5 5 5 5"/><path d="M19 4v16"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "out": '<path d="M14 4h6v6M20 4l-9 9M18 14v6H4V6h6"/>',
}

def ico(name, size=20):
    return (f'<svg class="i" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')

LOGO = ('<svg viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="8" fill="#b96c46"/>'
        '<path d="M9 8v9.5a7 7 0 0 0 14 0V8" fill="none" stroke="#0d100e" stroke-width="3.2" stroke-linecap="round"/></svg>')

CSS = r"""
:root{--bg:#0d100e;--bg2:#111310;--panel:#23241f;--panel2:#1d1f1c;--paper:#d2c1b1;--oxide:#b96c46;--oxide2:#c67a53;
--ink:#201d19;--text:#e7dfd7;--muted:#aaa198;--line:rgba(225,213,201,.16);--tag-bg:#262d27;--tag-fg:#d2c1b1;--docbg:#262d27;--side:#0a0c0b;
--serif:"Upex Editorial",Georgia,"Times New Roman",serif;--sans:"Upex Sans","Segoe UI",system-ui,Arial,sans-serif;--sw:268px;--sc:68px}
:root[data-theme=light]{--bg:#f5f0e9;--bg2:#ece5db;--panel:#ffffff;--panel2:#fbf8f4;--text:#241f1a;--muted:#6b6258;--line:rgba(36,31,26,.14);
--tag-bg:#ece3d6;--tag-fg:#4a4036;--docbg:#e6dccd;--side:#efe7dc;--oxide:#a85a35;--oxide2:#a85a35}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.6 var(--sans);-webkit-font-smoothing:antialiased}
a{color:var(--oxide2);text-decoration:none}a:hover{text-decoration:underline}
.skip{position:absolute;left:-999px}.skip:focus{left:12px;top:12px;background:var(--paper);color:var(--ink);padding:8px 12px;border-radius:8px;z-index:99}
h1,h2,h3{font-family:var(--serif);font-weight:600;line-height:1.2}
.i{flex:none}
/* ---------- shell ---------- */
.side{position:fixed;inset:0 auto 0 0;width:var(--sw);background:var(--side);border-right:1px solid var(--line);display:flex;flex-direction:column;z-index:40;transition:width .18s ease}
.shead{display:flex;align-items:center;gap:10px;padding:12px 16px 8px;min-height:56px}
.brand{display:flex;align-items:center;gap:10px;color:var(--text);font-weight:600;white-space:nowrap}.brand:hover{text-decoration:none}
.brand svg{width:30px;height:30px;flex:none}.brand small{color:var(--muted);font-weight:400}
.snav{flex:1;overflow-y:auto;overflow-x:hidden;padding:4px 10px 12px;scrollbar-width:thin;scrollbar-color:var(--line) transparent}.snav::-webkit-scrollbar{width:8px;height:0}.snav::-webkit-scrollbar-thumb{background:var(--line);border-radius:8px}.snav::-webkit-scrollbar-track{background:transparent}.sl{min-width:0}
.sgroup{margin:10px 0 2px;padding:0 8px;font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);white-space:nowrap}
.sl{display:flex;align-items:center;gap:11px;padding:6px 10px;font-size:14.5px;border-radius:10px;color:var(--text);white-space:nowrap;position:relative}
.sl:hover{background:var(--panel);text-decoration:none}.sl.on{background:var(--panel);box-shadow:inset 3px 0 0 var(--oxide)}
.sl .i{color:var(--muted)}.sl.on .i,.sl:hover .i{color:var(--oxide2)}
.sd summary{list-style:none;cursor:pointer}.sd summary::-webkit-details-marker{display:none}.sd .chev{margin-left:6px;color:var(--muted);font-size:11px;transition:transform .15s}.sd[open] .chev{transform:rotate(180deg)}.sd{display:block}.sl.sub{padding:6px 10px 6px 44px;font-size:14px;line-height:1.3;height:auto;min-height:0;color:var(--muted)}.sl.sub:hover{color:var(--text)}.sl.sub2{padding:5px 10px 5px 62px;font-size:13.5px;line-height:1.3;height:auto;min-height:0;color:var(--muted)}.sl.sub2:hover{color:var(--text)}.sd .sd .chev{margin-left:auto}html.collapsed .sl.sub,html.collapsed .sl.sub2{display:none}
.sl .ext{margin-left:auto;color:var(--muted);font-size:12px}
.dot{width:7px;height:7px;border-radius:50%;background:var(--oxide2);margin-left:auto}.dot.own{background:var(--muted)}
.sfoot{border-top:1px solid var(--line);padding:6px 10px;display:flex;flex-direction:column;gap:2px}
.sb{display:flex;align-items:center;gap:11px;padding:6px 10px;border-radius:10px;border:0;background:none;color:var(--text);font:inherit;font-size:15px;cursor:pointer;width:100%;text-align:left;white-space:nowrap}
.sb:hover{background:var(--panel)}.sb .i{color:var(--muted)}
.main{margin-left:var(--sw);min-height:100vh;display:flex;flex-direction:column;transition:margin .18s ease}
.topbar{display:none}
html.collapsed .side{width:var(--sc)}html.collapsed .main{margin-left:var(--sc)}
html.collapsed .brand span,html.collapsed .sl span,html.collapsed .sl .dot,html.collapsed .sl .ext,html.collapsed .sgroup,html.collapsed .sb span{display:none}
html.collapsed .sgroup{display:block;height:1px;background:var(--line);margin:12px 10px;padding:0;font-size:0}
html.collapsed .sl,html.collapsed .sb{justify-content:center;padding:10px 0}
html.collapsed .shead{justify-content:center;padding:16px 0 12px}
html.collapsed .sb.collapse .i{transform:rotate(180deg)}
.scrim{display:none}
@media(max-width:900px){
 .side{transform:translateX(-100%);width:var(--sw)!important;transition:transform .2s}
 html.open .side{transform:none;box-shadow:0 0 40px rgba(0,0,0,.5)}
 .main,html.collapsed .main{margin-left:0}
 html.collapsed .brand span,html.collapsed .sl span,html.collapsed .sb span,html.collapsed .sl .dot,html.collapsed .sl .ext{display:revert}
 html.collapsed .sgroup{height:auto;background:none;margin:14px 0 4px;padding:0 8px;font-size:11px}
 html.collapsed .sl,html.collapsed .sb{justify-content:flex-start;padding:9px 10px}
 .topbar{display:flex;align-items:center;gap:12px;padding:10px 16px;border-bottom:1px solid var(--line);position:sticky;top:0;background:var(--bg);z-index:20}
 .topbar button{background:none;border:1px solid var(--line);color:var(--text);border-radius:10px;padding:6px 8px;cursor:pointer}
 html.open .scrim{display:block;position:fixed;inset:0;background:rgba(0,0,0,.5);z-index:30}
 .sb.collapse{display:none}
}
.frame{width:100%;max-width:1080px;margin:0 auto;padding:0 32px}
.btn{display:inline-flex;align-items:center;gap:8px;border:1px solid var(--line);background:var(--panel2);color:var(--text);padding:8px 14px;border-radius:10px;font:inherit;font-size:14px;cursor:pointer}
.btn:hover{border-color:var(--oxide);text-decoration:none}.btn.primary{background:var(--oxide);border-color:var(--oxide);color:#fff}.btn.primary:hover{filter:brightness(1.08)}
.eyebrow{color:var(--oxide2);font-size:13px;letter-spacing:.14em;text-transform:uppercase}
.hero{padding:52px 0 8px}.hero h1{font-size:clamp(32px,5vw,46px);margin:.25em 0}.hero p{color:var(--muted);max-width:62ch;margin:0}
section{padding:30px 0}section h2{font-size:25px;margin:0 0 4px}.sub{color:var(--muted);margin:0 0 20px;max-width:70ch}
/* mapa do ecossistema */
.flow{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:8px}
.step{background:var(--panel2);border:1px solid var(--line);border-radius:16px;padding:16px 18px;position:relative}
.step b{display:block;font-family:var(--serif);font-size:18px;margin:6px 0 2px}.step p{margin:0;color:var(--muted);font-size:14.5px}
.step .n{width:26px;height:26px;border-radius:50%;background:var(--oxide);color:#fff;display:grid;place-items:center;font-size:13px;font-weight:600}
@media(max-width:900px){.flow{grid-template-columns:1fr 1fr}}@media(max-width:560px){.flow{grid-template-columns:1fr}}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px}
.card{background:var(--panel2);border:1px solid var(--line);border-radius:16px;overflow:hidden;display:flex;flex-direction:column;transition:transform .15s,border-color .15s}
.card:hover{transform:translateY(-3px);border-color:var(--oxide)}
.thumb{display:block;aspect-ratio:16/10;background:var(--paper);overflow:hidden;border-bottom:1px solid var(--line)}
.thumb img{width:100%;height:100%;object-fit:cover;object-position:top;display:block}
.thumb.doc{display:flex;align-items:center;justify-content:center;background:var(--docbg);color:var(--tag-fg);font:600 44px var(--serif)}
.cbody{padding:16px 18px 18px;display:flex;flex-direction:column;gap:8px;flex:1}
.card h3{margin:0;font-size:19px}.card p{margin:0;color:var(--muted);font-size:14.5px;flex:1}
.tags{display:flex;gap:6px;flex-wrap:wrap}.tag{font-size:12px;color:var(--tag-fg);background:var(--tag-bg);padding:2px 9px;border-radius:99px}
.cact{display:flex;gap:8px;margin-top:6px;flex-wrap:wrap}
.svc{padding:18px;gap:10px}.svc .top{display:flex;align-items:center;gap:12px}.svc .ib{width:40px;height:40px;border-radius:12px;background:var(--tag-bg);color:var(--oxide2);display:grid;place-items:center}
.badge{font-size:12px;border:1px solid var(--line);border-radius:99px;padding:2px 10px;color:var(--muted);margin-left:auto;white-space:nowrap}.badge.u{color:var(--oxide2);border-color:var(--oxide)}

.pj{margin-bottom:34px}.pj h3{display:flex;align-items:center;gap:10px;margin:0 0 4px;font-size:22px}.pj>p{margin:0 0 14px;color:var(--muted)}
.vs .top{display:flex;align-items:center;gap:10px;flex-wrap:wrap}.vs h3{font-size:17px;margin:0;font-family:var(--sans);font-weight:600}
.vs .kind{font-size:12px;border:1px solid var(--line);border-radius:99px;padding:2px 10px;color:var(--muted)}
.vs .st{margin-left:auto;font-size:12px;display:flex;align-items:center;gap:6px;color:var(--muted)}.vs .st:before{content:"";width:8px;height:8px;border-radius:50%;background:#3fb56b}
.vs.off .st:before{background:#d1625a}.vs.off{opacity:.8}
.tips{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}
.tip{border-left:3px solid var(--oxide);background:var(--panel2);padding:12px 16px;border-radius:0 12px 12px 0;color:var(--muted);font-size:14.5px}.tip b{color:var(--text)}
.tools{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:20px;align-items:center}
.search{flex:1;min-width:220px;background:var(--panel2);border:1px solid var(--line);color:var(--text);border-radius:10px;padding:10px 14px;font:inherit}
.search:focus{outline:2px solid var(--oxide);outline-offset:1px}
.chip{border:1px solid var(--line);background:transparent;color:var(--muted);padding:6px 14px;border-radius:99px;font:inherit;font-size:14px;cursor:pointer}
.chip[aria-pressed=true]{background:var(--oxide);border-color:var(--oxide);color:#fff}
.empty{color:var(--muted);padding:24px 0;display:none}
footer{border-top:1px solid var(--line);margin-top:auto;padding:24px 0;color:var(--muted);font-size:13px}
/* viewer */
.vbar{display:flex;align-items:center;gap:12px;padding:10px 20px;border-bottom:1px solid var(--line);background:var(--bg2)}
.vbar h1{font-size:17px;margin:0;font-family:var(--sans);font-weight:600}.spacer{flex:1}
.vframe{flex:1;border:0;width:100%;background:#fff;min-height:0}
body.viewer .main{height:100vh}
/* doc */
.docwrap{display:grid;grid-template-columns:250px minmax(0,1fr);gap:40px;padding:34px 0}
.toc{position:sticky;top:20px;align-self:start;max-height:calc(100vh - 40px);overflow:auto;font-size:14px;border-left:1px solid var(--line);padding-left:16px}
.toc ul{list-style:none;margin:0;padding-left:12px}.toc>div>ul{padding-left:0}.toc a{color:var(--muted);display:block;padding:3px 0}.toc a:hover{color:var(--oxide2)}
article{min-width:0;max-width:78ch}article h1{font-size:33px;margin-top:0}article h2{font-size:25px;margin-top:2em;padding-top:.6em;border-top:1px solid var(--line)}
article h3{font-size:20px;margin-top:1.6em}article p,article li{color:var(--text);opacity:.92}
article code{background:var(--panel);padding:2px 6px;border-radius:6px;font-size:.88em}
article pre{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px;overflow:auto;font-size:13px;line-height:1.55}article pre code{background:none;padding:0}
article table{border-collapse:collapse;width:100%;display:block;overflow:auto;margin:1em 0}
article th,article td{border:1px solid var(--line);padding:8px 12px;text-align:left;vertical-align:top}article th{background:var(--panel)}
article blockquote{margin:1em 0;padding:.4em 1em;border-left:3px solid var(--oxide);background:var(--panel2);color:var(--muted)}
article hr{border:0;border-top:1px solid var(--line);margin:2em 0}.sqlbar{display:flex;gap:10px;margin:0 0 14px}
@media(max-width:1100px){.docwrap{grid-template-columns:1fr}.toc{position:static;max-height:none;border:0;padding:0}}
@media(prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
@media print{.side,.topbar,.toc,footer{display:none}.main{margin:0}body{background:#fff;color:#000}}
"""

HEAD_JS = ("<script>(function(){try{var d=document.documentElement,t=localStorage.getItem('ux-theme');"
           "if(t)d.setAttribute('data-theme',t);if(localStorage.getItem('ux-collapsed')==='1')d.classList.add('collapsed')}catch(e){}})()</script>")
FOOT_JS = """<script>(function(){var d=document.documentElement;
function s(k,v){try{localStorage.setItem(k,v)}catch(e){}}
var c=document.querySelectorAll('[data-act=collapse]');[].forEach.call(c,function(b){b.onclick=function(){d.classList.toggle('collapsed');s('ux-collapsed',d.classList.contains('collapsed')?'1':'0')}});
var m=document.querySelector('[data-act=menu]');if(m)m.onclick=function(){d.classList.toggle('open')};
var sc=document.querySelector('.scrim');if(sc)sc.onclick=function(){d.classList.remove('open')};
var t=document.querySelector('[data-act=theme]');if(t)t.onclick=function(){var n=d.getAttribute('data-theme')==='light'?'dark':'light';d.setAttribute('data-theme',n);s('ux-theme',n)};
document.addEventListener('keydown',function(e){if(e.key==='Escape')d.classList.remove('open')})})();</script>"""


def sidebar(active, rel):
    def link(href, icon, label, key=None, ext=False, extra=""):
        on = " on" if key and key == active else ""
        tgt = ' target="_blank" rel="noopener"' if ext else ""
        mark = '<span class="ext">↗</span>' if ext and not extra else extra
        return f'<a class="sl{on}" href="{href}" title="{html.escape(label)}"{tgt}>{ico(icon)}<span>{html.escape(label)}</span>{mark}</a>'
    lib = [("Protótipos", "proto"), ("Mapas", "map"), ("Banco", "db"), ("Documentos", "doc")]
    parts = [f'<div class="sgroup">Começar</div>',
             link(f"{rel}index.html", "home", "Início", "home"),
             link(f"{rel}biblioteca.html", "lib", "Biblioteca", "lib"),
             link(f"{rel}vps.html", "server", "VPS", "vps"),
             link(f"{rel}relatorios.html", "doc", "Relatórios", "rep")]
    parts += [link(f"{rel}biblioteca.html#{n}", i, n) for n, i in lib]
    parts.append('<div class="sgroup">UpexNote</div>')
    for u in UPEXNOTE:
        parts.append(link(f"{rel}upexnote/{u['slug']}.html", u["ico"], u["titulo"], "un-" + u["slug"]))
    parts.append('<div class="sgroup">Ferramentas</div>')
    for f in FERRAMENTAS:
        dot = f'<span class="dot{"" if f["unico"] else " own"}" title="{"Login único" if f["unico"] else "Login próprio"}"></span>'
        if f.get("subs"):
            subl = ""
            for vn, items in f["subs"]:
                inner = "".join(f'<a class="sl sub2" href="{u}" target="_blank" rel="noopener"><span>{html.escape(n)}</span><span class="ext">↗</span></a>' for n, u in items)
                subl += f'<details class="sd"><summary class="sl sub" title="{html.escape(vn)}"><span>{html.escape(vn)}</span><span class="chev">▾</span></summary>{inner}</details>'
            parts.append(f'<details class="sd"><summary class="sl" title="{html.escape(f["nome"])}">{ico(f["ico"])}<span>{html.escape(f["nome"])}</span>{dot}<span class="chev">▾</span></summary>{subl}</details>')
            continue
        parts.append(link(f["url"], f["ico"], f["nome"], ext=True, extra=dot))
    parts.append('<div class="sgroup">Sites UpexFlow</div>')
    for s in SITES:
        parts.append(link(s["url"], s["ico"], s["nome"], ext=True))
    return f"""<aside class="side" aria-label="Menu principal">
<div class="shead"><a class="brand" href="{rel}index.html">{LOGO}<span>UpexFlow<small> · Docs</small></span></a></div>
<nav class="snav">{''.join(parts)}</nav>
<div class="sfoot"><button class="sb" type="button" data-act="theme" title="Tema claro/escuro">{ico('sun')}<span>Tema claro/escuro</span></button>
<button class="sb collapse" type="button" data-act="collapse" title="Recolher menu">{ico('collapse')}<span>Recolher menu</span></button></div></aside><div class="scrim"></div>"""


def shell(title, active, content, *, rel="", cls="", foot=True):
    body = (f'<a class="skip" href="#main">Pular para o conteúdo</a>{sidebar(active, rel)}'
            f'<div class="main"><div class="topbar"><button type="button" data-act="menu" aria-label="Abrir menu">{ico("menu")}</button>'
            f'<a class="brand" href="{rel}index.html">{LOGO}<span>UpexFlow Docs</span></a></div>'
            f'<main id="main" style="display:contents">{content}</main>{FOOT if foot else ""}</div>{FOOT_JS}')
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>{html.escape(title)} · UpexFlow Docs</title>{HEAD_JS}
<link rel="icon" href="{rel}assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{rel}assets/style.css"></head>
<body class="{cls}">{body}</body></html>"""

FOOT = '<footer><div class="frame">UpexFlow · biblioteca provisória de peças visuais e documentação. Acesso protegido por login único.</div></footer>'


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
    return f"""<article class="card" data-g="Documentos{' Banco' if 'Banco' in d['tags'] else ''}" data-q="{html.escape((d['titulo']+' '+d['desc']+' '+' '.join(d['tags'])).lower())}">
<a class="thumb doc" href="docs/{d['slug']}.html" aria-hidden="true" tabindex="-1">{'SQL' if d.get('sql') else 'MD'}</a>
<div class="cbody"><div class="tags">{tags}</div><h3>{html.escape(d['titulo'])}</h3><p>{html.escape(d['desc'])}</p>
<div class="cact"><a class="btn primary" href="docs/{d['slug']}.html">Ler</a></div></div></article>"""


def card_svc(s, unico=None):
    badge = ""
    if unico is not None:
        badge = f'<span class="badge {"u" if unico else ""}">{"Login único" if unico else "Login próprio"}</span>'
    if s.get("subs"):
        acts = "".join(f'<a class="btn{" primary" if i == 0 and j == 0 else ""}" href="{u}" target="_blank" rel="noopener">{html.escape(n)} {html.escape(vn.split(" ")[0])} ↗</a>' for i, (vn, items) in enumerate(s["subs"]) for j, (n, u) in enumerate(items))
    else:
        acts = f'<a class="btn primary" href="{s["url"]}" target="_blank" rel="noopener">Abrir ↗</a>'
    return f"""<article class="card svc"><div class="top"><div class="ib">{ico(s['ico'], 22)}</div><h3>{html.escape(s['nome'])}</h3>{badge}</div>
<p>{html.escape(s['desc'])}</p><div class="cact">{acts}</div></article>"""


# ---------------------------------------------------------------- build
def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    for d in ("assets", "artefatos/raw", "docs", "thumbs"):
        (OUT / d).mkdir(parents=True)
    (OUT / "assets/style.css").write_text(CSS, encoding="utf-8")
    (OUT / "assets/favicon.svg").write_text(LOGO.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1), encoding="utf-8")

    for a in ARTEFATOS:
        shutil.copy(SRC / "artefatos" / a["file"], OUT / "artefatos/raw" / a["file"])
        content = (f'<div class="vbar"><h1>{html.escape(a["titulo"])}</h1><span class="spacer"></span>'
                   f'<a class="btn" href="../biblioteca.html">← Biblioteca</a>'
                   f'<a class="btn" href="raw/{a["file"]}" target="_blank" rel="noopener">Tela cheia ↗</a></div>'
                   f'<iframe class="vframe" src="raw/{a["file"]}" title="{html.escape(a["titulo"])}"></iframe>')
        (OUT / "artefatos" / a["file"]).write_text(shell(a["titulo"], "lib", content, rel="../", cls="viewer", foot=False), encoding="utf-8")

    for d in DOCS:
        raw = (SRC / "docs" / d["file"]).read_text(encoding="utf-8")
        if d.get("sql"):
            art = (f'<h1>{html.escape(d["titulo"])}</h1><p>{html.escape(d["desc"])}</p>'
                   '<div class="sqlbar"><button class="btn" id="cp" type="button">Copiar SQL</button></div>'
                   f'<pre><code id="sql">{html.escape(raw)}</code></pre>'
                   '<script>document.getElementById("cp").onclick=function(){navigator.clipboard.writeText(document.getElementById("sql").textContent);this.textContent="Copiado ✓"}</script>')
            toc = '<div><ul><li><a href="#main">Topo</a></li></ul></div>'
        else:
            md = markdown.Markdown(extensions=["toc", "tables", "fenced_code", "sane_lists"],
                                   extension_configs={"toc": {"toc_depth": "2-3", "permalink": False}})
            art, toc = md.convert(raw), md.toc
        content = (f'<div class="frame"><div class="docwrap"><nav class="toc" aria-label="Nesta página">{toc}</nav>'
                   f'<article>{art}</article></div></div>')
        (OUT / "docs" / f"{d['slug']}.html").write_text(shell(d["titulo"], "lib", content, rel="../"), encoding="utf-8")

    thumbs(ARTEFATOS)

    # ---- Início (explica o ecossistema)
    flow = [("Sites UpexFlow", "A vitrine. O hub apresenta a marca e leva a cada frente: Services, Automations e, depois, Systems."),
            ("Ferramentas", "Onde o trabalho acontece: IA (Harness), automações (n8n), WhatsApp (Evolution) e o painel do servidor."),
            ("Login único", "O porteiro. Protege o que não tem login próprio; n8n, Evolution e EasyPanel seguem com o deles."),
            ("Biblioteca", "Aqui. Protótipos, mapas e documentação das decisões, num lugar só e sempre à mão.")]
    steps = "".join(f'<div class="step"><div class="n">{i+1}</div><b>{t}</b><p>{p}</p></div>' for i, (t, p) in enumerate(flow))
    home = f"""<div class="frame"><div class="hero"><div class="eyebrow">Seu ambiente</div><h1>Tudo da UpexFlow, num só lugar</h1>
<p>Este é o ponto de partida do ecossistema. Daqui você abre cada ferramenta, volta aos sites da marca e consulta a biblioteca de protótipos e documentação. O menu à esquerda acompanha você em todas as páginas e pode ser recolhido.</p></div></div>
<section><div class="frame"><h2>Como tudo se conecta</h2><p class="sub">Quatro peças, da vitrine ao arquivo. Cada uma tem seu cartão logo abaixo.</p><div class="flow">{steps}</div></div></section>
<section><div class="frame"><h2>UpexNote</h2><p class="sub">A documentação do aplicativo de transcrição e estudo, em páginas curtas.</p>
<div class="grid">{''.join(f'<article class="card svc"><div class="top"><div class="ib">{ico(x["ico"], 22)}</div><h3>{html.escape(x["titulo"])}</h3></div><p>{html.escape(x["desc"])}</p><div class="cact"><a class="btn primary" href="upexnote/{x["slug"]}.html">Abrir</a></div></article>' for x in UPEXNOTE)}</div></div></section>
<section><div class="frame"><h2>Ferramentas</h2><p class="sub">O ponto laranja no menu indica as que usam o login único; as cinzas têm login próprio.</p>
<div class="grid">{''.join(card_svc(f, f['unico']) for f in FERRAMENTAS)}</div></div></section>
<section><div class="frame"><h2>Sites UpexFlow</h2><p class="sub">A face pública do ecossistema.</p>
<div class="grid">{''.join(card_svc(s) for s in SITES)}</div></div></section>
<section><div class="frame"><h2>Biblioteca</h2><p class="sub">{len(ARTEFATOS)} peças visuais e {len(DOCS)} documentos.</p>
<div class="cact"><a class="btn primary" href="biblioteca.html">Abrir a biblioteca</a><a class="btn" href="biblioteca.html#Protótipos">Protótipos</a><a class="btn" href="biblioteca.html#Mapas">Mapas</a><a class="btn" href="biblioteca.html#Banco">Banco</a><a class="btn" href="biblioteca.html#Documentos">Documentos</a></div></div></section>
<section><div class="frame"><h2>Dicas rápidas</h2><div class="tips">
<div class="tip"><b>As ferramentas abrem em outra aba.</b> Esta aba continua aqui, então voltar é só fechar a outra ou clicar nela.</div>
<div class="tip"><b>Menu recolhível.</b> Use o botão no pé do menu para deixar só os ícones e ganhar espaço.</div>
<div class="tip"><b>Busca na biblioteca.</b> Tecle <b>/</b> na biblioteca para buscar por nome, tema ou etiqueta.</div>
<div class="tip"><b>Tema.</b> Troque entre claro e escuro no pé do menu; a escolha fica salva.</div></div></div></section>"""
    (OUT / "index.html").write_text(shell("Início", "home", home), encoding="utf-8")


    # ---- UpexNote (grupo de páginas)
    (OUT / "upexnote").mkdir(exist_ok=True)
    for u in UPEXNOTE:
        raw = (SRC / "upexnote" / f"{u['slug']}.md").read_text(encoding="utf-8")
        md = markdown.Markdown(extensions=["toc", "tables", "fenced_code", "sane_lists"],
                               extension_configs={"toc": {"toc_depth": "2-3", "permalink": False}})
        art, toc = md.convert(raw), md.toc
        i = UPEXNOTE.index(u)
        nav = '<div class="cact" style="margin-top:36px">'
        if i > 0:
            nav += f'<a class="btn" href="{UPEXNOTE[i-1]["slug"]}.html">← {html.escape(UPEXNOTE[i-1]["titulo"])}</a>'
        if i < len(UPEXNOTE) - 1:
            nav += f'<a class="btn primary" href="{UPEXNOTE[i+1]["slug"]}.html">{html.escape(UPEXNOTE[i+1]["titulo"])} →</a>'
        nav += '</div>'
        content = (f'<div class="frame"><div class="docwrap"><nav class="toc" aria-label="Nesta página">{toc}</nav>'
                   f'<article>{art}{nav}</article></div></div>')
        (OUT / "upexnote" / f"{u['slug']}.html").write_text(shell(u["titulo"] + " · UpexNote", "un-" + u["slug"], content, rel="../"), encoding="utf-8")


    # ---- Relatórios (arquivo datado de resumos)
    (OUT / "relatorios").mkdir(exist_ok=True)
    reps = []
    for f in sorted((SRC / "relatorios").glob("*.md")):
        txt = f.read_text(encoding="utf-8")
        meta, body = {}, txt
        if txt.startswith("---"):
            _, fm, body = txt.split("---", 2)
            for ln in fm.strip().splitlines():
                k, _, v = ln.partition(":")
                meta[k.strip()] = v.strip()
        meta["slug"] = f.stem
        meta["body"] = body.strip()
        meta["tags"] = [t.strip() for t in meta.get("tags", "").split(",") if t.strip()]
        reps.append(meta)
    reps.sort(key=lambda r: r["data"], reverse=True)

    def br(d):
        a, m, dd = d.split("-")
        return f"{dd}/{m}/{a}"
    cards = ""
    for r in reps:
        shutil.copy(SRC / "relatorios" / (r["slug"] + ".md"), OUT / "relatorios" / (r["slug"] + ".md"))
        md = markdown.Markdown(extensions=["toc", "tables", "fenced_code", "sane_lists"],
                               extension_configs={"toc": {"toc_depth": "2-3", "permalink": False}})
        art, toc = md.convert(r["body"]), md.toc
        top = (f'<div class="cact" style="margin-bottom:18px"><a class="btn" href="../relatorios.html">← Relatórios</a>'
               f'<a class="btn" href="{r["slug"]}.md" download>Baixar .md</a></div>'
               f'<p class="sub">Relatório de {br(r["data"])}</p>')
        content = (f'<div class="frame"><div class="docwrap"><nav class="toc" aria-label="Nesta página">{toc}</nav>'
                   f'<article>{top}{art}</article></div></div>')
        (OUT / "relatorios" / f"{r['slug']}.html").write_text(shell(r["titulo"], "rep", content, rel="../"), encoding="utf-8")
        tg = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in [br(r["data"])] + r["tags"])
        cards += (f'<article class="card"><a class="thumb doc" href="relatorios/{r["slug"]}.html" aria-hidden="true" tabindex="-1">{br(r["data"])[:5]}</a>'
                  f'<div class="cbody"><div class="tags">{tg}</div><h3>{html.escape(r["titulo"])}</h3><p>{html.escape(r.get("resumo", ""))}</p>'
                  f'<div class="cact"><a class="btn primary" href="relatorios/{r["slug"]}.html">Ler</a>'
                  f'<a class="btn" href="relatorios/{r["slug"]}.md" download>Baixar .md</a></div></div></article>')
    rel_page = f"""<div class="frame"><div class="hero"><div class="eyebrow">Arquivo datado</div><h1>Relatórios</h1>
<p class="lead">Resumos detalhados guardados com data, para não perder o que foi decidido e feito. Não é um por dia: só entram os que importam. Quando precisar, peça a uma IA para ler o relatório do assunto e se atualizar.</p></div></div>
<section><div class="frame"><h2>{len(reps)} relatório(s)</h2><p class="sub">Mais recente primeiro. Cada um pode ser lido aqui ou baixado em .md para anexar a uma IA.</p>
<div class="grid">{cards}</div></div></section>"""
    (OUT / "relatorios.html").write_text(shell("Relatórios", "rep", rel_page), encoding="utf-8")

    # ---- VPS
    def vcard(n, k, st, d):
        on = st == "ligado"
        return (f'<article class="card vs{"" if on else " off"}"><div class="cbody"><div class="top"><h3>{html.escape(n)}</h3>'
                f'<span class="kind">{k}</span><span class="st">{"Ligado" if on else "Desligado"}</span></div><p>{html.escape(d)}</p></div></article>')
    pj = "".join(
        f'<div class="pj"><h3>{ico(p["ico"], 22)}{html.escape(p["nome"])}</h3><p>{html.escape(p["resumo"])}</p>'
        f'<div class="grid">{"".join(vcard(*sv) for sv in p["servicos"])}</div></div>' for p in VPS_PROJETOS)
    pecas = "".join(f'<div class="step"><b>{html.escape(n)}</b><p>{html.escape(d)}</p></div>' for n, d in VPS_PECAS)
    tipos = "".join(f'<div class="tip"><b>{n}.</b> {html.escape(d)}</div>' for n, d in VPS_TIPOS)
    total = sum(len(p["servicos"]) for p in VPS_PROJETOS)
    vps = f"""<div class="frame"><div class="hero"><div class="eyebrow">Servidor</div><h1>A VPS por dentro</h1>
<p>Tudo o que roda no servidor da UpexFlow, organizado como no EasyPanel: {len(VPS_PROJETOS)} projetos (as pastas) e {total} serviços. Cada projeto reúne serviços de um mesmo assunto.</p></div></div>
<section><div class="frame"><h2>Projetos e serviços</h2><p class="sub">O ponto verde indica serviço ligado; o vermelho, desligado de propósito.</p>{pj}</div></section>
<section><div class="frame"><h2>Tipos de serviço</h2><div class="tips">{tipos}</div></div></section>
<section><div class="frame"><h2>As peças por baixo</h2><p class="sub">O que sustenta tudo, mas não aparece como serviço dentro dos projetos.</p><div class="flow" style="grid-template-columns:repeat(auto-fit,minmax(220px,1fr))">{pecas}</div></div></section>
<section><div class="frame"><h2>Regras de ouro</h2><div class="tips">
<div class="tip"><b>Não apague o authelia-skin.</b> O login de produção passa por ele.</div>
<div class="tip"><b>Domínio direto no EasyPanel pula o login.</b> Serviços protegidos só entram pelo Traefik.</div>
<div class="tip"><b>Bancos guardam dados de verdade.</b> Antes de mexer em um Postgres, faça backup.</div>
<div class="tip"><b>Uma versão do Evolution por vez.</b> A reserva fica desligada para poupar memória.</div></div></div></section>"""
    (OUT / "vps.html").write_text(shell("VPS", "vps", vps), encoding="utf-8")

    # ---- Biblioteca
    chips = "".join(f'<button class="chip" type="button" aria-pressed="false" data-f="{g}">{g}</button>'
                    for g in ("Protótipos", "Mapas", "Banco", "Documentos"))
    lib = f"""<div class="frame"><div class="hero"><div class="eyebrow">Biblioteca privada</div><h1>Peças visuais e documentação</h1>
<p>Protótipos, mapas e o texto que descreve cada decisão do CRM e do Hub. Tudo aqui é provisório.</p></div></div>
<section><div class="frame"><div class="tools"><input id="q" class="search" type="search" placeholder="Buscar por nome, tema ou etiqueta…" aria-label="Buscar">
<button class="chip" type="button" aria-pressed="true" data-f="Todos">Todos</button>{chips}</div>
<div class="grid" id="grid">{''.join(card_art(a) for a in ARTEFATOS)}{''.join(card_doc(d) for d in DOCS)}</div>
<p class="empty" id="empty">Nada encontrado para essa busca.</p></div></section>
<script>(function(){{var f="Todos",q=document.getElementById("q"),cards=[].slice.call(document.querySelectorAll(".card")),chips=[].slice.call(document.querySelectorAll(".chip"));
function run(){{var t=q.value.trim().toLowerCase(),n=0;cards.forEach(function(c){{var ok=(f==="Todos"||(" "+c.dataset.g+" ").indexOf(" "+f+" ")>-1)&&(!t||c.dataset.q.indexOf(t)>-1);c.style.display=ok?"":"none";if(ok)n++}});document.getElementById("empty").style.display=n?"none":"block"}}
function sync(){{[].slice.call(document.querySelectorAll(".snav a.sl")).forEach(function(a){{var h=a.getAttribute("href");if(h.indexOf("biblioteca.html")<0)return;var k=h.indexOf("#")>-1?decodeURIComponent(h.split("#")[1]):"";a.classList.toggle("on",k===(f==="Todos"?"":f))}})}}
function setf(v){{f=v;chips.forEach(function(x){{x.setAttribute("aria-pressed",x.dataset.f===v)}});run();sync()}}
chips.forEach(function(b){{b.onclick=function(){{setf(b.dataset.f);history.replaceState(null,"",b.dataset.f==="Todos"?"biblioteca.html":"#"+b.dataset.f)}}}});
q.oninput=run;document.addEventListener("keydown",function(e){{if(e.key==="/"&&document.activeElement!==q){{e.preventDefault();q.focus()}}}});
function fromHash(){{var h=decodeURIComponent(location.hash.slice(1));if(["Protótipos","Mapas","Banco","Documentos"].indexOf(h)>-1)setf(h)}}
window.addEventListener("hashchange",fromHash);fromHash()}})();</script>"""
    (OUT / "biblioteca.html").write_text(shell("Biblioteca", "lib", lib), encoding="utf-8")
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
    browsers = ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser",
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
    exe = next((p for p in browsers if os.path.exists(p)), None)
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
