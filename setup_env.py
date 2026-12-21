"""Create local-only environment variables for the demo account."""
import getpass
import secrets
from pathlib import Path

from werkzeug.security import generate_password_hash

if Path(".env").exists():
    raise SystemExit(".env already exists. Keeping your existing secrets.")

password = getpass.getpass("Choose a demo admin password (12+ characters): ")
if not 12 <= len(password) <= 128:
    raise SystemExit("Use 12 to 128 characters.")
if password != getpass.getpass("Repeat password: "):
    raise SystemExit("Passwords do not match.")

# Store a salted password hash, never the actual password.
with open(".env", "x") as file:
    file.write(f"SECRET_KEY={secrets.token_hex(32)}\n")
    file.write(f"DEMO_PASSWORD_HASH={generate_password_hash(password)}\n")
Path(".env").chmod(0o600)
print("Created .env. Sign in as admin with your chosen password.")
