# AGENTS.md — ai-hub

Este arquivo é a porta de entrada operacional para qualquer IA, agente ou sessão que vá trabalhar no repositório `ai-hub`.

## Entrada obrigatória

1. Leia **`docs/CONTEXT_ORCHESTRATION.md`** e siga integralmente suas coordenadas **antes de agir**.
2. Leia **`docs/PROJECT_CONTEXT.md`** (estado vivo) e **`docs/FEATURE_VALIDATION_AND_ROADMAP.md`** (frentes + roadmap).
3. Leia os documentos especializados exigidos pela tarefa (`docs/DEPLOY.md`, Dockerfile, configs).
4. Confira sem modificar: `git status --short`, `git log --oneline -20`, `git branch -vv`.

## Regras não negociáveis

- **Nunca expor ou registrar segredos** (tokens, senhas, chaves, OAuth) em docs, Git ou chat.
- **Este repositório é PRIVADO e deve ficar sempre privado** (guarda a biblioteca `docs-site/` com material do negócio). Antes de qualquer push: `gh api repos/cunha-leo/ai-hub --jq .private` deve retornar `true`; se não, parar e avisar Leonardo.
- **Código** no disco local + GitHub (privado); **documentação** no Google Drive (pasta `DeepSeekHarness`).
- **VPS = execução/casa** (agentes, serviços); **material bruto de mídia** fica na máquina local (upexnote).
- **Chaves de API por canal** (telemetria) — nunca reutilizar a mesma chave para fins diferentes.
- **NUNCA `docker restart` em tasks do swarm** → usar `docker service update --force <serviço>`.
- **Deploy, push ou operações destrutivas** somente com autorização explícita de Leonardo.

## Fonte de verdade (prioridade)

1. Código e estado real do repositório/Git + VPS.
2. `docs/PROJECT_CONTEXT.md`.
3. `docs/FEATURE_VALIDATION_AND_ROADMAP.md`.
4. `docs/DEPLOY.md` + arquivos do repo (Dockerfile, configs).
5. Documentação de referência no Google Drive (dossiê DOCX + doc MD).
6. Conversas antigas apenas como contexto complementar.

## Vocabulário do utilizador

- "Ambiente" = o navegador interno do agente (Codex/Claude em Chrome) com os acessos de trabalho.
- **"Abra o ambiente"** (ou "ambiente 1") = abrir/reutilizar uma aba para cada destino principal:
  - EasyPanel/VPS: `https://vps.upexflow.com/`
  - DeepSeek Harness (app): `https://deepseek.upexflow.com/`
  - Hostinger e-mail (caixa `contact@upexflow.com`): `https://hpanel.hostinger.com/email/upexflow.com/`
  - DeepSeek Platform (usage/telemetria): `https://platform.deepseek.com/usage`
- "Harness" / "dsh" = o DeepSeek Harness rodando na VPS (`https://deepseek.upexflow.com`).
- "authai" = a tela de login única (`https://authai.upexflow.com`).

## Documentação viva: docs.upexflow.com (regra permanente)

Toda documentação gerada ou alterada em qualquer frente (comercial, construção do site, projetos como CRM, UpexNote, VPS) deve **também atualizar o `docs.upexflow.com`**. Autorizado por Leonardo em 15/11/2026.

- Fonte: `docs-site/src/` (Markdown) + `docs-site/tools/build.py` (listas `DOCS`, `UPEXNOTE`, `VPS_*`). Gerar: `python3 docs-site/tools/build.py` (nunca `--no-thumbs`). O resultado vai para `docs-site/public/`.
- Publicar: commit + push em `cunha-leo/ai-hub` (privado) e **Deploy** do serviço `docs` no EasyPanel (projeto `ai-hub`, https://vps.upexflow.com/projects/ai-hub/app/docs). Push/deploy seguem exigindo autorização, salvo pedido explícito.
- Menu: grupos "Começar", "UpexNote", "Ferramentas", "Sites". UpexNote é independente de Systems. Nunca colocar segredos, valores reais de infraestrutura nem material editorial/privado.
- Endereços: docs https://docs.upexflow.com · login https://authai.upexflow.com · teste de login https://authtst.upexflow.com · EasyPanel https://vps.upexflow.com
- Drive (raiz Hub-UpexFlow): `01-Comercial` decide, `02-Construcao-do-Site` executa, `03-Projetos` por projeto. O Drive guarda o handoff; o docs mostra o resultado já organizado. Se divergirem, o repositório e o estado real da VPS vencem.
