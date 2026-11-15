# Deploy — ai-hub (DeepSeek Harness + Authelia)

Guia de referência da montagem feita na VPS Hostinger (EasyPanel + Docker Swarm + Traefik + Authelia).

## 0. Pré-requisitos

- VPS com EasyPanel instalado (licença free = limite de 3 projetos).
- DNS: `authai.upexflow.com` e `deepseek.upexflow.com` → IP da VPS (`72.61.2.64`).
- SMTP Hostinger para recuperação de senha (usuário `contact@upexflow.com`).

## 1. Serviço `dsh` (DeepSeek Harness)

No EasyPanel, criar serviço com **source "Dockerfile"** (o EasyPanel não puxa imagem local).
Colar o conteúdo de [`../dsh/Dockerfile`](../dsh/Dockerfile).

- O dsh **bloqueia `--host 0.0.0.0`** (segurança) e protege `/api` com um **Host fence** que só aceita loopback.
- Solução: **proxy HTTP+WebSocket interno** (`http-proxy`) — dsh em `127.0.0.1:3081` + proxy em
  `0.0.0.0:3080` que reescreve `Host -> localhost` e remove `Origin`. **O WebSocket é obrigatório**
  (`/api/events.mux`); sem `proxy.ws()` o stream falha e as sessões viram "Ungrouped".
- Porta exposta: `3080`.
- A chave de API do modelo vai por **env var `DEEPSEEK_API_KEY`** (o erro `MISSING_CREDENTIAL`
  indica que a página Models não gravou a credencial; a env var resolve sem depender da UI).
- **Volume persistente obrigatório:** montar `/root/dsh-data` → `/root/.dsh` (bind mount no EasyPanel,
  aba Storage). Sem isso, workspaces e sessões ficam na camada efêmera e se perdem/quebram a cada deploy.

## 2. Serviço `authelia`

Imagem `authelia/authelia:latest`, porta interna `9091`.

Volumes/bind mounts:
- `/root/authelia/config` → `/config`

Configs (geradas a partir dos `.example`):
- `configuration.yml` — gerar segredos: `openssl rand -hex 32` (jwt_secret, session.secret, encryption_key).
- `users.yml` — hash de senha: `docker run --rm authelia/authelia:latest authelia crypto hash generate argon2 --random`.

### Requisitos da v4.39 (senão o container cai)

- `identity_validation.reset_password.jwt_secret`
- `storage.encryption_key`
- `session.cookies` com `authelia_url` **diferente** de `default_redirection_url`
  (por isso existem 2 domínios: `authai` e `deepseek`).

## 3. Traefik (`dsh.yaml`)

Colocar [`../traefik/dsh.yaml`](../traefik/dsh.yaml) em `/etc/easypanel/traefik/config/`.

- O Traefik assiste a pasta inteira; o EasyPanel **não sobrescreve** o arquivo custom.
- Os aliases do swarm usam **hífen**: `http://ai-hub-authelia:9091` e `http://ai-hub-dsh:3080`
  (nomes de serviço têm underscore, aliases de rede têm hífen).

## 4. 2FA + SMTP (segurança)

- `access_control` com `policy: two_factor` no domínio do app.
- `totp` com `skew: 2` (±60s) para tolerar deriva de relógio.
- SMTP: porta 465 usa esquema **`submissions://`** (TLS implícito), não `smtp://`.
- `notifier.disable_startup_check: true` evita crash fatal se o SMTP falhar no startup.
- Recuperação de senha: `users.yml` → `email: contact@upexflow.com`.
- Forward (fallback Gmail): no hPanel, `contact@upexflow.com` → `cunhaleonardo.pt@gmail.com`.

## 5. Operação (swarm — CRÍTICO)

- **NUNCA usar `docker restart`** em tasks do swarm (cria tasks duplicadas que quebram DNS/VIP).
- Reiniciar um serviço: `docker service update --force <servico>`.
- Ver status: `docker ps --filter name=ai-hub`.
- Logs: `docker service logs ai-hub_authelia` / `docker service logs ai-hub_dsh`.

## 6. Validação

```bash
curl -sk -o /dev/null -w "%{http_code}\n" https://authai.upexflow.com/   # 200
curl -sk -o /dev/null -w "%{http_code}\n" https://deepseek.upexflow.com/ # 302 (redirect login)
```

Fluxo esperado: login → 2FA (TOTP/passkey) → app carrega.

## 7. Biblioteca privada `docs` (docs.upexflow.com)

Site estático (nginx) com os HTMLs visuais finais do CRM/Hub e a documentação, atrás do mesmo login único. Código em [`../docs-site/`](../docs-site/).

1. **DNS (Hostinger):** registro `A` `docs` → `72.61.2.64`.
2. **EasyPanel:** no projeto `ai-hub`, criar serviço **App** chamado `docs`, source **GitHub** `cunha-leo/ai-hub`, build **Dockerfile** com *build path* `docs-site`. Porta 80.
3. **NÃO criar domínio no EasyPanel e REMOVER o domínio `*.easypanel.host` que ele gera sozinho** — esse caminho não passa pelo Authelia e deixaria a biblioteca pública. A única entrada é o Traefik (passo 4).
4. **Traefik + Authelia + tema (um comando só):** na VPS, `cd /root/ai-hub && git pull && bash scripts/apply-docs-site.sh` — faz backup, atualiza `dsh.yaml`, a config do Authelia e o logo, valida e reinicia o Authelia (e desfaz tudo se falhar). Os passos 4 a 6 abaixo são o que o script automatiza.
   - (manual) Traefik: copiar o `traefik/dsh.yaml` atualizado para `/etc/easypanel/traefik/config/` (já tem os routers `http-docs`/`https-docs` com `authelia-forward`; alias do swarm `ai-hub-docs`).
5. **Authelia** (`/root/authelia/config/configuration.yml`, fora do Git): fazer backup, adicionar a regra `docs.upexflow.com` com `two_factor` (ver `authelia/configuration.example.yml`) e, se quiser cair na biblioteca depois do login, trocar `default_redirection_url` para `https://docs.upexflow.com`. Aplicar com `docker service update --force ai-hub_authelia`.
6. **Tema do login:** criar `/root/authelia/config/assets/` com `logo.png` e `favicon.ico` (de `authelia/assets/`) e ativar `server.asset_path: /config/assets`.
7. **Validar:** `curl -sk -o /dev/null -w "%{http_code}\n" https://docs.upexflow.com/` → `302` (login); depois do login + 2FA a biblioteca abre.

Atualizar o conteúdo: editar `docs-site/src/`, rodar `python3 docs-site/tools/build.py`, commitar `docs-site/public/` e fazer redeploy do serviço `docs`.

