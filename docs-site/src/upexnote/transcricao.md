# Transcrição e motores

**Atualização de 26/11/2026:** o UpexNote passou a oferecer **13 modelos de transcrição em seis provedores**, em dois seletores dependentes: Provedor → Modelo. Os recomendados aparecem primeiro, seguidos das alternativas compatíveis, com descrição dinâmica e estado de teste. Além de AssemblyAI, OpenAI e Deepgram, o catálogo inclui opções de Groq (dependem de chave própria), Gemini com entrada de áudio e xAI/Grok Voice Transcribe. Os benchmarks históricos abaixo permanecem válidos para os modelos e gravações com que foram executados, mas não homologam todos os novos modelos. Veja [Release R03.1 FULL](versao-r031.html).

## Dois arquivos por transcrição

Ao concluir, o UpexNote salva dois arquivos `.txt`:

- **RAW:** o resultado original do motor, imutável. Quando o motor informa, inclui marcações de tempo e quem falou.
- **clean:** versão derivada para leitura e organização. Nunca substitui o RAW.

O nome do arquivo carrega origem, data, motor e tipo, então ele se identifica sozinho mesmo fora da pasta:

```text
nome_do_arquivo__2026-10-05__assemblyai__raw.txt
nome_do_arquivo__2026-10-05__assemblyai__clean.txt
```

Nas preferências de armazenamento você define a pasta padrão e pode ativar subpastas por **data e motor**. Também dá para escolher outro destino para uma transcrição específica. Sem compressão: texto é leve (cerca de 20 KB cada), então o problema nunca é espaço, só organização.

## Os motores e o papel de cada um

Os testes usaram dois vídeos reais: um de cerca de 20 minutos com português de Portugal, português do Brasil e inglês técnico, e uma reunião de Teams de cerca de 24 minutos com vários participantes.

| Motor | Resultado | Papel atual |
|---|---|---|
| **AssemblyAI Universal-3.5 Pro** | Melhor nos dois vídeos: fluidez, mistura de português e inglês, nomes e números, diarização, zero loops e o melhor custo observado | Motor principal para arquivos |
| **OpenAI whisper-1** | Muito rápido e barato em conteúdo de um idioma só; pode errar inglês inserido numa reunião em português | Alternativa econômica |
| **Deepgram Nova-3** | Bom candidato para baixa latência; qualidade e diarização menos consistentes que a do AssemblyAI | Alternativa e candidato para o futuro ao vivo |
| **Whisper local large-v3** | Privado e sem custo por uso; não chegou a tempo real no hardware testado | Modo privado e offline |
| **gpt-4o-transcribe** | Entende bem trechos curtos, mas teve loops graves e perda de conteúdo em arquivos longos | Não usar como principal |

## Proteções construídas

- Áudio dividido em pontos de silêncio.
- Mapa de tempo que devolve os trechos compactados à linha do tempo original.
- Validação de tempos crescentes, cobertura e conteúdo.
- Detecção de repetições e de frases típicas de alucinação.
- Cuidado para não acusar loop onde há repetição plausível, como numa despedida de reunião.
- Blocos de 300 segundos foram o ponto ótimo medido para o whisper-1; 60 e 180 segundos pioraram.

## Regras de uso

- O vídeo fica onde está. Só o áudio, e só por escolha sua, vai a um motor na nuvem.
- Fornecedor e custo aparecem antes de processar.
- Chaves ficam no Windows Credential Manager e nunca passam por argumentos de comando.
- Editar na Biblioteca altera só o **clean**. O raw não muda.

## Ideias para depois

Tradução contextual entre inglês, português e espanhol, captura ao vivo (microfone e áudio do sistema), leitura em voz alta e, em exploração, colar um link (por exemplo de vídeo) para transcrever sem baixar antes. Veja o Roadmap.
