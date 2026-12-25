#!/bin/zsh
set -eu
cd -- "${0:A:h}"
python3 -B - "$@" 3<&0 <<'PY'
from datetime import datetime
from pathlib import Path
import shutil
import subprocess
import sys
import install

def on_error(kind, exc, tb):
    if isinstance(exc, PermissionError):
        print(f"Accesso negato a {exc.filename}. Controlla i permessi dell’app del terminale in Impostazioni di Sistema → Privacy e sicurezza.", file=sys.stderr)
    else:
        sys.__excepthook__(kind, exc, tb)

sys.excepthook = on_error
args = sys.argv[1:]
if args[:1] == ['--profile']:
    args = args[1:]
    if not args:
        sys.exit("Indica la cartella radice dopo --profile.")
if len(args) > 1:
    sys.exit("Racchiudi il percorso completo fra virgolette.")
if args:
    profile = Path(args[0]).expanduser()
else:
    try:
        profile = install.default_profile()
    except SystemExit as exc:
        print(exc)
        print("Apri about:profiles in Firefox. Copia il percorso della Cartella radice del profilo in uso.")
        print("Incollalo qui e premi Invio: ", end="", flush=True)
        with open(3, encoding="utf-8") as terminal:
            path = terminal.readline().strip().strip('"').strip("'")
        if not path:
            sys.exit("Nessuna modifica.")
        profile = Path(path.replace(r'\ ', ' ')).expanduser()
try:
    (profile / "prefs.js").stat()
except FileNotFoundError:
    sys.exit("Profilo non riconosciuto. Usa la Cartella radice, non la Cartella locale.")
chrome = profile / "chrome"
css = chrome / "pageglass.css"
imports = chrome / "userChrome.css"
prefs = profile / "user.js"
backup = profile / "pageglass-backups" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
backup.mkdir(parents=True, mode=0o700)
for path in (css, imports, prefs):
    if path.exists():
        target = backup / path.relative_to(profile)
        target.parent.mkdir(exist_ok=True)
        shutil.copy2(path, target)
print("Backup:", backup, flush=True)
subprocess.run([sys.executable, "install.py", "--profile", str(profile)], check=True)
if (css.read_bytes() != Path("pageglass.css").read_bytes()
        or install.IMPORT not in imports.read_text()
        or install.PREF not in prefs.read_text()):
    sys.exit("Verifica fallita. Controlla il backup.")
print("PageGlass aggiornato e verificato. Esci da Firefox con ⌘Q e riaprilo.")
PY
