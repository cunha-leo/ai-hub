#!/usr/bin/env bash
# Liga (on) ou desliga (off) o visual UpexFlow na tela de login do Authelia (authai.upexflow.com).
# Muda SÓ o destino do serviço "authelia" do roteador authai no Traefik da VPS:
#   on  -> http://ai-hub_authelia-skin:80   (proxy nginx que injeta o CSS/selo)
#   off -> http://ai-hub-authelia:9091      (Authelia direto, visual padrao)
# O forwardAuth que protege docs/deepseek NAO passa pelo proxy (continua direto no Authelia).
# Faz backup, testa authai depois da troca e volta sozinho ao estado anterior se algo falhar.
# Uso:  cd /root/ai-hub && git pull --ff-only && bash scripts/apply-authelia-skin.sh [on|off]
set -euo pipefail

MODE="${1:-on}"
TRAEFIK_DIR="${TRAEFIK_DIR:-/etc/easypanel/traefik/config}"
FILE="$TRAEFIK_DIR/dsh.yaml"
HOST="authai.upexflow.com"
SKIN_URL="http://ai-hub_authelia-skin:80"
DIRECT_URL="http://ai-hub-authelia:9091"
TS="$(date +%Y%m%d-%H%M%S)"
BK="${BACKUP_ROOT:-/root/backups}/authelia-skin-$TS"

say() { printf '\n== %s\n' "$*"; }
die() { printf '\nERRO: %s\n' "$*" >&2; exit 1; }

case "$MODE" in on) TARGET="$SKIN_URL" ;; off) TARGET="$DIRECT_URL" ;; *) die "uso: $0 [on|off]" ;; esac
[ -f "$FILE" ] || die "nao achei $FILE"

probe() { # $1 = on|off ; testa authai de dentro da VPS (sem depender de DNS externo)
  local code ctype
  code="$(curl -sk --resolve "$HOST:443:127.0.0.1" -o /dev/null -w '%{http_code}' "https://$HOST/api/health" || true)"
  [ "$code" = "200" ] || { echo "health=$code"; return 1; }
  if [ "$1" = "on" ]; then
    ctype="$(curl -sk --resolve "$HOST:443:127.0.0.1" -o /dev/null -w '%{content_type}' "https://$HOST/static/media/logo.png" || true)"
    case "$ctype" in *svg*) ;; *) echo "logo content-type=$ctype (proxy nao respondeu)"; return 1 ;; esac
  fi
  return 0
}

if [ "$MODE" = "on" ]; then
  say "0/4 Conferindo que o proxy esta de pe"
  code="$(curl -sk --resolve "authtst.upexflow.com:443:127.0.0.1" -o /dev/null -w '%{http_code}' "https://authtst.upexflow.com/healthz" || true)"
  [ "$code" = "200" ] || die "o proxy (authtst) nao respondeu (codigo $code). Nada foi alterado."
fi

say "1/4 Backup em $BK"
mkdir -p "$BK"; cp -a "$FILE" "$BK/dsh.yaml"

say "2/4 Trocando o destino do servico authelia para $TARGET"
python3 - "$FILE" "$TARGET" <<'PY'
import re, sys
p, target = sys.argv[1], sys.argv[2]
lines = open(p, encoding="utf-8").read().split("\n")
in_services = in_block = False
n = 0
for i, l in enumerate(lines):
    if re.match(r"^  services:\s*$", l): in_services = True; continue
    if in_services and re.match(r"^    authelia:\s*$", l): in_block = True; continue
    if in_block and re.match(r"^    \S", l): in_block = False
    if in_block:
        m = re.match(r"^(\s*-\s*url:\s*)\S+\s*$", l)
        if m: lines[i] = m.group(1) + target; n += 1
if n != 1: sys.exit(f"ERRO: esperava 1 url no servico authelia, achei {n}. Nada foi alterado.")
open(p, "w", encoding="utf-8").write("\n".join(lines))
PY
grep -n -A3 '^    authelia:' "$FILE"

say "3/4 Testando authai (o Traefik recarrega o arquivo sozinho)"
ok=0
for _ in 1 2 3 4 5 6 7 8 9 10; do sleep 3; if probe "$MODE"; then ok=1; break; fi; done
if [ "$ok" != "1" ]; then
  say "FALHOU - restaurando o backup"
  cp -a "$BK/dsh.yaml" "$FILE"; sleep 4
  probe off && echo "authai voltou ao estado anterior (Authelia direto)." || echo "ATENCAO: confira authai manualmente."
  exit 1
fi

say "4/4 Pronto: modo '$MODE' ativo em https://$HOST"
echo "Para voltar:  bash scripts/apply-authelia-skin.sh $([ "$MODE" = on ] && echo off || echo on)"
echo "Backup do arquivo anterior: $BK/dsh.yaml"
