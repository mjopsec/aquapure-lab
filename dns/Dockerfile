# AquaPure local DNS (dnsmasq)
FROM alpine:3.20
LABEL org.aquapure.role="dns"
RUN apk add --no-cache dnsmasq
COPY dnsmasq.conf /etc/dnsmasq.conf
EXPOSE 53/udp 53/tcp
ENTRYPOINT ["dnsmasq", "-k", "-C", "/etc/dnsmasq.conf"]
