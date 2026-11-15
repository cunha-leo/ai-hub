# Revisão do banco v3 à luz da visão de 12/11/2026 — proposta de desenho (v4)

Status: proposta para debate. Nenhum SQL novo foi escrito e nada foi executado. O v3 continua só como rascunho testado em Postgres temporário. Base desta revisão: o texto "Debate com outra IA" do Leonardo (12/11) e o arquivo `upexflow-hub-schema-v3.sql`.

## 0. Resumo em dez linhas

1. O núcleo do v3 serve: `catalog`/`hub`, árvore de ofertas, contatos separados de identidades, entradas, oportunidades, questionário versionado, consentimentos, eventos e entregas.
2. Faltam três peças centrais: a realização do diagnóstico (hoje as respostas ficam penduradas na entrada), a separação entre acontecimento e estado, e a resolução de conflito de identidade (o v3 proíbe o conflito em vez de representá-lo).
3. Falta uma camada inteira de atendimento (conversas, mensagens, fila, responsável, controle IA/humano). Ela entra como segunda fase, num schema próprio.
4. Correção mais importante: hoje o status de uma entrada é "o último evento", e a oportunidade nem tem histórico. Passa a existir um histórico de mudanças de estado por entidade, que só aceita novas linhas.
5. Regra nova de identidade: nunca juntar dois contatos existentes automaticamente. Só uma pessoa decide, com rastro.
6. Cadastro e diagnóstico ficam separados: cadastro mora em contato e identidades; diagnóstico mora na realização e nas respostas, com a origem de cada resposta (pessoa, atendente, IA).
7. Fonte da verdade: o hub (Postgres) para pessoas, entradas, diagnósticos, oportunidades e histórico. O n8n executa. A planilha é cópia provisória e nunca fonte.
8. Primeira versão operacional: pessoas, entradas, diagnósticos, oportunidades, histórico, entregas e referências externas. Atendimento, experiências, tarefas e agenda ficam desenhados mas fora do primeiro SQL.
9. Nada de multi-empresa agora, mas o CRM fica num schema próprio para poder ser extraído depois.
10. Há dez decisões suas em aberto, na seção 8.

## 1. O que o v3 já atende, atende em parte, ou não contempla

| Tema | Situação | Observação |
|---|---|---|
| Separação `catalog` e `hub` | Atende | Mantém. |
| Ofertas em árvore | Atende | Mantém. O caminho `hub/services/...` e o `schema_name` continuam úteis. |
| Contato separado de identidades | Atende em parte | A regra "uma identidade viva só pode pertencer a um contato" impede representar o conflito e-mail do contato A com telefone do contato B. |
| Entrada para cada chegada | Atende em parte | A entrada guarda um só interesse e uma só oportunidade. Uma chegada pode envolver duas ofertas, e várias entradas podem fazer parte da mesma negociação. |
| Oportunidades | Atende em parte | Só tem aberta, ganha e perdida. Falta etapa, responsável, motivo de perda, temperatura de interesse e histórico. |
| Questionário, pergunta e alternativa versionados | Atende | Mantém. |
| Respostas | Atende em parte | Pendura na entrada. Não há realização do diagnóstico, nem origem da resposta, nem histórico de correções. Múltipla escolha não cabe com uma só alternativa por linha. Nada garante que a pergunta pertence ao questionário da entrada. |
| Consentimentos | Atende | Mantém, só precisa ficar protegido contra alteração (item J). |
| Eventos | Atende em parte | Mistura fato e estado. Aponta só para entradas. O papel do n8n pode alterar eventos. |
| Entregas | Atende em parte | Sem chave da operação, sem registro de tentativas, sem regra contra duplicar a mesma entrega. |
| Preservação do que foi recebido | Atende | `raw` e a cópia da chave da pergunta ficam. |
| Reenvio idempotente | Atende em parte | O id da entrada impede duplicar no banco, mas não na planilha, no e-mail ou no CRM. |
| Empresa | Não contempla | É texto no contato. |
| Páginas, demonstrações, testes | Não contempla | Não há registro de experiência nem de participação. |
| Atendimento, mensagens, fila, IA e humano | Não contempla | |
| Tarefas, retornos, follow-up | Não contempla | Só texto livre em eventos. |
| Ids de sistemas externos | Não contempla | Previsto, nunca desenhado. |
| Métricas | Não contempla | Devem sair de visões sobre o histórico, não de tabelas próprias. |

## 2. Como ficam as entidades e as responsabilidades

Não é um schema por camada. A proposta usa poucos schemas:

- `catalog`: o que a UpexFlow oferece e como se chega a isso.
- `hub`: pessoas, empresas, entradas, diagnósticos, oportunidades, histórico, operação, entregas.
- `inbox` (segunda fase): conversas, mensagens, fila, responsável, controle IA/humano. É o schema que pode virar produto à parte.
- Schemas de produto (`systems`, `automations`, `consultoria`, `integracoes`, `upexnote`): como já decidido, cada ramo com suas tabelas.

### 2.1 Catálogo (`catalog`)

- Mantém: `channels`, `offerings`, `destinations`, `questionnaires`, `questions`, `question_options`.
- Novo: `experiences` — cada experiência de uma oferta (landing, vídeo, simulação, demonstração interativa, teste pelo WhatsApp, período de avaliação). Tem oferta, tipo e chave. Fica fora da árvore de ofertas, como você pediu. Entra na segunda fase, mas a oferta já reserva o relacionamento.
- Novo: `opportunity_stages` — etapas do funil por tipo de oferta (um SaaS e uma solução personalizada têm etapas diferentes). Evita um funil único.
- Novo: `channel_accounts` — conta ou número de atendimento por canal. Entra com o atendimento.

### 2.2 Pessoas e empresas (`hub`)

- `contacts`: pessoa. Perde o campo de texto da empresa.
- `contact_identities`: e-mail, telefone, redes sociais. Passa a ter normalização forte do telefone (formato internacional) e um marcador de verificado. WhatsApp deixa de ser um tipo de identidade: é uma capacidade do telefone e um canal. O mesmo número não vira duas identidades.
- `contact_link_reviews` (novo): quando uma chegada traz e-mail de um contato e telefone de outro, nada é movido. Fica um item de revisão com as duas identidades, os dois contatos, o estado (pendente, juntado, mantido separado, descartado), quem decidiu e quando.
- `organizations` e `contact_organizations` (novos): a empresa prospectada como registro próprio, com o vínculo e o papel da pessoa. Uma empresa prospectada não é uma empresa usuária de um SaaS futuro; essa é outra coisa e fica para quando existir.
- `staff` (novo, mínimo): quem atende e é dono de oportunidades. Funcionários futuros entram aqui.

### 2.3 Origem e entradas

- `entries`: cada chegada (formulário, WhatsApp, DM, anúncio, indicação). Mantém canal, página, campanha, UTM, o que foi recebido, o id gerado pelo site. Perde as colunas `offering_id` e `opportunity_id`.
- `entry_interests` (novo): quais ofertas aquela chegada demonstrou interesse. Uma entrada pode ter vários interesses, e cada interesse pode apontar para uma oportunidade.
- Entrada pelo WhatsApp sem diagnóstico é uma entrada normal, com canal `whatsapp` e sem diagnóstico. Não é caso especial.

### 2.4 Diagnóstico e contexto

Separação central: o questionário é o modelo; a realização é a tentativa de uma pessoa.

- `diagnoses` (novo): uma realização. Guarda a versão do questionário, a pessoa, a entrada em que começou, a oportunidade (se houver), o canal onde começou, o estado (iniciado, concluído, cancelado), a última pergunta respondida e a última atividade. "Parcial" e "interrompido" são lidos a partir da última atividade, não gravados como fato: o motivo da interrupção só entra como relato ou evidência.
- `diagnosis_links` (novo): link individual temporário para retomar (guarda só o hash do código, com validade e uso).
- `answers`: passa a apontar para a realização. Nova coluna de origem: `person`, `attendant`, `ai_extracted`. Respostas da IA entram como sugestão, com estado (pendente de revisão, confirmada, rejeitada) e a mensagem de origem. Correção cria uma resposta nova que substitui a anterior, sem apagar. Só uma resposta vigente por pergunta.
- `answer_options` (novo): múltipla escolha de verdade, uma linha por alternativa marcada, com garantia de que a pergunta e a alternativa pertencem ao mesmo questionário.
- O formulário inicial também é um questionário (`contato-inicial`), com a pergunta "Como podemos ajudar?". Assim existe um só mecanismo. Nome, e-mail, telefone, empresa e redes são cadastro e vão para contato e identidades.
- Resumos (resposta de IA resumindo o caso) ficam numa tabela à parte, sempre ligados às respostas e fontes originais. Segunda fase.

### 2.5 Interesses e oportunidades

- `opportunities`: pessoa, oferta, etapa (do catálogo de etapas), estado (aberta, pausada, ganha, perdida), motivo de perda, responsável, temperatura de interesse separada da etapa, e a experiência que a originou.
- `entry_opportunities` (novo): liga entradas a oportunidades, muitos para muitos. Resolve "várias entradas na mesma negociação".
- Duas ofertas avaliadas pela mesma pessoa são duas oportunidades. Recusar uma não afeta a outra.

### 2.6 Jornada e histórico

Aqui está a correção mais importante (item A do seu texto).

- `events` (fatos): algo aconteceu. Mensagem recebida, quiz iniciado, demonstração aberta, teste iniciado, link enviado. Não muda estado por si só. Pode apontar para entrada, pessoa, oportunidade, realização ou conversa. Só aceita novas linhas.
- `state_history` (mudanças de estado): de qual estado, para qual, de qual entidade, por quem, por quê. É o único caminho que altera o estado de uma entrada, oportunidade, realização ou conversa. Só aceita novas linhas. O estado atual é lido do último registro dessa entidade, e uma anotação nunca o substitui.
- `notes` (anotações): texto livre do atendente. Fora de estado e fora de métricas.
- Regra: abrir uma demonstração, iniciar um teste ou contratar são fatos. Virar "qualificado" ou "ganho" é mudança de estado com ator e motivo. Nenhum fato muda estado automaticamente sem uma regra explícita.

### 2.7 Atendimento (schema `inbox`, segunda fase)

- `conversations`: pessoa (pode ser vazia até identificar), conta de canal, id externo da conversa, estado (aberta, aguardando, encerrada), fila, responsável, quem controla agora (`ai`, `human`, `paused`) e uma versão de controle.
- `messages`: sentido, tipo de remetente (pessoa, IA, atendente, sistema), id externo da mensagem (único por conta), conteúdo, data.
- `conversation_assignments`: histórico de quem assumiu e quando, com contexto transferido.
- `control_changes`: histórico de quem pegou o controle, se a IA foi pausada, até quando e qual regra permite retomar.
- Sem respostas concorrentes: a IA só envia se, na mesma transação, o controle ainda é `ai`. Quando um humano assume, o controle muda para `human` e qualquer envio da IA em andamento falha. A retomada pela IA só acontece por regra explícita ou por ação de uma pessoa.
- `queues` e papéis: permissões de ver e agir, por fila e por papel. Mínimo na primeira vez que o atendimento entrar.

### 2.8 Operação

- `tasks`: tarefa ligada a oportunidade, pessoa ou conversa, com responsável, prazo, estado, e quem a criou (pessoa ou regra de automação). Follow-up e retorno viram tarefas, não texto em evento.
- Agenda, propostas, contratos, assinaturas, pagamentos: estruturas próprias no futuro. Cada uma com seu estado, ligado à oportunidade mas sem se confundir com a etapa comercial.

### 2.9 Destinos, integrações e ids externos

- `deliveries`: uma por (entrada, destino, finalidade), com restrição de unicidade. Uma falha parcial (planilha ok, e-mail falhou) são duas entregas, e só a que falhou é reenviada.
- `delivery_attempts` (novo): cada tentativa, com resposta e hora.
- `external_refs` (novo): id da pessoa, entrada ou oportunidade em outro sistema (CRM, planilha, provedor de WhatsApp, Instagram). Único por (sistema, id externo).
- Um usuário de DM é identificado pelo id do provedor, não pelo @. O @ só entra como identidade quando a pessoa o informa.

### 2.10 Métricas

Visões sobre o histórico: avanços de etapa, tempo entre estados, interrupções, resultado por oferta, canal e experiência. Nenhuma tabela própria na primeira versão.

## 3. Correções necessárias antes de implementar

| Item | Problema no v3 | Correção |
|---|---|---|
| A. Status e eventos | `entry_status` usa qualquer último evento. Uma anotação posterior substitui um estado relevante. | Separar fatos (`events`) de estados (`state_history`). Anotações em `notes`. |
| B. Oportunidades | Eventos só apontam para entradas. Não dá para dizer qual oportunidade foi ganha. | `state_history` e `events` apontam para qualquer entidade. `entry_opportunities` liga várias entradas a uma negociação. |
| C. Diagnóstico | Respostas na entrada. Não existe realização. | `diagnoses` com versão, progresso, canal e retomada. Modelo e realização separados. |
| D. Integridade das respostas | Uma alternativa só. Nada garante a coerência entre questionário, pergunta e alternativa. Sem histórico de correção. | `answer_options` para múltipla escolha. Chaves compostas para coerência. Respostas vigentes e substituídas. |
| E. Identidade e conflito | Índice único vivo impede o conflito. Normalização só "dígitos". | Telefone em formato internacional, com verificado. `contact_link_reviews` para conflito. Junção só por decisão humana, com rastro. |
| F. Pessoa e empresa | Empresa em texto no contato. | `organizations` e `contact_organizations`. |
| G. Experiências | Sem registro. | `catalog.experiences` e participação. Abrir, iniciar e contratar são fatos, nunca qualificação automática. |
| H. Responsáveis e próximas ações | Texto livre dentro de eventos. | `staff`, dono da oportunidade, responsável da conversa e `tasks`. |
| I. Entregas e reenvios | UUID da entrada não evita duplicar em planilha, e-mail ou CRM. | Chave por operação, tentativas registradas, unicidade e `external_refs`. A planilha grava por id da entrada (atualiza, não duplica). |
| J. Retenção e integridade | Exclusão lógica e auditoria não reconciliadas. O papel do n8n pode alterar eventos. | Histórico, consentimentos e mudanças de estado só aceitam novas linhas (sem alterar nem apagar, nem pelo n8n). Exclusão de pessoa por anonimização documentada, preservando contagens. |

Duas regras de privacidade a registrar:

- Achar um cadastro pelo telefone ou e-mail digitados não libera dados privados. A continuidade ("você comentou sobre organizar os agendamentos") só usa o contexto quando houver um link individual temporário ou outra ligação confiável.
- Recuperar histórico quando a pessoa volta é diferente de disparar follow-up depois de uma visita. Cada comportamento tem regra própria e nenhum dispara por visita anônima.

Uma correção minha: eu tinha proposto junção automática quando e-mail ou telefone coincidissem. Isso não vale mais. A regra nova é: se exatamente um contato coincide, a entrada se liga a ele. Se há mais de um, ou se há conflito, a entrada se liga a um dos dois e abre-se uma revisão. Dois contatos já existentes nunca se juntam sozinhos.

## 4. O que entra na primeira versão operacional

Objetivo da versão 1: site e WhatsApp registram a pessoa, o que ela precisa e o diagnóstico (completo ou parcial); você é avisado; um humano acompanha; nada se perde nem duplica.

Entram:

- Catálogo: ofertas, canais, destinos, questionários, perguntas, alternativas, etapas.
- Pessoas: contatos, identidades, revisão de ligação, empresas e vínculos, `staff` mínimo.
- Entradas e interesses: entradas, interesses, oportunidades, ligação entrada–oportunidade.
- Diagnóstico: realizações, respostas, alternativas marcadas, links de retomada.
- Histórico: eventos, histórico de estados, anotações, consentimentos.
- Entregas: entregas, tentativas, referências externas.
- Visões: jornada da pessoa, estado atual, entregas pendentes, funil.

Ficam fora do primeiro SQL, mas com ganchos reservados (as tabelas de histórico já apontam para conversas e tarefas):

- Atendimento (`inbox`), experiências e participação, tarefas, resumos de IA.

## 5. Extensões previstas para depois

1. `inbox`: conversas, mensagens, filas, atribuição, controle IA/humano.
2. Experiências e participação (demo, teste, avaliação).
3. Tarefas e follow-up.
4. Resumos e sugestões da IA, com fundamento e revisão humana.
5. Agenda.
6. Propostas, contratos, assinaturas, pagamentos.
7. Cobrança da plataforma (assinatura do cliente da UpexFlow) separada dos pagamentos que as empresas atendidas recebem dos clientes delas.
8. Multi-empresa (um workspace por cliente) e instalação dedicada ou white label. Custa mudar todas as tabelas, então é decisão deliberada, não consequência.

## 6. Captação e integração com o CRM

Fonte da verdade, por informação:

| Informação | Fonte principal |
|---|---|
| Pessoa, identidades, empresa | hub |
| Entradas, origem, diagnósticos, respostas | hub |
| Oportunidades, etapas, histórico | hub |
| Conversas e mensagens | `inbox` (futuro); até lá, o provedor de WhatsApp |
| Aviso enviado, resultado da entrega | hub (entregas e tentativas) |
| Planilha | só cópia provisória, nunca fonte |
| CRM externo, se escolhido | sistema operacional do atendimento; o hub mantém a referência e o histórico |

Quando uma captação está recebida:

- Para a pessoa: quando o site gravou de forma durável no seu SQLite local (pendente) e confirmou na tela. Antes do banco existir, isso já é verdade.
- Para a operação: quando existe a entrada no hub. Antes do banco existir, quando o n8n gravou a linha na planilha.

Se algo está fora do ar:

- SQLite local fica como caixa de saída. O site tenta de novo a cada poucos minutos com o mesmo id da entrada.
- Um fluxo do n8n confere duas vezes por dia e avisa se houver pendentes antigas.
- Quando o Postgres existir, a gravação é uma única transação (contato, identidades, consentimento, entrada, diagnóstico inicial, eventos, entregas) e repetir o id da entrada não duplica.

Sem duplicar nos destinos: a planilha usa a atualização por id da entrada; o e-mail só é enviado se a entrega ainda não consta como enviada; o CRM usa o id externo registrado.

Como respostas posteriores complementam o mesmo contexto: elas se ligam à mesma realização, que pertence à mesma pessoa e à mesma oportunidade. Uma resposta nova nunca cria cadastro novo se a identidade é conhecida.

## 7. Validação com os oito cenários

1. Formulário enviado, quiz interrompido, retomada pelo WhatsApp. O envio grava contato, identidades, consentimento, entrada e a realização `iniciado`. Se o quiz para, a realização fica com a última pergunta e a última atividade, sem inventar motivo. Quando a pessoa chama no WhatsApp com o mesmo telefone, a mensagem cria uma entrada no canal `whatsapp`, a conversa se liga à pessoa pela identidade, e o atendimento encontra o formulário e as respostas parciais. A retomada continua na mesma realização.
2. Entrada direta pelo WhatsApp sem diagnóstico, com pedido de humano. Entrada no canal `whatsapp`, pessoa criada pelo telefone, sem realização. O pedido de humano é um fato; a conversa muda de controle para `human` e entra na fila, e a mudança fica no histórico de controle. Nenhum diagnóstico é exigido.
3. Diagnóstico iniciado num canal e completado em outro. A realização guarda o canal onde começou. Respostas guardam o canal de cada uma. O link individual temporário permite continuar no site; no WhatsApp, a IA faz as perguntas restantes da mesma versão do questionário e grava na mesma realização.
4. Pessoa interessada em dois serviços, avançando em apenas um. Dois interesses na entrada, duas oportunidades. Uma é perdida, com motivo; a outra avança de etapa. O histórico da primeira continua consultável.
5. IA transfere e humano assume sem respostas concorrentes. A conversa tem controle `ai`. O humano assume: a atualização de controle só vale se a versão não mudou; a partir daí a IA não envia. A passagem registra quem assumiu e leva o contexto. A IA só retoma por regra explícita.
6. Demo de SaaS, depois teste, depois possível assinatura. Cada passo é um fato ligado à oportunidade e à experiência. A oportunidade só muda de etapa por registro explícito de estado. Assinatura entra com a camada de assinaturas, ligada à oportunidade e sem substituir a etapa comercial.
7. Reenvio após falha parcial. Entregas separadas por destino. A planilha atualiza por id da entrada; o e-mail já enviado não é repetido; só a entrega falhada tem nova tentativa, registrada.
8. Conflito entre e-mail e telefone de contatos diferentes. A entrada se liga a um dos dois contatos e abre uma revisão com as duas identidades. Nada é movido. Alguém decide juntar, manter separados ou descartar, e a decisão fica registrada.

## 8. Decisões que ainda precisam ser tomadas

1. Na revisão de conflito, a entrada se liga por padrão ao contato do e-mail ou ao do telefone?
2. Empresas e vínculos entram na primeira versão ou ficam para a seguinte (empresa continua como texto no contato por enquanto)?
3. A fonte principal do atendimento será o CRM que você montar, um sistema pronto ou o AtendeZap? Isso decide se o `inbox` é construído ou apenas referenciado.
4. Até o CRM existir, a planilha serve de caixa de entrada para a equipe, ou só avisa?
5. As etapas do funil: qual lista inicial para SaaS e qual para solução personalizada?
6. Quem são os primeiros atendentes (só você, ou já há papéis e filas)?
7. Retenção: por quanto tempo guardar entradas sem resposta, e como tratar um pedido de exclusão.
8. Quando a IA pode retomar uma conversa depois de um humano (tempo, comando, ou só por ação humana)?
9. Um CRM vendável como produto a outras empresas é objetivo real, ou possibilidade? Isso decide quando pensar em multi-empresa.
10. Como o diagnóstico pelo WhatsApp registra respostas extraídas pela IA: sempre como sugestão pendente, ou confirmadas automaticamente quando a pessoa respondeu algo claro?

## 9. Próximos passos sugeridos

1. Você revisa este documento e fecha as decisões 1 a 5 (as que mudam o SQL da primeira versão).
2. Atualizo o mapa interativo para refletir o desenho aprovado.
3. Escrevo o v4 do SQL só da primeira versão operacional e o testo em Postgres temporário, como fiz com o v3. Nada é executado na VPS sem sua autorização.
4. Só depois se decide o destino dos formulários (fluxo provisório com n8n e planilha, ou direto no Postgres).
