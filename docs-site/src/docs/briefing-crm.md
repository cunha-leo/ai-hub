> Status: em debate · projeto CRM · registrado em 2026-11-13

# BRIEFING-CRM-UPEXFLOW — documento-mestre para qualquer IA ou pessoa que continue o trabalho

Data: 12/11/2026. Autor: Claude (sessão com Leonardo Cunha). Leia este arquivo inteiro antes de agir. Ele junta o que foi debatido, o que foi decidido, o que está aberto e o que fazer em seguida. Onde algo é recomendação minha e ainda não recebeu "sim" do Leonardo, está marcado como **[RECOMENDADO — aguarda sim/não]**. O que o Leonardo disse com clareza está marcado como **[DECIDIDO]**. O que ficou propositalmente em aberto está como **[ABERTO]**.

Nada neste documento foi executado em servidor. Nenhum SQL foi rodado na VPS. Nenhuma compra foi feita. Nenhum site foi alterado por conta desta frente.

---

## 0. Como trabalhar com o Leonardo

- Fala português do Brasil, dita por voz: palavras estranhas devem ser lidas pelo contexto.
- Quer que a IA **lidere as decisões técnicas**: pesquisar o mercado, escolher e trazer recomendação para ele dizer "sim" ou "não". Não quer texto justificativo nem debate longo. Prefere **material visual e interativo** para decidir.
- Estilo visual: não gosta de preto com laranja pesado nem de aparência "crua". Quer claro, limpo, bonito, com capricho.
- Regras antigas que continuam: analisar antes de alterar; validar visual sempre no Edge dele; sem deploy sem autorização; textos para ele com parágrafos bem espaçados; comandos de terminal com o caminho completo (cd) e o comando inteiro num bloco só.
- Ele não é iniciante: tem VPS, n8n, EasyPanel, Docker, Postgres, domínio, Authelia e experiência de Business Analyst. Não explique o básico.

## 1. Onde isto se encaixa

UpexFlow é um ecossistema de consultoria, sistemas de gestão, central de atendimento e CRM, automações e integrações.

- Sites já no ar (com bloqueio temporário "em desenvolvimento" ligado): Main/Hub (upexflow.com), Services (services.upexflow.com), Automations (automations.upexflow.com). Repositório `cunha-leo/upexflow`, branches `homologacao` (trabalho) e `main` (produção). Futuro: Systems (systems.upexflow.com).
- Documentação no Google Drive, pasta Hub-UpexFlow: `01-Comercial` (time de negócio) e `02-Construcao-do-Site` (time de dev, fonte primária para a IA de código). Esta frente de banco/CRM guarda seus arquivos em `02-Construcao-do-Site/Arquitetura`.
- Infraestrutura (VPS Hostinger 72.61.2.64, EasyPanel em vps.upexflow.com, Docker Swarm, Traefik): projetos vistos no EasyPanel em 12/11: `ai-hub/authelia`, `dsh`, `upexflow`, `evolution-api` (+ banco e redis), `lmsc-db` (Postgres), `n8n`, `upexnote` (+ api e banco). Capacidade lida no painel: 2 núcleos, 7,8 GB de RAM com cerca de 3,5 GB em uso, disco 21 de 96 GB. Sobram uns 4 GB de RAM: **a RAM livre limita o que se pode instalar**.
- Os formulários dos três sites ainda não têm destino. O destino é o CRM descrito aqui.

## 2. A visão do Leonardo (12/11/2026) — [DECIDIDO]

1. **O CRM e o banco são desenhados juntos.** Ele quer pensar banco e CRM como uma coisa só.
2. **CRM próprio, só para uso da UpexFlow.** Feito para a infraestrutura que ele já tem (VPS, Traefik, n8n, Evolution). Um só inquilino (a própria UpexFlow). Não pretende vender o CRM.
3. **Produtos vendidos são separados.** Sistemas de gestão por nicho (BarbeiroPro, OdontoControl, ClínicaPro etc.), AtendeZap white-label e outros SaaS têm **banco independente cada um**, com dados de clientes, credenciais e LGPD próprios. O CRM só guarda o vínculo "esta pessoa virou cliente do produto X".
4. **Escopo do CRM:** catálogo, mapeamento, venda, atendimento, perfil, contexto de entrada e gestão.
5. **A planilha deixa de ser caixa de entrada.** Pode existir só como cópia opcional.
6. **Portas de entrada por enquanto:** (a) tráfego pago (landing/site), (b) DM direto com frase de abertura e link de degustação (Instagram ou WhatsApp), (c) WhatsApp direto. Depois: Facebook, Hotmart, LinkedIn, e-mail. O Leonardo deixou comigo definir se o site leva ao WhatsApp ou ao quiz.
7. **Um repositório só**, sistema modular "de prateleira": módulos ligam e desligam por regra (feature flags, tags). Não é um repositório por módulo.
8. **O diagnóstico (quiz) é caminho de preparação, não barreira.**
9. **Nunca juntar contatos existentes automaticamente.** Só uma pessoa decide, com rastro.
10. **Banco: Postgres** (não MySQL). Schema `catalog` (ofertas, quizzes, canais), schema `hub` (pessoas, entradas, diagnósticos, oportunidades, histórico), schema `inbox` (conversas, na fase 2) e, no futuro, um schema por ramo do ecossistema.
11. **Visão de árvore/estrela:** um centro (hub) com ramos (services → níveis 1, 2, 3 de serviços, profundidade livre), cada ramo com suas tabelas, sempre ligando ao pai. A pessoa pode voltar por canais diferentes e fechar mais de um produto: é preciso rastrear quantos, em que nível, quando e por qual canal.
12. **Exclusão lógica e histórico de alteração** em tudo. Construção em fases.

## 3. O catálogo e o ecossistema (a "árvore")

O catálogo de ofertas é uma árvore: o nível é a posição na árvore, não uma coluna. Exemplos de ramos já definidos pelo negócio:

- Consultoria
- Sistemas (gestão por nicho: clínicas, odonto, estética, salão, barbearia, advocacia, imobiliária, oficina, restaurantes, pet, pousadas; mais central de atendimento e CRM)
- Atendimento e CRM (AtendeZap como produto candidato)
- Automações (8 cards de automação com degustação)
- Integrações
- UpexNote (app separado do ecossistema)

Cada ramo pode ganhar o seu próprio schema depois, ligado a `hub.opportunities`. Modelos de entrega dos sistemas variam: assinatura SaaS direta com a marca dele; implantação sob medida com mensalidade; pré-pronto com dados preenchidos pelo cliente e conexão do WhatsApp por QR code. A degustação não é a implantação.

## 4. Portas de entrada e o fluxo do Instagram

Regras oficiais pesquisadas em 12/11/2026 (confirmar na documentação antes de depender):

- **WhatsApp Business:** resposta livre só dentro de 24 horas da última mensagem da pessoa (a janela renova a cada mensagem dela). Fora disso, só modelo (template) aprovado. Mensagem iniciada pela empresa exige opt-in.
- **Instagram (API oficial):** conta profissional obrigatória; só se responde a quem escreveu primeiro; janela de 24 horas (até 7 dias após clique em anúncio para DM); a etiqueta "Human Agent" permite resposta **humana** em até 7 dias; não existe abordagem fria pela API; ferramentas não oficiais que pedem senha são o que causa bloqueio.
- **LGPD:** não há prazo fixo para leads; é preciso definir prazo de retenção, eliminar ou anonimizar ao término e manter registro das eliminações (arts. 15 e 16). Pedido do titular: confirmação imediata, acesso detalhado em até 15 dias.

**Fluxo da degustação por DM [RECOMENDADO — aguarda sim/não]:**
1. Leonardo (ou a IA, manualmente) envia a frase de abertura com um link de degustação. Envio humano, nenhuma automação na conta do Instagram.
2. O link é rastreável: um código por pessoa, abre uma página do próprio site.
3. Ao clicar, gera o evento `link.clicked`: o n8n avisa o Leonardo na hora e a página abre a captação com consentimento (opt-in).
4. A pessoa escolhe continuar no WhatsApp ou no quiz. Quando escreve, a janela de 24 horas abre.
5. O identificador do Instagram é o ID do provedor, não o @. O telefone novo é ligado à mesma pessoa pelo código do link.

**Site: WhatsApp ou quiz? [RECOMENDADO]:** o formulário leva ao quiz (que pré-carrega nome, e-mail, telefone e desafio), e ao fim oferece "continuar no WhatsApp" com consentimento. Quem chega por DM ou WhatsApp pode fazer o quiz depois, como preparação.

## 5. O que o CRM precisa ter (módulos) — pedido do Leonardo em 12/11

Lista que ele pediu e que o protótipo deve cobrir:

| Módulo | O que é |
|---|---|
| Dashboard | Entradas por porta, IA x humano, conversas aguardando, janelas perto de fechar |
| Conversas | Caixa de entrada multicanal, vários atendentes, IA liga/desliga, assumir/devolver |
| Funil | Etapas e onde cada contato está |
| Contatos | Pessoas, identidades, canais, consentimento, revisão de duplicidade |
| **Agenda** | Agendamentos com cancelamento e histórico, lembretes |
| Agente IA | Tom, regras, o que pode e não pode, pausa quando humano assume |
| Campanhas | Só para quem tem consentimento; janela de 24 h; modelos aprovados |
| Relatórios | Entradas, conversão, atendimento, origem dos ganhos (respeitando visibilidade) |
| Integrações | Webhooks, API, **MCP**, links rastreáveis, fluxos do n8n |
| Financeiro | Propostas e valores previstos. **Módulo opcional**, desligado por padrão |
| Conexões | WhatsApp, Instagram, site/quiz, e-mail |
| Equipe e acesso | Setores, papéis, permissões, **escopo de visibilidade** |
| Configurações | LGPD (retenção, registro de eliminações, exportação), modelos, horários, módulos, auditoria |

Etapas do funil [RECOMENDADO]: Entrou → Diagnóstico → Em conversa → Proposta → Degustação/Demo → Ganho → Perdido.

## 6. Permissões e visibilidade — requisito novo do Leonardo (12/11)

Texto dele, em síntese: cada atendente só vê as suas conversas; cada setor vê as suas; o gestor de um setor vê todas as daquele setor; o gestor de RH vê as do RH; o dono (ele) vê tudo; ele quer distribuir permissões e visibilidade para quem quiser.

**Modelo proposto [RECOMENDADO — aguarda sim/não]:**

- **Setores** (teams): por exemplo Atendimento, Comercial, RH. Um usuário pertence a um ou mais setores.
- **Papéis** (roles): Dono, Gestor de setor, Atendente, e papéis personalizados.
- **Escopo de visibilidade** por papel: `own` (só o que lhe foi atribuído), `team` (tudo dos seus setores), `all` (tudo).
- **Matriz de permissões** por papel: ver dashboard, responder conversas, mover cards, editar agente IA, ver relatórios, gerenciar equipe, configurações e LGPD, eliminar dados. Editável pelo Dono.
- **Concessões individuais** (grants): o Dono pode dar a um usuário acesso extra a outro setor ou a uma conversa, sem mudar o papel dele. Cada concessão tem quem deu, quando e até quando.
- **Fila do setor:** conversas ainda sem responsável. Opção ligável por setor: atendentes veem a fila ou não (padrão: não).
- **Transferência:** passar uma conversa a outro atendente ou setor leva o histórico e registra quem passou.
- **Aplicação no banco, não só na tela:** usar Row Level Security do Postgres, com a política baseada no usuário da sessão, para que um erro de interface não vaze conversa de outro setor.
- **Auditoria:** registrar quem consultou o quê em dados pessoais (útil para LGPD).
- O login passa pelo Authelia que já existe na VPS (2 fatores). **[RECOMENDADO]**

## 7. O desenho técnico

### 7.1 Camadas

1. **Portas** (sites, DM, WhatsApp) → 2. **Captação** (formulário, quiz, link rastreável) → 3. **n8n** (cérebro: recebe, valida, decide, grava, avisa) → 4. **Hub em Postgres** (memória do negócio) → 5. **Atendimento** (tela de conversa) → 6. **IA** (agentes) → 7. **Saídas** (aviso ao dono, retenção LGPD, produtos vendidos).

### 7.2 Captação à prova de queda

Site → fila local em SQLite (pendente/enviado) → n8n → Postgres numa só transação. Idempotente pelo identificador da entrada: reenviar nunca duplica. O n8n confere a fila algumas vezes ao dia.

### 7.3 Banco — resumo do v4 (detalhes em `REVISAO-BANCO-CRM-v3-para-v4.md`)

- Separar **fatos** (`events`, só acrescenta) de **mudanças de estado** (`state_history`, só acrescenta). O status atual deixa de ser "o último evento".
- **Diagnósticos** como realização (`diagnoses`) separados do modelo de questionário; respostas com origem (pessoa, atendente, IA) e versões; `answer_options` para múltipla escolha.
- **Identidade:** contatos separados de identidades (e-mail, telefone, ID de rede). WhatsApp é canal, não tipo de identidade. Telefone sempre normalizado (internacional). `contact_link_reviews` para duplicidade: nunca junta sozinho.
- **Entradas e oportunidades:** `entries`, `entry_interests`, `entry_opportunities` (muitos para muitos), `opportunity_stages` no catálogo.
- **Entregas:** `delivery_attempts`, único por (entrada, destino, finalidade); `external_refs`.
- **Equipe e trabalho:** `staff`, `tasks`; `organizations` já na v1.
- **Atendimento (fase 2, schema `inbox`):** `conversations`, `messages`, `assignments`, `control_changes` com trava otimista para a IA não responder depois que um humano assume.
- **Novas peças pedidas em 12/11:** `teams`, `team_members`, `roles`, `role_permissions`, `visibility_grants`, `access_log`; agenda (`appointments`, recursos, disponibilidade, `appointment_history`); `erasure_log` (LGPD).
- Primeira versão operacional [RECOMENDADO]: pessoas, entradas, diagnósticos, oportunidades, histórico, entregas, referências externas e equipe/permissões. Atendimento, agenda e financeiro ficam desenhados e entram nas fases seguintes.

### 7.4 Retenção [RECOMENDADO — aguarda sim/não]

Lead sem resposta: 12 meses desde a última interação, depois anonimiza. Conversa sem venda: 24 meses. Cliente: contrato mais 5 anos. Pedido de eliminação do titular: imediato, resposta em até 15 dias. Tudo com registro imutável de eliminações. Confirmar com o Leonardo (e, se possível, com orientação jurídica).

### 7.5 MCP

Expor o Hub por um servidor MCP permite que Claude e outros agentes consultem contatos, tarefas e histórico. Regras: começar somente leitura; token com escopo (o mesmo modelo de visibilidade da seção 6); tudo auditado; nunca expor dados de produtos vendidos por esse caminho.

### 7.6 Padrão modular

Monólito modular num repositório. Cada módulo é uma pasta com liga/desliga por flag e regra. Módulo desligado não quebra os outros. O CRM fica num schema próprio para poder ser extraído depois.

## 8. A camada de atendimento — [ABERTO] três possibilidades

| Opção | O que é | Prós | Contras / pontos a provar |
|---|---|---|---|
| **A. Construir a caixa de entrada própria** | Conversa, IA e equipe feitas do zero sobre o Hub | Controle total; encaixa 100% no modelo do Hub | É a parte mais cara (WhatsApp oficial, Instagram, janelas de 24 h, anexos, tempo real). Semanas de trabalho |
| **B. Clonar o AtendeZap (TurboSaaS)** | White-label com código do Leonardo; roda na Lovable com banco na Lovable (Supabase); edição pelo GitHub | Já tem inbox, IA, kanban, campanhas, equipe, API e webhooks; não pesa na VPS; a demo mostra as 12 áreas | WhatsApp-only (Instagram não evidenciado); modelo de dados não é o do Hub; banco fica fora da VPS até migrar; "Assumir", fila e concorrência **não comprovados** (a demo é somente leitura); provedor do WhatsApp (oficial ou não) não confirmado. Custo estimado: assinatura Lovable de US$25 ou mais por mês (cerca de R$130); regras de clone a confirmar (conta nova, reembolso TurboSaaS de 7 dias a confirmar) |
| **C. Chatwoot (template do EasyPanel)** | Caixa de entrada multicanal pronta | WhatsApp oficial, Instagram, atribuição, API/webhook | Pesado (estimativa de cerca de 2 GB de RAM, a medir) numa VPS com cerca de 4 GB livres; funil/kanban não é o foco |

Também disponíveis em template no EasyPanel (vistos em 12/11): Twenty CRM, EspoCRM, SuiteCRM, Typebot, Cal.com (agenda), Metabase (relatórios), NocoDB, Baserow, Directus (painel sobre SQL). O Leonardo avaliou que **talvez o AtendeZap não sirva como base do CRM** e que pode ser necessário adaptar algo próprio; deixou todas as opções abertas. Em qualquer caso, **o Hub em Postgres continua sendo a memória única**; a camada de atendimento é substituível.

Teste de decisão (somente depois de existir clone ou instalação): 1) conversa chega e o contato é localizado; 2) humano assume e a IA pausa; 3) evento chega ao n8n; 4) resposta sai pela API dentro da janela; 5) fora da janela só sai modelo; 6) visibilidade por setor funciona.

## 9. O que já existe como protótipo (arquivos desta frente) — ATUALIZADO

Fase de debate encerrada em 12/11 (19:02); agora é execução. Arquivos vigentes:

- `upexflow-crm-agora.html` — protótipo do que será construído primeiro.
- `upexflow-crm-futuro.html` — o sistema completo; o que não entra na v1 leva a etiqueta "Futuro".
- `upexflow-mapa-vivo-crm.html` — mapa vivo v4: fluxo em camadas com 17 cenários (14 Agora, 3 Futuro), orquestração, ~50 tabelas por schema, telas × permissões e decisões.
- `upexflow-orquestracao-e-agentes.html` — Maestro, peças, os agentes (Mel, Flora, Nina, Laura, Toni, Mateo no Agora; 5 no Futuro), quando acordam, regras e limites.
- `upexflow-hub-schema-v3.sql`, `REVISAO-BANCO-CRM-v3-para-v4.md` — banco (v4 ainda por escrever em SQL).
- Substituídos (não usar): `upexflow-prototipo-atendimento.html` (v3) e o mapa vivo anterior.
- No Drive: `AtendeZap-Reavaliacao-2026-11-07.md`, `TurboSaaS*.md`, `Jornada-e-Niveis-de-Atendimento.md`.

Os protótipos usam dados fictícios e não enviam nada.

### 9.1 Escopo Agora vs Futuro (decidido em 12/11)

**Agora:** estrutura (menu, temas, zoom, alertas com sininho), Dashboard com bloco "Em alerta", Conversas completa, Funil com valor provisório e "Marcou pago" manual, Contatos, Agenda (comparecimento fase 1, cancelamentos, follow-up confirmado por humano, pedido pendente se a agenda falhar), Agente IA (equipe de 6 agentes, Orquestração, Monitor, Telemetria básica, Integrações), tela "Fale com a Mel", reserva de motor de IA, Módulos ativos, resumo diário, Conexões com chave de manutenção e SQLite pendente, avisos em 3 níveis, Equipe e acesso com hierarquia, Desempenho (dono, gestor, atendente; metas em cascata), Financeiro manual com base pronta para gateway, Relatórios essenciais, LGPD básico.

**Futuro:** Campanhas com IA, gateway automático, carrinho, cobrança recorrente e suspensão, multiempresa e planos, testes programados de motor, comparecimento fase 2 (IA sugere, humano confirma), time completo de IAs (RH, Marketing, Publicidade, Tráfego, CEO), marca completa, ranking e metas avançadas.

### 9.2 Orquestração e contingências

- **Maestro**: orquestrador "mãe" feito de regras e estado (n8n + código), não é um modelo de IA; regras e estado primeiro, IA só no ambíguo. Chama peças pequenas e isoladas (Entrada, Atendimento, Agendamento, Follow-up, Fim de conversa, Central de avisos, Resumo diário, Pagamento manual). Evento padrão: nome, origem, status, resultado, duração, erro; peça sem batimento = "parada".
- **Motor de IA** = o modelo/provedor que "pensa" para os agentes; principal e reserva são configuração (Telemetria), a trocar sem mexer no desenho.
- **Contexto mora no Hub**: permite trocar de motor de IA sem perder o fio.
- **Nada que entra se perde**: pendentes em SQLite + reprocessamento idempotente; chave de manutenção por conexão.
- **Agendamento falho** vira pedido pendente + alerta crítico. **Follow-up com falha** informa quantas pessoas deveriam ter recebido.
- **Avisos fora do CRM** em 3 níveis (crítico, importante, informativo): WhatsApp específico + e-mail independente + painel.
- **Hierarquia**: todo alerta, meta e responsabilidade tem responsável; cargo vago sobe; metas descem dono → gestor → equipe; atendente não vê números dos colegas por padrão.

### 9.3 Pagamento e modelos de venda

- Manual agora (Pix/QR por WhatsApp, "Marcou pago" + forma); registro com origem manual/gateway, código externo, webhook reservado, idempotência.
- InfinitePay (docs oficiais): link por API, webhook sem assinatura (confirmar na consulta de status), sem recorrência nem sandbox. Gateway escolhido: o "SaaS" lembrado pelo Leonardo (nome comercial a registrar).
- Cobrança/suspensão por data e confirmação do gateway, nunca por julgamento da IA; suspensão em etapas (só leitura), prazo longo, pacote de dados, reativar com um clique. Contrato LGPD (cliente controlador, UpexFlow operador) a revisar com advogado.
- Modelos de venda do CRM: ver doc do Projeto `crm-hierarquia-modelos-de-venda`.

### 9.4 Equipe de IA (decidido em 12/11, noite)

Nomes fictícios por enquanto. **Maestro** é o capitão: regras e estado, sem IA, manda em todos. Seis agentes no Agora:

| Agente | Função | Peças que cuida | Responde a |
|---|---|---|---|
| **Mel** | Gestora do negócio: vê funil, agenda, atendentes, parados e conversão; cobra por tarefa e avisa o dono. Tem tela "Fale com a Mel" no CRM. | Resumo diário | Gestor humano ou dono |
| **Flora** | Atendimento e recepção, todos os canais: primeiro contato, dúvida, qualificação | Entrada, Atendimento, consulta à Base de conhecimento | Mel |
| **Nina** | Vendas: convence, objeções, proposta, agendamento | Agendamento, Pagamento manual | Mel |
| **Laura** | Retenção e relacionamento: lembrete, comparecimento, cancelamentos, parados, follow-up | Follow-up, Fim de conversa | Mel |
| **Toni** | Sentinela técnico: detecta e avisa, não age sozinho | Central de avisos, Monitor | Mateo |
| **Mateo** | Gestor de TI e IA: backup, eliminação e retenção (LGPD), segurança, integrações, motores e custos, relatório semanal | Backup, Eliminação, Segurança e integrações, Motores, manutenção da Base de conhecimento | Dono |

Futuro: Rosa (RH), Mila (Marketing), Cora (Publicidade), Tomás (Tráfego), Otto (CEO, visão executiva).

Regras de projeto:
- **Só acordam quando acionados.** Monitoramento contínuo é regra fixa (custa nada); a IA só interpreta. Flora, Nina e Laura acordam por evento; Toni faz 2 a 3 varreduras por dia mais o pendente do SQLite (alerta crítico sai por regra, sem esperar); Mateo acorda quando o Toni escala, no relatório semanal e no botão; Mel acorda quando um indicador cruza o limite, no resumo de início e fim do dia e no botão.
- **Teto de consumo por agente**, com aviso a 80%; ao estourar, a tarefa cai para regra fixa ou humano. Intervalos e tetos são configuração.
- **Agentes não conversam livremente**: pedido estruturado (tarefa registrada) passando pelo Maestro, com limite de passos.
- **Irreversível, em massa ou com dinheiro exige clique humano** (eliminar dados, desligar integração, restaurar backup, enviar follow-up).
- Cada agente tem prompt próprio e pequeno; modelo mais barato para triagem e repetição, o melhor para vendas e decisões complexas.
- Se perguntarem, o agente diz que é assistente virtual e oferece o humano.
- **Motor de IA** é só o modelo/provedor que "pensa" para os agentes; principal e reserva são configuração (Telemetria), a decidir no teste.
- **Base de conhecimento (RAG)** no Agora para Flora, Nina e Laura (catálogo, FAQ, preços, políticas), em pgvector no Postgres; busca respeita empresa e setor; sem dados pessoais de contatos (se entrarem, eliminação apaga também os vetores); sem trecho claro o agente não inventa e passa a um humano. Procedimentos técnicos (Toni, Mateo) e bases por cliente ficam para o Futuro.
- Cookies e consentimento: aviso de cookies é do site (rejeitar não essenciais); o CRM guarda o registro de consentimento (quem, quando, o quê, revogação); no WhatsApp valem o aceite e o "SAIR". Textos finais a revisar com advogado.

## 10. Decisões pendentes do Leonardo (sim ou não)

1. Retenção das entradas (seção 7.4).
2. Monólito modular num repositório, na VPS, com flags por módulo.
3. Login pelo Authelia com 2 fatores e tabela de equipe desde o início.
4. Fluxo do Instagram com link rastreável e envio humano (seção 4).
5. WhatsApp: Evolution API só em teste; produção na API oficial com modelos aprovados.
6. Regras IA/humano: IA para ao humano assumir; só volta se devolvido; extrações da IA ficam como sugestão.
7. Identidade e funil: em conflito, canal confirmado vence, senão e-mail; nunca juntar automaticamente; organizações na v1; etapas do funil da seção 5; site leva ao quiz.
8. Modelo de permissões da seção 6 (setores, escopos, concessões, RLS).
9. Camada de atendimento: A, B ou C (seção 8). Pode ficar em aberto até o teste.
10. Decidido em 12/11 (noite): quem marca "concluído" é quem atendeu; o gateway é o "SaaS" que ele lembrava (registrar o nome comercial e checar taxas antes de integrar). Em aberto: qual provedor/modelo de IA é principal e qual é reserva (configuração, não muda a estrutura; pode ser decidido no teste).

## 11. Próximos passos sugeridos

1. Leonardo responde sim/não às decisões da seção 10.
2. Atualizar `REVISAO-BANCO-CRM-v3-para-v4.md` com este documento.
3. Escrever o **SQL v4 da primeira versão** (catalog, hub, equipe/permissões com RLS), testar em Postgres temporário, nunca na VPS sem autorização.
4. Em paralelo e sem compromisso: se o Leonardo quiser, fazer o clone do AtendeZap e rodar o teste de decisão; medir a RAM real antes de instalar Chatwoot.
5. Criar os fluxos do n8n (entrada do site, clique no link, mensagem recebida, retenção) só depois do banco aprovado.
6. Conectar os formulários dos três sites ao destino; criar a página Systems (a seção de contato já está guardada em `SECAO-CONTATO-SYSTEMS-guardada.md`); páginas de Termos e Cookies; canal "Falar com uma pessoa".
7. Atualizar `HANDOFF-DEV.md` e o compilado depois de cada marco.

## 12. Pendências do site que continuam valendo

Formulários sem destino; quizzes reais; página Systems; Termos e Cookies; canal humano (`UPEX_HUMAN_URL` / `AUTOMATIONS_HUMAN_URL`); abrir o site ao público (`gate-apply.sh off`) só com autorização; overflow da Automations entre 941 e 1000 px; regex residual da Main que ainda aceita `encontrar-sistema`.

## 13. Fontes consultadas em 12/11/2026

- Confidata — LGPD comentada (término e eliminação), arts. 15 e 16.
- Política do WhatsApp Business (janela de 24 horas, modelos).
- Documentação e guias sobre a Instagram Messaging API (janela, Human Agent, ausência de abordagem fria).
- AWS Well-Architected SaaS — feature flags por inquilino.
- EasyPanel do Leonardo (projetos instalados e catálogo de templates) e demo pública do AtendeZap, ambos lidos em 12/11.
