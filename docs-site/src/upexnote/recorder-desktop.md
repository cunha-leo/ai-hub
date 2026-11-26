# UpexNote — Recorder Desktop (R04, em desenvolvimento)

**Estado: implementação técnica em branch de desenvolvimento. Não é uma funcionalidade homologada nem um release público.** Os instaladores Personal v0.45.0 e Internal v0.45.0-internal continuam sendo a baseline aprovada.

## Objetivo

Permitir gravar reuniões e conteúdos autorizados no Windows com uma interface integrada, controles na bandeja do sistema e um balão flutuante. Todos controlam **a mesma sessão nativa**. A mídia original pertence ao usuário, que define a pasta local de destino; a UpexFlow não copia ou armazena esse áudio na VPS.

## Como o fluxo está sendo construído

1. Escolher destino (ou aceitar o padrão das Preferências) e fonte: microfone, saída do Windows ou ambas.
2. Validar pasta e espaço antes de iniciar; gravar localmente em segmentos WAV recuperáveis, inclusive sem internet.
3. Finalizar ou recuperar os trechos possíveis, registrando metadados no SQLite local e mostrando sessões pendentes na Biblioteca.
4. Quando autorizado, abrir o pipeline de transcrição já existente, selecionar **Provedor → Modelo** e enviar o arquivo ao fornecedor STT por iniciativa do usuário.
5. Reutilizar RAW/CLEAN, sínteses e Cadernos existentes, sem criar um segundo arquivo de transcrições.

## Arquitetura e privacidade

A captura usa Tauri/Rust + WASAPI (CPAL), sem rede para gravar. SQLite mantém sessões e vínculo com resultados. O ícone da bandeja e o balão apenas controlam o motor do aplicativo. A transcrição por IA é separada, depende de consentimento e segue as condições de retenção do fornecedor escolhido.

Futuramente o Premium Web+Desktop sincronizará **conteúdo derivado e organização**, não áudio/vídeo original, nem caminhos locais como arquivos acessíveis no navegador. API HTTPS, cache e sincronização incremental pertencem ao projeto posterior do SaaS, ainda não implementado.

## Evidências e limites

O código de desenvolvimento passou nos testes automatizados Rust Personal/Internal (cinco casos por edição), 46 testes do worker e compilação TypeScript/Vite de ambas as edições. Os testes incluem reconstrução simulada de um WAV parcial e proteção contra recuperar uma sessão ativa.

**Ainda precisam de verificação:** captura física de microfone e loopback, sincronização de fontes, dispositivos Bluetooth, gravações longas, reação a suspensão/desconexão, teste visual, STT real, operação simultânea das edições e homologação final. Sem deploy na VPS, sem ingestão LIFE, sem benchmark amplo ou release do Recorder nesta etapa.

**Fonte técnica:** `cunha-leo/upexnote`, branch local `feat/desktop-recorder`, documento `docs/RECORDER_DESKTOP_R04_DEV.md` (pendente de publicação por push autorizado).
