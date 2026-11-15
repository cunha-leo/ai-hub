#!/usr/bin/env bash
# Aplica na VPS a parte de infraestrutura da biblioteca docs.upexflow.com:
#   1) Traefik  : copia traefik/dsh.yaml -> /etc/easypanel/traefik/config/dsh.yaml
#   2) Authelia : regra two_factor p/ docs, redirecionamento pós-login, asset_path (config real, fora do Git)
#   3) Tema     : logo.png + favicon.ico em /root/authelia/config/assets
#   4) Reinicia o Authelia (docker service update --force) e testa.
# Seguro: faz backup antes, valida a config do Authelia e restaura tudo se algo falhar.
# NÃO mexe em DNS, segredos nem em outros serviços. Pode ser executado de novo (idempotente).
# Uso:  cd /root/ai-hub && git pull && bash scripts/apply-docs-site.sh
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
AUTH_DIR="${AUTH_DIR:-/root/authelia/config}"
TRAEFIK_DIR="${TRAEFIK_DIR:-/etc/easypanel/traefik/config}"
AUTH_SERVICE="${AUTH_SERVICE:-ai-hub_authelia}"
SKIP_RESTART="${SKIP_RESTART:-0}"      # 1 = não reinicia nem valida via docker (uso em teste)
TS="$(date +%Y%m%d-%H%M%S)"
BK="${BACKUP_ROOT:-/root/backups}/docs-site-$TS"

say() { printf '\n== %s\n' "$*"; }
die() { printf '\nERRO: %s\n' "$*" >&2; exit 1; }

[ -f "$AUTH_DIR/configuration.yml" ] || die "não achei $AUTH_DIR/configuration.yml"
[ -d "$TRAEFIK_DIR" ]               || die "não achei $TRAEFIK_DIR"
[ -f "$REPO/traefik/dsh.yaml" ]     || die "rode dentro do clone do ai-hub (traefik/dsh.yaml ausente)"

say "1/5 Backup em $BK"
mkdir -p "$BK"
cp -a "$AUTH_DIR/configuration.yml" "$BK/configuration.yml"
[ -f "$AUTH_DIR/users.yml" ] && cp -a "$AUTH_DIR/users.yml" "$BK/users.yml"
[ -f "$TRAEFIK_DIR/dsh.yaml" ] && cp -a "$TRAEFIK_DIR/dsh.yaml" "$BK/dsh.yaml"
[ -d "$AUTH_DIR/assets" ] && cp -a "$AUTH_DIR/assets" "$BK/assets"

restore() {
  say "Restaurando backup"
  cp -a "$BK/configuration.yml" "$AUTH_DIR/configuration.yml"
  [ -f "$BK/dsh.yaml" ] && cp -a "$BK/dsh.yaml" "$TRAEFIK_DIR/dsh.yaml"
  echo "Backup restaurado. Nada novo ficou ativo."
}

say "2/5 Config do Authelia (regra docs, redirecionamento, asset_path)"
python3 - "$AUTH_DIR/configuration.yml" <<'PY'
import re, sys
p = sys.argv[1]
lines = open(p, encoding="utf-8").read().split("\n")
out, changed = [], []

# a) regra de acesso para docs (logo após a regra do deepseek, mesma indentação)
text = "\n".join(lines)
if "docs.upexflow.com" in text and re.search(r"domain:\s*docs\.upexflow\.com", text):
    pass
else:
    i = 0
    done = False
    while i < len(lines):
        out.append(lines[i])
        m = re.match(r"^(\s*)-\s*domain:\s*deepseek\.upexflow\.com\s*$", lines[i])
        if m and not done:
            ind = m.group(1)
            # copia as linhas seguintes do mesmo item (policy, subject...)
            j = i + 1
            while j < len(lines) and re.match(r"^" + ind + r"\s+\S", lines[j]):
                out.append(lines[j]); j += 1
            out.append(f"{ind}- domain: docs.upexflow.com")
            out.append(f"{ind}  policy: two_factor")
            changed.append("regra docs two_factor")
            done = True
            i = j
            continue
        i += 1
    if not done:
        sys.exit("ERRO: não encontrei a regra 'domain: deepseek.upexflow.com' em access_control; ajuste manualmente.")
    lines = out
    out = []

# b) redirecionamento padrão após login -> biblioteca
new = []
for l in lines:
    m = re.match(r"^(\s*default_redirection_url:\s*)https://deepseek\.upexflow\.com(\s*#.*)?\s*$", l)
    if m:
        l = m.group(1) + "https://docs.upexflow.com   # após o login cai na biblioteca/menu de serviços"
        changed.append("default_redirection_url -> docs")
    new.append(l)
lines = new

# c) asset_path dentro do bloco server:
text = "\n".join(lines)
if not re.search(r"^\s*asset_path:", text, re.M):
    new, in_server, done = [], False, False
    for l in lines:
        new.append(l)
        if re.match(r"^server:\s*$", l):
            in_server = True
            continue
        if in_server and not done and re.match(r"^\s+address:", l):
            ind = re.match(r"^(\s+)", l).group(1)
            new.append(f"{ind}asset_path: /config/assets")
            changed.append("server.asset_path")
            done = True
        if in_server and re.match(r"^\S", l) and not l.startswith("server:"):
            in_server = False
    if not done:
        sys.exit("ERRO: não achei 'server:' com 'address:' para inserir asset_path.")
    lines = new

open(p, "w", encoding="utf-8").write("\n".join(lines))
print("alterações:", ", ".join(changed) if changed else "nenhuma (já estava aplicado)")
PY

say "3/5 Tema do login (logo e favicon)"
mkdir -p "$AUTH_DIR/assets"
cp -f "$REPO/authelia/assets/logo.png" "$AUTH_DIR/assets/logo.png"
cp -f "$REPO/authelia/assets/favicon.ico" "$AUTH_DIR/assets/favicon.ico"
ls -la "$AUTH_DIR/assets"

say "4/5 Validação"
python3 - "$REPO/traefik/dsh.yaml" <<'PY' || { restore; die "dsh.yaml inválido"; }
import sys
try:
    import yaml
except ImportError:
    print("PyYAML ausente; pulando validação do dsh.yaml"); sys.exit(0)
d = yaml.safe_load(open(sys.argv[1]))
need = {"https-docs", "http-docs"}
assert need <= set(d["http"]["routers"]), "routers docs ausentes"
assert "docs" in d["http"]["services"], "service docs ausente"
print("dsh.yaml ok")
PY

if [ "$SKIP_RESTART" != "1" ]; then
  IMG="$(docker service inspect "$AUTH_SERVICE" --format '{{.Spec.TaskTemplate.ContainerSpec.Image}}' 2>/dev/null | sed 's/@sha256:.*//')"
  IMG="${IMG:-authelia/authelia:latest}"
  echo "Validando com a imagem: $IMG"
  if ! { docker run --rm -v "$AUTH_DIR":/config "$IMG" authelia config validate --config /config/configuration.yml \
      || docker run --rm -v "$AUTH_DIR":/config "$IMG" authelia validate-config /config/configuration.yml; } ; then
    restore; die "a config do Authelia não passou na validação"
  fi
fi

cp -f "$REPO/traefik/dsh.yaml" "$TRAEFIK_DIR/dsh.yaml"
echo "Traefik: dsh.yaml atualizado (o Traefik recarrega sozinho)."

say "5/5 Reinício do Authelia e teste"
if [ "$SKIP_RESTART" = "1" ]; then
  echo "(SKIP_RESTART=1: não reiniciei)"
else
  docker service update --force "$AUTH_SERVICE" >/dev/null
  sleep 12
  for u in https://authai.upexflow.com/ https://deepseek.upexflow.com/; do
    printf '%s -> ' "$u"; curl -sk -o /dev/null -w "%{http_code}\n" "$u" || true
  done
  echo "(esperado: authai 200, deepseek 302)"
fi

say "Pronto. Backup em $BK  (para desfazer: cp -a $BK/configuration.yml $AUTH_DIR/ && cp -a $BK/dsh.yaml $TRAEFIK_DIR/ && docker service update --force $AUTH_SERVICE)"
echo "Falta só o DNS: registro A  docs -> 72.61.2.64  (Hostinger)."
