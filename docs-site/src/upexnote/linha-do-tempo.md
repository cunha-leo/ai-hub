# Linha do tempo

Resumo da evolução do UpexNote por versões, com base nos registros do repositório. As datas são as dos registros.

## Fundação (julho de 2026)

- O desenvolvimento sai do Google Drive para o disco local, com o GitHub como sincronização.
- Decisão: usar o Postgres já existente na VPS para histórico e durabilidade, em vez de só SQLite.
- Runbook de acesso à VPS por chave SSH, escrito em 14/07.
- Em 28/07 o repositório tinha 156 commits e a versão documentada era a 0.28.0.

## Administração e Data Studio (0.23 a 0.28)

| Versão | Entrega |
|---|---|
| 0.23.x | Navegação lateral da administração, suporte (painel, caixa de entrada e caso), tabelas responsivas |
| 0.25 | Data Studio: catálogo, leitura e construtor visual |
| 0.26 | SQL Editor com autocomplete |
| 0.27 | Saved Queries com parâmetros |
| 0.28 | Diagramas ER |

## Prévia estruturada (agosto, 0.29 e 0.30)

- 07/08: o domínio `documents` ganha schema próprio (as tabelas tinham nascido no schema público por engano e foram movidas com migração idempotente).
- 08/08: arquitetura de prateleiras aprovada, leitor da prévia (0.29.0 e 0.29.1).
- 09/08: **0.30.0** validada na instalação real, com a seção permanente "Prévia estruturada", criação com motor, perfil, custo e chave visíveis e o painel pós-transcrição.
- Lição registrada: um instalador gerado sem reempacotar o worker saiu com o backend antigo. Isso virou regra de build.

## Caderno (0.31 a 0.44, agosto)

| Data | Versão | O que aconteceu |
|---|---|---|
| 11/08 | | Blocos com ID estável no editor, backlinks entre notas, direção do chat ancorado |
| 12/08 | | Correção de um worker antigo mascarando comandos novos, atalhos de edição |
| 13/08 | 0.36.3 a 0.36.6 | Colunas redimensionáveis, edição na árvore, correção de lentidão e de "Loading" ao salvar |
| 13/08 | 0.37.0 | Correção arquitetural do Caderno (fases B e C) |
| 13/08 | 0.38.0 | **Worker persistente** (um processo contínuo em vez de um por ação) |
| 13/08 | 0.39.0 | Painel lateral reorganizado, glossário com dicionário externo |
| 13/08 | 0.40.0 | Balão ao selecionar texto, com dicionário e comentário |
| 14/08 | 0.41.0 | Exportação grava arquivos reais (.docx e .md) |
| 14/08 | 0.42.0 | Documento com layout de verdade e exportação num `.zip` com três arquivos |
| 14/08 | 0.43.0 | Indicador de progresso e prompt para IA reescrito |
| 14/08 | 0.44.0 | Idioma da exportação segue o idioma da reunião de origem |

## Outubro de 2026

- O README ganha demonstrações em vídeo do fluxo do usuário e da área administrativa.
- A documentação do repositório passa a usar marcadores no lugar de valores reais de infraestrutura.

## Como ler esta linha

O estado atual do produto está no arquivo de contexto vivo do repositório, que registra cada decisão, teste e correção. Esta página é só o mapa.
