# authelia-skin

Proxy nginx fino na frente do Authelia que injeta o visual UpexFlow (CSS + selo SVG) no login e no 2FA.
Nao altera o Authelia: se este servico cair ou for desligado, basta apontar o roteador de volta ao Authelia.

- `upexskin.css`  : tema (cores, cartao, campos, botao, relogio do 2FA). Funciona com o CSP do Authelia (so CSS do mesmo dominio).
- `upexskin.js`   : tema escuro por padrao + interruptor lua/sol (igual ao do site oficial); escolha guardada no navegador.
- `logo.svg`      : selo do rodape do upexflow.com (fontes embutidas), servido no lugar de `/static/media/logo.png`.
- `nginx.conf`    : proxy para `http://ai-hub-authelia:9091` + `sub_filter` que acrescenta o `<link>` do CSS.
- EasyPanel       : servico `authelia-skin` (projeto ai-hub), fonte GitHub `cunha-leo/ai-hub`, build path `/authelia-skin`, Dockerfile.
- Teste           : https://authtst.upexflow.com (ambiente de teste fixo). Producao: https://authai.upexflow.com.
- Ligar/desligar em producao (VPS): `cd /root/ai-hub && git pull --ff-only && bash scripts/apply-authelia-skin.sh on|off`.
- O forwardAuth que protege docs/deepseek continua direto no Authelia (nao passa pelo proxy).
