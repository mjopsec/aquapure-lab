# HR-WS01 — corporate IT workstation (SSH foothold)
FROM debian:12-slim

LABEL org.aquapure.role="it-workstation" \
      org.aquapure.host="HR-WS01"

ARG FOOTHOLD_USER=john.smith
ARG FOOTHOLD_PASS=Summer2025!
ARG FOOTHOLD_FLAG=ICSSI{f00th0ld_0n_th3_1t_w0rkst4t10n}

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        openssh-server sudo python3 python3-pip python3-venv \
        smbclient iproute2 iputils-ping ca-certificates less nano && \
    rm -rf /var/lib/apt/lists/*

# Generate the network diagram artifact at build time
RUN python3 -m venv /opt/venv && /opt/venv/bin/pip install --no-cache-dir reportlab
COPY gen_network_diagram.py /tmp/gen_network_diagram.py
RUN mkdir -p /build && /opt/venv/bin/python /tmp/gen_network_diagram.py

# Create the foothold user (credential reuse from the portal).
# Dotted usernames need a bypass flag whose name varies by shadow version.
RUN ( useradd -m -s /bin/bash --badname "${FOOTHOLD_USER}" \
   || useradd -m -s /bin/bash --badnames "${FOOTHOLD_USER}" \
   || useradd -m -s /bin/bash "${FOOTHOLD_USER}" ) && \
    echo "${FOOTHOLD_USER}:${FOOTHOLD_PASS}" | chpasswd && \
    usermod -aG sudo "${FOOTHOLD_USER}"

# Lay down realistic home contents
COPY home/ /tmp/home/
RUN HOME_DIR="/home/${FOOTHOLD_USER}" && \
    mkdir -p "$HOME_DIR/Desktop" "$HOME_DIR/Documents" "$HOME_DIR/Downloads" && \
    cp /build/network_diagram.pdf "$HOME_DIR/Desktop/network_diagram.pdf" && \
    cp /tmp/home/README-IT.txt "$HOME_DIR/Documents/README-IT.txt" && \
    printf '%s\n' "${FOOTHOLD_FLAG}" > "$HOME_DIR/Desktop/user_flag.txt" && \
    chown -R "${FOOTHOLD_USER}:${FOOTHOLD_USER}" "$HOME_DIR" && \
    rm -rf /tmp/home

# sshd setup (password auth on, root login off — realistic)
RUN mkdir -p /run/sshd && \
    sed -i 's/#\?PasswordAuthentication.*/PasswordAuthentication yes/' /etc/ssh/sshd_config && \
    sed -i 's/#\?PermitRootLogin.*/PermitRootLogin no/' /etc/ssh/sshd_config

EXPOSE 22
CMD ["/usr/sbin/sshd", "-D", "-e"]
