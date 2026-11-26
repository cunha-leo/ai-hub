# UpexNote Premium Web — desenvolvimento R04

**Status: aplicação Web implementada em primeira fatia, ainda não homologada e sem deploy público.** O produto já está em repositório privado separado, `cunha-leo/upexnote-web`, branch `feat/saas-foundation`. Essa aplicação é distinta da landing comercial `modules/upexnote-web` do Hub.

## Continuidade com o Desktop Personal v0.45

A primeira UI usa React 19/TypeScript e aproveita **diretamente o CSS de temas aprovado do Desktop** (12 temas, tokens, densidade e tipografia). Mantém navegação lateral de prateleiras, estados de erro/vazio e referência RAW → CLEAN → Prévia estruturada → Caderno, sem alterar código, instaladores ou a `main` Desktop `f6f0d807`.

A Web já contém quatro ambientes operacionais: Transcrever (importação RAW textual explícita), Biblioteca com busca e paginação, Cadernos com organização e edição textual inicial, e Definições com aparência e conta. O editor rico e toda a matriz funcional do Desktop ainda exigem portabilidade gradual e aceite.

## API, persistência e cache

A API inicial FastAPI/SQLAlchemy implementa autenticação em conta de desenvolvimento, sessão revogável em cookie HttpOnly, proteção CSRF, isolamento por workspace e tipos de conhecimento independentes. Operações `operation_id` idempotentes e versões por entidade permitem detectar conflitos, exclusões lógicas e recuperar deltas por cursor. RAW não pode ser atualizado; CLEAN/preview/nota têm lin. de origem e vida própria.

A arquitetura de execução usa PostgreSQL. A primeira migração **Alembic `0f0c6b96dbd0`** foi versionada no repo Web, aplicada em SQLite sintético e validada com `alembic check` (sem diferenças de schema). **PostgreSQL 17 real continua pendente**, pois o daemon Docker local não estava disponível nesta sessão. A aplicação Web usa cache de memória React Query (30s), invalidado ao sair/trocar de conta, e polling de alterações incremental. Não supor que a sincronização Desktop→Web já está funcionando: a bridge SQLite/outbox ainda é pendência.

## Proteção da mídia e privacidade

O UpexNote **não hospeda os áudios/vídeos originais do Recorder na VPS**. O primeiro fluxo Web recebe apenas texto RAW deliberadamente inserido/importado, nunca captura áudio automaticamente. Envio transitório a provedores STT e tratamento de segredos BYOK ainda devem ser implementados antes do lançamento, com consentimento e limpeza. Dados derivados terão retenção, autorização e exclusão a validar.

## Evidências técnicas (26/11/2026)

- React/TypeScript/Vite: build de desenvolvimento aprovado.
- API: cinco testes automatizados aprovados (auth/revogação/CSRF, RAW/CLEAN, idempotência, isolamento tenant, paginação, delta, conflito, tombstone).
- Frontend: dois testes automatizados aprovados (12 temas e conflito).
- Browser Edge local headless: nove verificações E2E aprovadas com dados fictícios, incluindo login, RAW, Biblioteca, CLEAN, Caderno, tema Nord, viewport móvel, logout e re-login; o menu móvel foi corrigido após inspeção visual.
- Nenhum deploy, migração de dados reais, chamada paga de IA ou integração com VPS.

## Pendências de produção

Integração real PostgreSQL 17, migrations, identidade/assinatura Premium, segurança de produção, bridge SQLite Desktop/Web, resolver conflitos offline e testes S01–S07, performance multi-tenant e paridade do Caderno rico/diarização das fontes derivadas. A nova aplicação Web não deve ser anunciada como homologada antes desses gates.

Referências de continuidade: Recovery R04 PLANEJAMENTO FULL, `docs/WEB_SAAS_R04_HANDOFF.md` e `docs/QA_AND_ACCEPTANCE.md` no novo repositório; baseline Desktop v0.45 em `cunha-leo/upexnote`.
