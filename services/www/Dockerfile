FROM nginx:alpine

# Custom server config (serves .well-known dotfiles, robots.txt, etc.)
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Static corporate website
COPY site/ /usr/share/nginx/html/

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD wget -qO- http://localhost/ >/dev/null 2>&1 || exit 1

CMD ["nginx", "-g", "daemon off;"]
