> Status: em uso como base (Leonardo aprovou em 18/11/2026) · projeto Deskcomm-CRM · registrado em 2026-11-18

# Deskcomm CRM ("UpexFlow Desk") e o benchmark de CRMs

## Decisão
- **Deskcomm** (open source, MIT, de Rafael Melgaço) é o CRM em uso agora, em instalação própria, com a marca UpexFlow Desk. Validado localmente.
- **Tomik/TomikOS**: 4 licenças vitalícias do Leonardo (vendáveis e transferáveis). Serve de referência e conhecimento; parte das aulas está desatualizada. Não é produto para vender amplamente.
- **CRM UpexFlow 2.0** (futuro): será guiado pelo benchmark, trazendo funções e tecnologias do Tomik e do Deskcomm. O modelo atual do CRM UpexFlow é simples demais.
- Modelo comercial em estudo: uma instalação por cliente, na VPS do cliente.

## O que foi validado
Agente de IA "Upex" (16 de 27 capacidades), WhatsApp por QR, agendar/remarcar/cancelar, marca própria, funil "Consultoria", três papéis de acesso (Administrador, Gerente, Atendente) com bloqueios conferidos.

## Estado do código
O clone validado está na máquina do Leonardo e aponta para o repositório original (commit de 16/11/2026). **Não existe fork no GitHub ainda**; o fork próprio (white-label) é o próximo passo.

## Capacidade
O "mínimo de 4 GB" citado pelo Rafael era para a VPS inteira (automações incluídas), não uma regra do Deskcomm. A capacidade real será medida instalando na VPS UpexFlow, que já tem Supabase.

## Pendências
Fork no GitHub; medir capacidade; Instagram/Facebook (o Deskcomm não tem canal nativo); Google Agenda e lembretes; reler o GitHub do Deskcomm para novas funções.

Fontes completas (levantamento v2, guias de ambiente): Drive, Hub-UpexFlow/03-Projetos/Deskcomm-CRM.
