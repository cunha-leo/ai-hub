# Importação por URL — YouTube (UpexNote v0.45.0)

A versão 0.45.0 introduz **Importar por URL** na tela Transcrever, ao lado de arquivos locais. A URL é outra entrada para a mesma Biblioteca — não cria armazenamento ou pipeline paralelos.

## Fluxo

1. O utilizador informa uma URL acessível do YouTube (vídeo, live ou Shorts, incluindo não listado) e seleciona **Analisar link**.
2. O aplicativo identifica título, duração, canal e idiomas das legendas disponíveis sem descarregar áudio.
3. Havendo legendas, oferece **Usar transcrição existente** (sem custo de motor) ou **Gerar nova transcrição com UpexNote** (extrai áudio e processa pelo motor selecionado).
4. Sem legendas disponíveis, oferece gerar nova transcrição com o motor selecionado.
5. O conteúdo entra na Biblioteca do utilizador e só depois pode originar prévia estruturada e Caderno, por solicitação explícita.

## Integridade

- **RAW:** arquivo VTT original preservado, com timestamps.
- **CLEAN:** extrai o texto visível sem inteligência artificial, deduplicação heurística, edição, interpretação ou timestamps artificiais.
- Na opção do motor, o pipeline consolidado áudio → RAW/CLEAN → Biblioteca continua vigente.
- Cada utilizador comum mantém SQLite local; funcionalidades administrativas continuam isoladas em seus serviços e banco previstos.
- A origem e o custo do motor são registrados; importar legenda pronta tem custo de transcrição zero.
- Vídeos não listados acessíveis são suportados; vídeos privados ou protegidos não são contornados.

## Distribuição

O instalador desktop v0.45.0 passa a incluir o executável yt-dlp para a análise e importação direta das legendas. Para extrair áudio, o FFmpeg deve estar instalado e acessível pelo PATH do sistema. Não há envio de mídia à VPS para a importação; chamadas pagas a motores cloud exigem ação do utilizador.

## Estado

Alteração preparada e testada em desenvolvimento em 24/11/2026. Confirmar instalador e testes de distribuição antes da promoção definitiva da versão; referência anterior v0.44.0.
