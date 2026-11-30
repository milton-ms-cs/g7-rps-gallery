"""Build the publishable G7 site: names, previews and code AES-GCM encrypted with a key from GALLERY_PW."""
import base64, json, os, shutil, sys
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
src, out = Path(sys.argv[1]), Path(sys.argv[2])
ITER = 300_000
# Reuse the live salt when given (argv[3]) so the key never changes between updates;
# a new key would break browsers holding cached files or a saved key.
salt = base64.b64decode(json.load(open(sys.argv[3]))["salt"]) if len(sys.argv) > 3 else os.urandom(16)
aes = AESGCM(PBKDF2HMAC(hashes.SHA256(), 32, salt, ITER).derive(os.environ["GALLERY_PW"].encode()))
def enc(data: bytes, dest: Path):
    iv = os.urandom(12); dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(iv + aes.encrypt(iv, data, None))
if (out / ".git").exists(): sys.exit("refusing: the output folder is a git repo, and this script deletes the folder first")
if out.exists(): shutil.rmtree(out)
out.mkdir(parents=True)
for f in ("index.html", "runner.js", "coi-serviceworker.js"): shutil.copy(src / f, out / f)
shutil.copytree(src / "py", out / "py")
(out / "lock.json").write_text(json.dumps({"salt": base64.b64encode(salt).decode(), "iterations": ITER}))
(out / ".nojekyll").write_text("")
(out / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
items = json.load(open(src / "projects.json"))
enc(json.dumps(items).encode(), out / "data.bin")
for p in items:
    if p["key"]: enc((src / "code" / f"{p['key']}.py").read_bytes(), out / "code" / f"{p['key']}.bin")
print("encrypted", sum(1 for p in items if p["key"]), "games;", len(items), "names")
