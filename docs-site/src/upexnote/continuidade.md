# Documentos e continuidade

Como uma pessoa ou uma IA retoma o UpexNote sem se perder e sem refazer o que já existe.

## Fonte de verdade, em ordem

1. O código e o estado real do Git.
2. `AGENTS.md`.
3. `docs/PROJECT_CONTEXT.md`: o contexto vivo, com cada decisão, teste e correção.
4. Documentos de arquitetura da frente (Caderno, Arquitetura, Suporte, Data Studio).
5. `docs/UX_PRODUCT_STANDARD.md`.
6. `docs/FEATURE_VALIDATION_AND_ROADMAP.md`: prioridade e estado futuro.
7. Ideias futuras e evolução de IA e mídia, **só como possibilidade**.
8. Conversas antigas, só como contexto complementar.

Documentação desatualizada conta como entrega incompleta. Se o código e o texto divergirem, vale o código.

## Mapa dos documentos

| Documento | Para que serve |
|---|---|
| `README.md` | Porta de entrada pública: o que é, demonstrações, estado e estrutura |
| `AGENTS.md` | Regras do repositório e protocolo de inicialização para IAs |
| `docs/CONTEXT_ORCHESTRATION.md` | Porta única: ordem, necessidade e profundidade de leitura |
| `docs/PROJECT_CONTEXT.md` | Contexto vivo: estado, decisões, testes e registro de atualizações |
| `docs/FEATURE_VALIDATION_AND_ROADMAP.md` | Frentes, estados, backlog e critérios |
| `docs/PRODUCT.md` | Produto, entregas e princípios |
| `docs/ARCHITECTURE.md` | Limites técnicos, serviços, dados e operação |
| `docs/NOTEBOOK_ARCHITECTURE.md` | Contrato do Caderno e de seus limites |
| `docs/DATA_STUDIO_ARCHITECTURE.md` | Limites do Data Studio |
| `docs/SUPPORT_ARCHITECTURE.md` | Modelo do suporte |
| `docs/UX_PRODUCT_STANDARD.md` | Critério de aceite de experiência |
| `docs/AI_MEDIA_EVOLUTION.md` | Memória de produto para IA, leitura e mídia |
| `docs/FUTURE_PRODUCT_IDEAS.md` | Ideias e hipóteses, sem compromisso |
| `docs/ACCOUNT_CONTINUITY_HANDOFF.md` | Passagem entre contas e agentes |
| `docs/NEW_ACCOUNT_BOOTSTRAP_PROMPT.md` | Inicialização prática de uma conta nova |
| `docs/handoff/` | Prompts de retomada datados (agosto de 2026) |
| `ops/vps/` | Scripts de backup, firewall e arquivo de evidências |

## Antes de agir

1. Ler a orquestração de contexto e seguir suas coordenadas.
2. Ler o contexto vivo, o roadmap, o padrão de UX, o README e o `AGENTS.md`.
3. Ler os documentos da frente (por exemplo o do Caderno para qualquer trabalho em prévia ou Caderno).
4. Conferir **sem modificar**: status do Git, últimos commits e a estrutura relevante. Se a branch estiver atrás da `origin/main`, ler as versões de lá antes de assumir o arquivo local como o certo.
5. Preservar mudanças que já estão na pasta de trabalho. Descobrir o que existe antes de propor algo novo.

## Regras que não se negociam

- Nada de segredos, tokens, senhas, áudio, vídeo ou transcrições privadas em lugar nenhum.
- O produto é local-first: material bruto só sai com ação e consentimento explícitos.
- Raw, clean, prévia e nota do Caderno são camadas distintas. Nenhuma sobrescreve outra.
- Cada domínio novo do banco ganha um schema próprio em inglês.
- Uma tela só está pronta quando a função opera de ponta a ponta.
- Nada de deploy, push ou operação destrutiva sem autorização específica de Leonardo.
- Material pessoal e editorial fica fora do repositório do produto.

## Disciplina de build e entrega

- O empacotamento do aplicativo **não reempacota o worker Python**. Se uma mudança mexe no worker, é preciso gerar o worker de novo antes do instalador. Esquecer produz um instalador com backend antigo, e o sintoma é silencioso: nada falha, a função só não aparece.
- Entregar em **fatias pequenas**: uma ou duas funções por vez, com build, versão nova, commit e push.
- Nunca usar `git add -A`: listar os arquivos de forma explícita.
- Ao fechar uma etapa: validar (inclusive visualmente), atualizar o contexto vivo e o roadmap, fazer um commit claro e o push.

## Vocabulário do Leonardo

"**Ambiente**" é o navegador interno do agente, com os acessos de trabalho abertos: Google Cloud do projeto, GitHub, EasyPanel, Hostinger e o webmail de contato. Não é uma pasta nem um documento.

## Responsabilidade intelectual

Leonardo é o arquiteto principal do UpexNote e responsável por suas decisões. Quem retomar o trabalho deve distinguir sempre: **arquitetura e direção** (dele), **análise e execução assistidas** (da IA) e **evidência de implementação e validação**. Não o reduza a "programador", e também não sugira que ele não sabe construir software: ele escolheu não usar "Developer" como rótulo profissional principal, e isso é posicionamento, não limitação.
