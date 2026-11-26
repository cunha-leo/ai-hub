# Roadmap

**Checkpoint 26/11/2026:** Personal e Internal com seleção BYOK multimodelos e Prévia estruturada visualmente aprovada. A biblioteca oferece 13 modelos de formatação/5 provedores; a transcrição, 13 modelos/6 provedores. Continuam futuros o chat com IA no Caderno, síntese de voz/VSL, tradução e benchmarks longos; Groq exige chave própria. [Estado R03.1 FULL](versao-r031.html).

O repositório organiza o futuro em frentes com estados controlados. Esta página resume o que está entregue, o que está na fila e o que é só ideia. A fonte completa é o arquivo de validação e roadmap do repositório.

## Estados de uma frente

`Exploring` → `Validating` → `Approved` → `Ready` → `In progress` → `Delivered` → `Validated` → `Promoted` → `Closed`

Nem toda frente passa por todos. Também existem `Blocked`, `Discarded` e `Dormant`. Qualquer salto precisa de justificativa.

## Frentes aprovadas (primeiro ciclo de valor)

| Frente | O que é | Situação |
|---|---|---|
| ADF-01 | Geração de documento estruturado (a prévia) | Entregue e validada em uso real |
| ADF-02 | Caderno e espaço de estudo | Entregue e majoritariamente confirmada |
| ADF-03 | Anotações e referências ancoradas | Entregue |
| ADF-04 | Dicionário e glossário | Entregue (consulta manual) |
| ADF-05 | Persistência, histórico e exportação estruturada | Entregue |

## Backlog imediato

1. Concluir o volume persistente, o job e o manifesto de arquivo das evidências de suporte.
2. Tornar a telemetria agregada mais acionável, sem quebrar consentimento nem anonimato.
3. Dar às Saved Queries agendador, jobs, eventos e entregas.
4. Evoluir o suporte: filtros, SLA, prioridade, atribuição, notificações e histórico.
5. Fechar a configuração padrão do motor de formatação, a cache unificada do Caderno e o colapsar e expandir da árvore.
6. Material de estudo: explicações, fluxos, tabelas e quiz.
7. Chat ancorado no material, sem tratar inferência como fato do transcript.
8. Integrações e webhooks, só depois de haver contratos concretos de consultas, eventos e automações.

## Fila posterior (later backlog)

| Código | Frente |
|---|---|
| LB-01 | Fluxos multilíngues e tradução (original, traduzido e bilíngue) |
| LB-02 | Pacote portátil de contexto para IA |
| LB-03 | Assistente de edição ancorado, que só altera com confirmação |
| LB-04 | Captura ao vivo (microfone e áudio do sistema) |
| LB-05 | Persistência das evidências do suporte |
| LB-06 | Telemetria agregada acionável |
| LB-07 | Agendador e relatórios das Saved Queries |
| LB-08 | Maturidade operacional do suporte |
| LB-09 | Exportação direta para ferramentas de conhecimento (Obsidian, Notion) |

## Possibilidades em exploração

| Código | Ideia |
|---|---|
| EP-01 | Modo de equipe e organização |
| EP-02 | Telemetria organizacional |
| EP-03 | Infraestrutura corporativa gerenciada |
| EP-04 | Eventos, webhooks e conectores genéricos |
| EP-05 | Pacote comercial mais amplo |
| EP-06 | Colar um link (por exemplo de vídeo) para transcrever sem baixar antes |

## Ideias comerciais (registro, não compromisso)

A diferença do UpexNote não é só usar IA, mas transformar transcrever, organizar e estudar numa **jornada permanente e especializada**. Modelos possíveis, todos hipóteses: assinatura de baixo valor, licença permanente ou modelo híbrido. O suporte teria de ser compatível com um produto de baixo valor. Há também a ideia de a UpexFlow virar uma **família de produtos**, e de o Data Studio ser extraído como produto próprio.

O princípio desta fase: **construir primeiro uma ferramenta pessoal excelente, mantendo aberta, e não presumida, a possibilidade de produto.**

## Para depois, com cuidado

A evolução de IA, leitura e mídia (formatação por tipo de reunião, leitura em voz alta com velocidade e voz, texto acompanhando o áudio, ações, tópicos e quiz) está registrada como memória de produto. **Não é autorização de implementar**, nem escolha de fornecedor, nem permissão para enviar conteúdo privado a serviços externos.
