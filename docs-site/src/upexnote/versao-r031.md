# UpexNote — R03.1 FULL, 26 de novembro de 2026

Este marco registra a **distribuição desktop** validada do UpexNote, produto local-first da UpexFlow, nas edições **Personal v0.45.0** e **Internal v0.45.0-internal**. O código-fonte foi promovido, e os instaladores das duas edições foram construídos e verificados. O marcador FULL corresponde à completude do checkpoint de recuperação, **não** a todos os cenários futuros de IA ou a benchmarks extensivos.

## Experiência aprovada

As duas edições mantêm a interface existente. Em **Transcrever**, o utilizador seleciona **Provedor → Modelo**; os modelos recomendados aparecem em primeiro lugar e as alternativas compatíveis ficam disponíveis, com descrição dinâmica de adequação, limitações e custo quando conhecido. Na **Biblioteca → Prévia estruturada**, vale a mesma lógica para formatação, com escolha de perfil e confirmação antes de gerar. O alinhamento e a dica do campo **Perfil** foram corrigidos e aprovados visualmente nas duas edições em 26/11.

## Motores e provedores

| Função | Modelos no catálogo | Provedores |
|---|---:|---|
| Transcrição de áudio e vídeo | 13 | AssemblyAI (3), OpenAI (4), Deepgram (2), Groq (2), Gemini (1), xAI/Grok (1) |
| Formatação de prévias estruturadas | 13 | DeepSeek (2), xAI/Grok (2), OpenAI (3), Anthropic (4), Gemini (2) |

A seleção é **BYOK**: cada pessoa fornece as suas próprias chaves de API no cofre do Windows. O indicador de chave armazenada não comprova, por si só, autenticação válida ou qualidade de um modelo.

O catálogo mistura motores especializados e modelos multimodais **quando suportam a entrada real da tarefa**. Um modelo de texto, sem entrada de áudio, não se torna transcritor por ter boa capacidade de linguagem. Nenhum resultado é gravado como sucesso quando uma etapa de API falha ou devolve texto vazio.

## Evidência técnica

- Compilação das duas edições e instaladores NSIS, com hashes de integridade.
- 46 testes automatizados do worker, dois testes da API para UTF-8 e inspeções de segurança da edição Personal aprovados.
- Catálogos retornados pelo worker instalado/empacotado em ambas as edições; transcrições curtas reais com motores selecionados.
- Geração de documentos estruturados validada em testes curtos com modelos de múltiplos provedores.
- Aprovação visual da Prévia estruturada por Leonardo nas versões Personal e Internal.

## Limites conhecidos e próximas etapas

Ainda estão em aberto **benchmarks comparativos de reuniões longas**, alternância de idiomas, custo real por tokens, latência, alucinações e diarização, além de validações de modelos específicos. **Groq** necessita de chave própria para teste, e **ElevenLabs** está preparado apenas para futuro uso de voz/VSL. O **BUG-03 do texto histórico corrompido no Suporte foi corrigido** em 26/11/2026 na base ativa de produção, com snapshot privado, trilha de auditoria e teste de leitura pós-gravação. Uma única descrição de chamado foi recuperada; demais registros preservados. Já o título do Suporte no tema Nord tem correção CSS verificada no código, mas ainda depende de aceite visual específico.

A produção desktop é independente da API central na VPS: este marco não exige migração de base nem alteração de servidores de identidade. O Recovery cumulativo completo, a documentação funcional visual e os instaladores permanecem no repositório **privado** de continuidade (Google Drive do produto), separado do código público.

O estado vigente do código e o relatório técnico completo estão no [repositório do UpexNote](https://github.com/cunha-leo/upexnote), documento `docs/RELEASE_R03_1_FULL_2026-11-26.md`.
