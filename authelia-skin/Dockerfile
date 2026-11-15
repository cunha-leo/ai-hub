FROM nginx:1.27-alpine
RUN rm -f /etc/nginx/conf.d/default.conf
COPY nginx.conf /etc/nginx/conf.d/skin.conf
COPY logo.svg /usr/share/nginx/skin/logo.svg
COPY upexskin.css /usr/share/nginx/skin/upexskin.css
COPY upexskin.js /usr/share/nginx/skin/upexskin.js
EXPOSE 80
HEALTHCHECK --interval=30s --timeout=3s CMD wget -qO- http://127.0.0.1/healthz || exit 1
