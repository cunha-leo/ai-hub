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

## Modos de gravação e vozes

| Seleção | Uso | Áudio capturado |
|---|---|---|
| **Só computador** | Lives, aulas, vídeos | Apenas áudio reproduzido pela saída do Windows (loopback); não abre o microfone |
| **Só microfone** | Ditados, conversas presenciais | Microfone e pessoas que estiverem audíveis no ambiente |
| **Reunião: ambos** | Chamadas com participantes remotos | Microfone local + áudio de saída do Windows; além do arquivo combinado para o pipeline atual, gera WAVs separados para cada fonte |

**Separar a origem não identifica automaticamente a pessoa.** Para atribuir falas a Participante 1, 2 ou 3 dentro de uma mesma fonte, será necessária diarização de falantes com motor compatível, etapas de validação e correção manual de nomes. Essa capacidade ainda não está implementada/homologada. O sincronismo dos dois dispositivos, sobreposição de falas, eco e troca de fones também requerem ensaios físicos.

Os arquivos de áudio continuam **somente locais**; somente conhecimento derivado poderá fazer parte da futura sincronização SaaS, nunca os originais.

## Seleção de microfones, fones e caixas no Windows

O Recorder em desenvolvimento já dispõe de seletores separados para **microfone de entrada** e **dispositivo de saída/loopback**. Cada um permite seguir o **padrão do Windows ao iniciar a gravação**, ou escolher explicitamente um endpoint conectado (microfone integrado, fone com fio, headset USB/Bluetooth, caixas externas e dispositivos virtuais expostos pelo Windows). A lista pode ser atualizada; não altera as configurações de áudio do próprio Windows.

Se o usuário trocar de fones ou microfone **durante** uma sessão, o comportamento inicial prioriza a integridade: detecta desconexão ou mudança do endpoint padrão, interrompe a captura e preserva o material já escrito, sem mudar silenciosamente de fonte. **Ainda não há transferência automática contínua entre dispositivos sem perda**, especialmente entre perfis Bluetooth.

Alguns apps de reunião escolhem microfone ou alto-falante independentemente do padrão do Windows. Nesse caso, o usuário deve apontar no Recorder o mesmo dispositivo utilizado pelo aplicativo. O loopback captura a **saída selecionada**, não todas as saídas simultaneamente.

Os testes automatizados Rust Personal e Internal agora somam **nove casos aprovados por edição**, incluindo enumeração somente-leitura dos endpoints presentes, rejeição de IDs inválidos e separação de faixas de áudio. Ainda falta verificar na prática as combinações de headset P2/USB/Bluetooth, caixas externas, mudança de perfil, eco e sincronização.

## Arquitetura e privacidade

A captura usa Tauri/Rust + WASAPI (CPAL), sem rede para gravar. SQLite mantém sessões e vínculo com resultados. O ícone da bandeja e o balão apenas controlam o motor do aplicativo. A transcrição por IA é separada, depende de consentimento e segue as condições de retenção do fornecedor escolhido.

Futuramente o Premium Web+Desktop sincronizará **conteúdo derivado e organização**, não áudio/vídeo original, nem caminhos locais como arquivos acessíveis no navegador. API HTTPS, cache e sincronização incremental pertencem ao projeto posterior do SaaS, ainda não implementado.

## Evidências e limites

O código de desenvolvimento passou nos testes automatizados Rust Personal/Internal (cinco casos por edição), 46 testes do worker e compilação TypeScript/Vite de ambas as edições. Os testes incluem reconstrução simulada de um WAV parcial e proteção contra recuperar uma sessão ativa.

**Ainda precisam de verificação:** captura física de microfone e loopback, sincronização de fontes, dispositivos Bluetooth, gravações longas, reação a suspensão/desconexão, teste visual, STT real, operação simultânea das edições e homologação final. Sem deploy na VPS, sem ingestão LIFE, sem benchmark amplo ou release do Recorder nesta etapa.

**Fonte técnica:** `cunha-leo/upexnote`, branch local `feat/desktop-recorder`, documento `docs/RECORDER_DESKTOP_R04_DEV.md` (pendente de publicação por push autorizado).
