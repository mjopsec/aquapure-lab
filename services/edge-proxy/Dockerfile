# Edge reverse proxy (bridge-mode deployment)
FROM nginx:alpine
LABEL org.aquapure.role="edge-proxy"
RUN rm -f /etc/nginx/conf.d/default.conf
COPY nginx.conf /etc/nginx/conf.d/aquapure.conf
EXPOSE 80
