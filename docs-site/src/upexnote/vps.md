# Na VPS e operação

O aplicativo e a transcrição ficam no seu computador. Na VPS roda **só a parte central**, no projeto `upexnote` do EasyPanel.

## Serviços

| Serviço | Tipo | O que faz |
|---|---|---|
| `upexnote-api` | App | A API central em FastAPI, atrás de HTTPS (`api.upexflow.com`): identidade, recuperação de senha, MFA, telemetria consentida e suporte |
| `upexnote-db` | Postgres | O banco central: dados de transcrição e identidade, mais os schemas `support` e `data_studio` |

O Postgres **não é exposto** aos aplicativos. A API o alcança pela rede interna do EasyPanel. A instalação administrativa também consulta o banco por um túnel SSH, com chave (nunca senha).

## Backup

Um script diário na VPS cria um dump do Postgres, compactado e validado, e envia ao Google Drive com `rclone`. Ele compara o checksum antes de aplicar a retenção local de 14 dias. O destino externo não tem apagamento automático.

| Item | Detalhe |
|---|---|
| Horário | Todo dia às 03:30 UTC (cron) |
| Retenção local | 14 dias |
| Destino | Google Drive autorizado, com conferência de checksum |
| Credenciais | Fora do Git, com permissão restrita |

## Firewall

O firewall da base é refeito automaticamente depois de reinícios do Docker.

## Arquivo de evidências do suporte

Há um script para arquivar as evidências dos casos no Drive. O volume persistente e o job final ainda são backlog operacional (veja o Roadmap).

## Onde estão os scripts

No repositório, na pasta `ops/vps`: backup, arquivo do suporte e a configuração do Docker. **Nenhum desses arquivos contém credenciais.** Segredos e configurações reais ficam só na VPS.

## Limites de uso

A VPS não serve para guardar uma biblioteca crescente de vídeo nem para transcrição pesada. Ela guarda metadados, histórico e a API leve.

Veja também a página **VPS** desta biblioteca, com todos os serviços do servidor.
