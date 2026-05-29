"""
AquaPure Secure Access Portal — Field Engineer Remote Access
============================================================

Self-contained Flask app simulating a corporate SSO/VPN web portal for the
"Operation ClearWater" cyber-range. This is the INITIAL ACCESS target:
players run a password spray against POST /login.

Canon (content/CANON.md — single source of truth):
  * Valid credential : john.smith : Summer2025!
  * Initial Access flag (task #2): ICSSI{spr4y3d_4nd_pr4y3d_v4l1d_4cc0unts}

Intentional misconfigurations (by design, for the range):
  * No account lockout / no hard rate limiting -> spray-friendly.
  * Same generic error for bad user vs bad password -> no user enumeration.
  * Credential reuse hint dropped on the dashboard (portal creds == SSH creds).
"""

import os
import time

from flask import (
    Flask,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

# --------------------------------------------------------------------------
# Canon values — MUST match content/CANON.md exactly.
# --------------------------------------------------------------------------
VALID_USERNAME = "john.smith"
VALID_PASSWORD = "Summer2025!"
EMAIL_DOMAIN = "aquapure.com"

# Initial Access flag (CANON.md task #2). Shown in the dashboard MOTD banner.
INITIAL_ACCESS_FLAG = "ICSSI{spr4y3d_4nd_pr4y3d_v4l1d_4cc0unts}"

# Display details for the authenticated user.
USER_DISPLAY_NAME = "John Smith"
USER_FIRST_NAME = "John"
USER_TITLE = "IT Support / Helpdesk"
USER_WORKSTATION = "HR-WS01"
# Public-facing SSH/RDS gateway name (resolves to the workstation's edge IP).
REMOTE_GATEWAY = "remote.aquapure.com"

PORTAL_VERSION = "AquaPure SecureGateway v2.1"

# Small artificial delay (seconds) on login to feel real. NOT a hard rate limit.
LOGIN_DELAY_SECONDS = 0.3

app = Flask(__name__)
# Session signing key. A fixed fallback keeps sessions valid across restarts
# inside the lab; override via env in any other deployment.
app.secret_key = os.environ.get(
    "PORTAL_SECRET_KEY", "aquapure-securegateway-fieldaccess-2021"
)


def _normalize_username(raw):
    """Lowercase + strip an optional @aquapure.com suffix."""
    if raw is None:
        return ""
    candidate = raw.strip().lower()
    suffix = "@" + EMAIL_DOMAIN
    if candidate.endswith(suffix):
        candidate = candidate[: -len(suffix)]
    return candidate


def _credentials_valid(username, password):
    """Validate against the single canon credential."""
    return _normalize_username(username) == VALID_USERNAME and password == VALID_PASSWORD


@app.route("/")
def index():
    if session.get("authenticated"):
        return redirect(url_for("dashboard"))
    return render_template("login.html", version=PORTAL_VERSION)


@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username", "")
    password = request.form.get("password", "")

    # Artificial latency for realism. Intentionally NOT a lockout / hard limit.
    time.sleep(LOGIN_DELAY_SECONDS)

    if _credentials_valid(username, password):
        session.clear()
        session["authenticated"] = True
        session["username"] = VALID_USERNAME
        return redirect(url_for("dashboard"))

    # Single generic message for both bad user and bad password (no enumeration).
    return (
        render_template(
            "login.html",
            version=PORTAL_VERSION,
            error="Invalid username or password.",
            username=username,
        ),
        401,
    )


@app.route("/dashboard")
def dashboard():
    if not session.get("authenticated"):
        return redirect(url_for("index"))
    return render_template(
        "dashboard.html",
        version=PORTAL_VERSION,
        user_name=USER_DISPLAY_NAME,
        first_name=USER_FIRST_NAME,
        title=USER_TITLE,
        workstation=USER_WORKSTATION,
        gateway=REMOTE_GATEWAY,
        flag=INITIAL_ACCESS_FLAG,
        username=VALID_USERNAME,
        email=VALID_USERNAME + "@" + EMAIL_DOMAIN,
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/health")
def health():
    return {"status": "ok", "service": "portal"}, 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
