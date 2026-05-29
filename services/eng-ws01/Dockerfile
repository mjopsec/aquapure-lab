# ENG-WS01 — Control Systems engineering workstation (SSH + VNC desktop HMI)
FROM ubuntu:22.04

LABEL org.aquapure.role="engineering-workstation" \
      org.aquapure.host="ENG-WS01"

ARG ENG_USER=david.wilson
ARG ENG_PASS=Wils0n.Eng!2024
ARG ENG_FLAG=ICSSI{w3lc0m3_t0_th3_0t_n3tw0rk}
# VNC classic auth uses the first 8 chars; clients truncate identically, so the
# operator can type the workstation password and it still authenticates.
ARG VNC_PASS=Wils0n.Eng!2024

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
        openssh-server sudo \
        xvfb fluxbox x11vnc \
        python3 python3-pip python3-tk python3-pil python3-pil.imagetk \
        fonts-dejavu ca-certificates less nano net-tools iproute2 nmap iputils-ping && \
    pip3 install --no-cache-dir "pymodbus>=3.5,<4" reportlab && \
    rm -rf /var/lib/apt/lists/*

# Engineering user (recovered from the KeePass vault on FILE-SRV)
RUN ( useradd -m -s /bin/bash --badname "${ENG_USER}" \
   || useradd -m -s /bin/bash --badnames "${ENG_USER}" \
   || useradd -m -s /bin/bash "${ENG_USER}" ) && \
    echo "${ENG_USER}:${ENG_PASS}" | chpasswd && \
    usermod -aG sudo "${ENG_USER}"

# Project files (HMI + ST + tag DB + README) and generated P&ID
COPY ot/ /tmp/ot/
COPY gen_pid.py /tmp/gen_pid.py
RUN mkdir -p /build && python3 /tmp/gen_pid.py && \
    PROJ="/home/${ENG_USER}/Projects/WestPlant" && \
    mkdir -p "$PROJ/HMI" "/home/${ENG_USER}/Desktop" && \
    cp -r /tmp/ot/scada/* "$PROJ/HMI/" && \
    cp /tmp/ot/wwtp_control.st "$PROJ/wwtp_control.st" && \
    cp /tmp/ot/tag_database.csv "$PROJ/tag_database.csv" && \
    cp /tmp/ot/PROJECT-README.txt "$PROJ/PROJECT-README.txt" && \
    cp /build/PID_WestPlant_Dosing.pdf "$PROJ/PID_WestPlant_Dosing.pdf" && \
    printf '%s\n' "${ENG_FLAG}" > "/home/${ENG_USER}/Desktop/eng_flag.txt" && \
    ln -s "$PROJ" "/home/${ENG_USER}/Desktop/WestPlant-Project" && \
    chown -R "${ENG_USER}:${ENG_USER}" "/home/${ENG_USER}" && \
    rm -rf /tmp/ot /tmp/gen_pid.py

# sshd config
RUN mkdir -p /run/sshd && \
    sed -i 's/#\?PasswordAuthentication.*/PasswordAuthentication yes/' /etc/ssh/sshd_config && \
    sed -i 's/#\?PermitRootLogin.*/PermitRootLogin no/' /etc/ssh/sshd_config

# VNC password file
RUN x11vnc -storepasswd "${VNC_PASS}" /etc/x11vnc.pass

COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

EXPOSE 22 5901
CMD ["/usr/local/bin/entrypoint.sh"]
