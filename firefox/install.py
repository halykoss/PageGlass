#!/usr/bin/env python3
"""Install or remove PageGlass for Firefox (standard library only).

  python3 install.py [install|uninstall] [--profile DIR]

Touches only the Firefox profile: chrome/pageglass.css, one @import line in
chrome/userChrome.css and one preference in user.js. Existing content is kept.
"""
import argparse, configparser, os, shutil, sys
from pathlib import Path

IMPORT = '@import url("pageglass.css");'
PREF = 'user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true); // PageGlass'


def default_profile():
    home = Path.home()
    roots = [home / 'Library/Application Support/Firefox', home / '.mozilla/firefox',
             Path(os.environ.get('APPDATA', home)) / 'Mozilla/Firefox']
    denied = None
    for root in roots:
        ini = configparser.RawConfigParser()
        try:
            with (root / 'profiles.ini').open(encoding='utf-8-sig') as source:
                ini.read_file(source)
        except FileNotFoundError:
            continue
        except PermissionError as exc:
            denied = exc
            continue
        for s in ini.sections():
            if s.startswith('Install') and ini.has_option(s, 'Default'):
                path = root / ini.get(s, 'Default')
                if path.is_dir():
                    return path
        for s in ini.sections():
            if ini.has_option(s, 'Path') and ini.get(s, 'Default', fallback='') == '1':
                path = root / ini.get(s, 'Path')
                if path.is_dir():
                    return path
        profiles = [root / ini.get(s, 'Path') for s in ini.sections()
                    if s.startswith('Profile') and ini.has_option(s, 'Path')]
        existing = [p for p in profiles if (p / 'chrome/pageglass.css').is_file()]
        if len(existing) == 1:
            return existing[0]
        if len(profiles) == 1 and profiles[0].is_dir():
            return profiles[0]
    if denied:
        sys.exit(f'Access denied: {denied.filename}. Check terminal permissions or pass --profile DIR.')
    sys.exit('Firefox profile not found: pass --profile (see about:profiles).')


def edit(path, line, add):
    """Add `line` at the top of the file (imports must come first), or remove it."""
    old = path.read_text(encoding='utf-8') if path.exists() else ''
    rest = [l for l in old.splitlines() if l.strip() != line]
    new = '\n'.join(([line] if add else []) + rest)
    if new.strip():
        path.write_text(new + '\n', encoding='utf-8')
    elif path.exists():
        path.unlink()


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('action', nargs='?', default='install', choices=['install', 'uninstall'])
    a.add_argument('--profile', type=Path)
    o = a.parse_args()
    profile = o.profile or default_profile()
    if not profile.is_dir():
        sys.exit(f'Not a folder: {profile}')
    chrome, add = profile / 'chrome', o.action == 'install'
    if add:
        chrome.mkdir(exist_ok=True)
        shutil.copyfile(Path(__file__).with_name('pageglass.css'), chrome / 'pageglass.css')
    else:
        (chrome / 'pageglass.css').unlink(missing_ok=True)
    if chrome.is_dir():
        edit(chrome / 'userChrome.css', IMPORT, add)
    # The preference stays if other userChrome rules still need it.
    if add or not (chrome / 'userChrome.css').exists():
        edit(profile / 'user.js', PREF, add)
    print(f'PageGlass {"installed in" if add else "removed from"} {profile}\nRestart Firefox to see the change.')


if __name__ == '__main__':
    main()
