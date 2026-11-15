> Status: em debate · projeto CRM · registrado em 2026-11-13 (copia do documento do Project do Claude: claude/escopo-agora-vs-futuro-e-orquestracao.md)

# Escopo "Agora" x "Futuro" e orquestração de IA (debate 12/11 17:11 a 21:00)

Complementa `correcoes-prototipo-v4.md` e `crm-hierarquia-modelos-de-venda.md`. Os protótipos Agora e Futuro, o mapa vivo v4 e a página de orquestração e agentes foram construídos em 12/11 (ver briefing, seção 9). Este doc guarda o raciocínio por trás.

## Agora (confirmado por Leonardo)
Estrutura (menu em grupos, barra recolhível, zoom, temas, selects corrigidos, sininho e painel de alertas); Dashboard com bloco "Em alerta"; Conversas completa; Funil com valor provisório e "pagou" manual; Contatos; Agenda (filtros, cancelamentos, comparecimento fase 1, follow-up de cancelamento confirmado por humano, pedido pendente se falhar); Agente IA (equipe de 6 agentes, orquestração, monitor, telemetria básica, integrações) e tela "Fale com a Mel"; Conexões com chave de manutenção e contingência SQLite pendente; Avisos fora do CRM (WhatsApp, e-mail, painel); Equipe e acesso com hierarquia e subida automática; Desempenho (dono, gestor, atendente, metas simples); Financeiro manual com base pronta para gateway; Relatórios essenciais; Cadastro v1; LGPD básico; Base de conhecimento (RAG) para Flora, Nina e Laura.
- Preparar sem aparecer: registro de pagamentos (origem manual/gateway, status, código externo), webhook reservado, idempotência, chaves por módulo, contrato padrão de eventos.
- Reserva de motor de IA (failover com contexto no Hub), tela "Módulos ativos", resumo diário por WhatsApp/e-mail.

## Orquestração (Leonardo: "a mais importante de todas")
- **Maestro** = capitão: automação "mãe" (n8n + código) de regras e estado, sem IA; chama IA só no ambíguo. Recebe todo evento, decide quem trabalha, valida limites, registra, aciona contingência.
- **Peças** pequenas e isoladas (atendimento, agendamento, follow-up, fim de conversa, avisos, resumo, pagamento manual, base de conhecimento, backup, eliminação LGPD, segurança e integrações). Cada peça tem um agente responsável.
- **Agentes** por função, com prompt próprio: usam peças pelo Maestro (pedido estruturado, tarefa registrada); nunca falam direto com o banco; não conversam livremente entre si.

## Elenco decidido (12/11, 20:53; nomes fictícios)
Maestro (capitão) · **Mel** gestora do negócio (responde ao gestor humano ou ao dono; tem tela de conversa com o dono) · **Flora** atendimento e recepção · **Nina** vendas · **Laura** retenção e relacionamento · **Toni** sentinela (responde ao Mateo) · **Mateo** gestor de TI e IA (backup, LGPD, segurança, integrações, motores e custos, relatório; responde ao dono). Futuro: Rosa (RH), Mila (Marketing), Cora (Publicidade), Tomás (Tráfego), Otto (CEO).
- Nomes descartados após pesquisa: Isa (Tecnisa), Helena (CTT e startup com "Supervisor de IA"), Estela, Ana. Evitar nomes parecidos entre agentes (Nina/Nil).
- Gil (gestor do time de IAs) deixou de existir: o papel virou Mateo.

## Regras de consumo
- Só acordam quando acionados; monitoramento contínuo é regra fixa. Toni: 2 a 3 varreduras por dia mais SQLite pendente (alerta crítico sai por regra). Mateo: escalada do Toni, relatório semanal, botão. Mel: limite cruzado, resumo início/fim do dia, botão. Flora, Nina, Laura: por evento.
- Teto por agente com aviso a 80%; estourou, cai para regra ou humano. Irreversível exige clique humano. Relatórios semanais mais botão.

## Futuro (confirmado)
Campanhas com IA (antes: estrutura de tráfego, pixel, Meta Business); gateway automático ("SaaS" que ele lembrava; nome comercial a registrar); cobrança recorrente e suspensão; multiempresa e painel de clientes; testes programados de motores; comparecimento fase 2; time completo de IAs (RH, Marketing, Publicidade, Tráfego, CEO); bases de conhecimento por cliente e procedimentos técnicos; marca completa; metas avançadas.
- Pagamento agora: manual (Pix/QR por WhatsApp, "Marcou pago").
