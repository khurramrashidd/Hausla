"""One-command setup of Hausla's secrets for the shared Ibtidaa Tech "sdg" Firebase project.

What it does (each step is skipped if it is already done, so you can re-run it):
  1. checks that the Firebase CLI and Google Cloud CLI are installed and signed in
  2. uses the shared project (ibtidaasdg), creating it only if it does not exist
  3. makes sure Firestore exists (asia-south1, Mumbai) and stays locked to servers only
  4. creates (or reuses) a service-account key for the server (Admin SDK)
  5. writes two ready-to-use Streamlit secrets files:
       .streamlit/secrets.toml                     for running on your computer
       firebase-setup/streamlit_cloud_secrets.toml to paste into Streamlit Cloud > Settings > Secrets
     Hausla keeps its data only under apps/hausla/... in the shared database.

Run it from the repository folder (Windows CMD):
    npm install -g firebase-tools
    (install the Google Cloud CLI from https://cloud.google.com/sdk/docs/install)
    python scripts\\firebase_setup.py --client-id <GOOGLE_CLIENT_ID> --client-secret <GOOGLE_CLIENT_SECRET>

The Google client ID and secret come from Google Cloud Console > APIs & Services > Credentials (README step 4):
no command line can create a Web OAuth client. Without them the files are still written, and sign-in stays off.

The firebase-setup folder and .streamlit/secrets.toml hold private keys. Both are in .gitignore: never commit them."""

from __future__ import annotations

import argparse
import json
import secrets
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "firebase-setup"
LOCAL = ROOT / ".streamlit" / "secrets.toml"
CLOUD_URL = "https://hausla.streamlit.app"


def say(msg: str) -> None:
    print(f"\n==> {msg}", flush=True)


def tool(name: str) -> str:
    path = shutil.which(name) or shutil.which(f"{name}.cmd")
    if not path:
        hint = {"firebase": "npm install -g firebase-tools",
                "gcloud": "install from https://cloud.google.com/sdk/docs/install"}[name]
        sys.exit(f"'{name}' was not found. Install it first: {hint}")
    return path


def run(args: list[str], capture: bool = True, check: bool = True) -> subprocess.CompletedProcess:
    res = subprocess.run(args, capture_output=capture, text=True, cwd=ROOT)
    if check and res.returncode != 0:
        out = (res.stderr or "") + (res.stdout or "")
        raise RuntimeError(f"{' '.join(args[1:4])} failed:\n{out.strip()[-1500:]}")
    return res


def fb_json(fb: str, args: list[str]) -> dict | list:
    res = run([fb, *args, "--json"], check=False)
    try:
        data = json.loads(res.stdout or "{}")
    except ValueError as exc:
        raise RuntimeError(f"firebase {' '.join(args)} gave no JSON:\n{res.stdout}\n{res.stderr}") from exc
    if data.get("status") != "success":
        raise RuntimeError(f"firebase {' '.join(args)}: {data.get('error') or data}")
    return data.get("result")


def ensure_logins(fb: str, gc: str) -> None:
    say("Checking Firebase sign-in")
    if run([fb, "projects:list", "--json"], check=False).returncode != 0:
        run([fb, "login"], capture=False)
    say("Checking Google Cloud sign-in")
    acct = run([gc, "auth", "list", "--filter=status:ACTIVE", "--format=value(account)"], check=False).stdout.strip()
    if not acct:
        run([gc, "auth", "login"], capture=False)
        acct = run([gc, "auth", "list", "--filter=status:ACTIVE", "--format=value(account)"]).stdout.strip()
    print(f"    signed in as {acct}")


def ensure_project(fb: str, project_id: str, name: str) -> None:
    say(f"Project '{project_id}'")
    projects = fb_json(fb, ["projects:list"]) or []
    if any(p.get("projectId") == project_id for p in projects):
        print("    already exists, using it")
        return
    print("    creating it (this takes about a minute)")
    res = run([fb, "projects:create", project_id, "--display-name", name], check=False, capture=False)
    if res.returncode != 0:
        sys.exit(f"Could not create '{project_id}'. Project IDs are global, so it may be taken. "
                 f"Run again with --project-id <another-id>, for example {project_id}-{name}26.")


def ensure_firestore(fb: str, project_id: str, location: str, deploy_rules: bool = True) -> None:
    say("Firestore database")
    try:
        dbs = fb_json(fb, ["firestore:databases:list", "--project", project_id]) or []
    except RuntimeError:
        dbs = []
    names = json.dumps(dbs)
    if "(default)" in names:
        print("    already exists")
    else:
        print(f"    creating the (default) database in {location}")
        run([fb, "firestore:databases:create", "(default)", "--location", location, "--project", project_id],
            capture=False)
    if not deploy_rules:
        return
    print("    locking it to servers only (firestore.rules)")
    run([fb, "deploy", "--only", "firestore:rules", "--project", project_id, "--non-interactive"], capture=False)


def ensure_service_account_key(gc: str, project_id: str) -> dict:
    say("Server key (service account)")
    path = OUT / "service-account.json"
    if path.exists():
        print(f"    reusing {path.relative_to(ROOT)}")
        return json.loads(path.read_text(encoding="utf-8"))
    rows = json.loads(run([gc, "iam", "service-accounts", "list", "--project", project_id, "--format=json"]).stdout)
    email = next((r["email"] for r in rows if "firebase-adminsdk" in r["email"]), None)
    if not email:
        sys.exit("The firebase-adminsdk service account was not found yet. Wait a minute and run the script again.")
    OUT.mkdir(exist_ok=True)
    run([gc, "iam", "service-accounts", "keys", "create", str(path), "--iam-account", email, "--project", project_id])
    print(f"    saved {path.relative_to(ROOT)} (private: never commit or share it)")
    return json.loads(path.read_text(encoding="utf-8"))


def toml_str(value: str) -> str:
    return json.dumps(str(value), ensure_ascii=False)  # a JSON string is a valid TOML basic string


def secrets_text(sa: dict, admin: str, redirect: str, client_id: str, client_secret: str, cookie: str) -> str:
    lines = ["# Hausla secrets, written by scripts/firebase_setup.py. Private: never commit or share.",
             f"HAUSLA_ADMIN_EMAILS = {toml_str(admin)}", ""]
    if client_id and client_secret:
        lines += ["[auth]", f"redirect_uri = {toml_str(redirect)}", f"cookie_secret = {toml_str(cookie)}",
                  f"client_id = {toml_str(client_id)}", f"client_secret = {toml_str(client_secret)}",
                  'server_metadata_url = "https://accounts.google.com/.well-known/openid-configuration"', ""]
    else:
        lines += ["# Google sign-in is off: run the script again with --client-id and --client-secret.", ""]
    lines.append("[firebase]")
    lines += [f"{k} = {toml_str(v)}" for k, v in sa.items()]
    return "\n".join(lines) + "\n"


def write_secrets(sa: dict, admin: str, client_id: str, client_secret: str) -> tuple[Path, Path]:
    OUT.mkdir(exist_ok=True)
    cookie_file = OUT / "cookie_secret.txt"
    if not cookie_file.exists():
        cookie_file.write_text(secrets.token_urlsafe(48), encoding="utf-8")
    cookie = cookie_file.read_text(encoding="utf-8").strip()
    LOCAL.parent.mkdir(exist_ok=True)
    LOCAL.write_text(secrets_text(sa, admin, "http://localhost:8501/oauth2callback", client_id, client_secret, cookie),
                     encoding="utf-8")
    cloud = OUT / "streamlit_cloud_secrets.toml"
    cloud.write_text(secrets_text(sa, admin, f"{CLOUD_URL}/oauth2callback", client_id, client_secret, cookie), encoding="utf-8")
    return LOCAL, cloud


def main() -> None:
    ap = argparse.ArgumentParser(description="Write Hausla's Streamlit secrets for the shared 'sdg' Firebase project.")
    ap.add_argument("--project-id", default="ibtidaasdg", help="Firebase project ID (default ibtidaasdg, the shared project)")
    ap.add_argument("--name", default="sdg", help="display name if the project has to be created (default sdg)")
    ap.add_argument("--location", default="asia-south1", help="Firestore location (default asia-south1, Mumbai)")
    ap.add_argument("--admin", default="khurramrashid0786@gmail.com", help="admin Google account")
    ap.add_argument("--client-id", default="", help="Google OAuth Web client ID (for Sign in with Google)")
    ap.add_argument("--client-secret", default="", help="Google OAuth Web client secret")
    ap.add_argument("--skip-rules", action="store_true", help="do not re-deploy the deny-all Firestore rules")
    args = ap.parse_args()

    fb, gc = tool("firebase"), tool("gcloud")
    ensure_logins(fb, gc)
    ensure_project(fb, args.project_id, args.name)
    ensure_firestore(fb, args.project_id, args.location, deploy_rules=not args.skip_rules)
    sa = ensure_service_account_key(gc, args.project_id)
    local, cloud = write_secrets(sa, args.admin, args.client_id.strip(), args.client_secret.strip())

    say("Done")
    print(f"""
    {local.relative_to(ROOT)}  -> used by 'streamlit run app.py' on this computer
    {cloud.relative_to(ROOT)}  -> open it, copy everything, and paste into
        share.streamlit.io -> your app -> Settings -> Secrets -> Save
""")
    if not (args.client_id and args.client_secret):
        print("Sign in with Google is OFF until you run this again with --client-id and --client-secret (README step 4).")
    print("Keep the firebase-setup folder and .streamlit/secrets.toml private (both are in .gitignore).")


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as exc:
        sys.exit(f"\nStopped: {exc}")
