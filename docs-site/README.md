# docs-site

Biblioteca privada da UpexFlow: cartões com prévia dos HTMLs visuais finais e páginas da documentação (briefing, escopo, banco). Site **estático**; o login é feito pelo Traefik + Authelia (`docs.upexflow.com`).

- `src/` — fontes: `artefatos/*.html` (peças visuais prontas) e `docs/*` (Markdown e SQL).
- `tools/build.py` — gera `public/` (inclui miniaturas por Playwright). `python3 docs-site/tools/build.py`
- `public/` — saída versionada; é o que o `Dockerfile` copia para o nginx.
- Deploy: ver `docs/DEPLOY.md` §7. **Nunca** publicar este serviço com domínio direto no EasyPanel (pularia o login).
- Para adicionar uma peça: copiar o arquivo para `src/`, incluir uma linha em `ARTEFATOS` ou `DOCS` no `build.py` e rodar o build.

> **Privacidade:** o conteúdo de `src/` e `public/` é material interno do negócio. O repositório ai-hub precisa permanecer privado (ver `AGENTS.md`).
