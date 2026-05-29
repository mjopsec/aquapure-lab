# FILE-SRV — AquaPure IT department file server (SMB)
FROM debian:12-slim

LABEL org.aquapure.role="it-fileserver" \
      org.aquapure.host="FILE-SRV"

ARG SMB_USER=john.smith
ARG SMB_PASS=Summer2025!

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        samba samba-common-bin python3 python3-pip python3-venv && \
    rm -rf /var/lib/apt/lists/*

# Build the loot (xlsx + kdbx) at image build time
RUN python3 -m venv /opt/venv && \
    /opt/venv/bin/pip install --no-cache-dir openpyxl pykeepass
COPY gen_loot.py /tmp/gen_loot.py
RUN /opt/venv/bin/python /tmp/gen_loot.py

# Populate the share
COPY sticky-note.txt /tmp/sticky-note.txt
RUN mkdir -p /srv/it && \
    cp /build/passwords.xlsx /srv/it/passwords.xlsx && \
    cp /build/IT-Vault.kdbx  /srv/it/IT-Vault.kdbx && \
    cp /tmp/sticky-note.txt  "/srv/it/READ ME - vault password.txt" && \
    printf '%s\n' \
      "IT Department Share — runbooks, credentials workbook, password vault." \
      "Helpdesk: ext 4002.  Engineering project files are on ENG-WS01." \
      > /srv/it/_about_this_share.txt

# Create the SMB user (Unix account + smbpasswd), matching the foothold login
COPY smb.conf /etc/samba/smb.conf
RUN ( useradd -M -s /usr/sbin/nologin --badname "${SMB_USER}" \
   || useradd -M -s /usr/sbin/nologin --badnames "${SMB_USER}" \
   || useradd -M -s /usr/sbin/nologin "${SMB_USER}" ) && \
    (echo "${SMB_PASS}"; echo "${SMB_PASS}") | smbpasswd -s -a "${SMB_USER}" && \
    smbpasswd -e "${SMB_USER}" && \
    chown -R "${SMB_USER}":"${SMB_USER}" /srv/it

EXPOSE 139 445
CMD ["smbd", "--foreground", "--no-process-group", "--debug-stdout"]
