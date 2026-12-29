#!/usr/bin/env python3
"""Build a private copy of writewell-with-voice that carries your voice profile.

Some hosts load a plugin from your account instead of your computer. The Claude
apps (chat, Cowork, web, mobile) are the case this was written for. There the
skill runs with only the plugin's own files, so it cannot read
~/.config/writewell/voice.md. This script writes a zip with the profile inside
the plugin, at skills/writewell-with-voice/voice.md, for you to upload yourself.

It never changes this repository. Keep the zip private: it contains your
profile. Build it again whenever the profile or the plugin changes.

Standard library only.

    python3 scripts/build-private-plugin.py
    python3 scripts/build-private-plugin.py --voice ~/notes/voice.md --out ~/writewell-private.zip
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "writewell-with-voice"
BUNDLED = Path("skills") / "writewell-with-voice" / "voice.md"
# The Claude apps want one manifest, so the Codex, Cursor and root manifests stay out.
KEEP_TOP_LEVEL = (".claude-plugin", "README.md", "skills")
SKIP_NAMES = {".DS_Store", ".gitkeep"}
# The old in-plugin profile folder. A private build uses voice.md, not this.
SKIP_DIRS = {Path("skills") / "writewell-with-voice" / "voice"}


def default_voice() -> Path:
    """The same lookup the skill uses for a profile outside the plugin."""
    custom = os.environ.get("WRITEWELL_VOICE_PATH", "").strip()
    if custom:
        return Path(custom).expanduser()
    config_home = os.environ.get("XDG_CONFIG_HOME", "").strip()
    base = Path(config_home).expanduser() if config_home else Path.home() / ".config"
    return base / "writewell" / "voice.md"


def inside(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
    except ValueError:
        return False
    return True


def plugin_files() -> list[Path]:
    files: list[Path] = []
    for name in KEEP_TOP_LEVEL:
        entry = PLUGIN / name
        if entry.is_file():
            files.append(entry)
            continue
        for path in sorted(entry.rglob("*")):
            relative = path.relative_to(PLUGIN)
            if not path.is_file() or path.name in SKIP_NAMES:
                continue
            if any(relative == skipped or skipped in relative.parents for skipped in SKIP_DIRS):
                continue
            if relative == BUNDLED:
                continue
            files.append(path)
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--voice", type=Path, help="voice profile to bundle (default: the profile the skill would read)")
    parser.add_argument("--out", type=Path, help="zip to write (default: next to the profile)")
    args = parser.parse_args()

    voice = (args.voice or default_voice()).expanduser()
    if not voice.is_file() or not voice.read_text().strip():
        print(f"no voice profile at {voice}: create one with writewell-voice-onboard, or pass --voice", file=sys.stderr)
        return 1

    out = (args.out or voice.parent / "writewell-with-voice-private.zip").expanduser()
    if inside(out, ROOT):
        print(f"{out} is inside this repository: write the zip somewhere else, it contains your profile", file=sys.stderr)
        return 1

    manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())
    name, version = manifest["name"], manifest["version"]

    files = plugin_files()
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, (Path(name) / path.relative_to(PLUGIN)).as_posix())
        archive.write(voice, (Path(name) / BUNDLED).as_posix())

    print(f"{name} {version} with the profile from {voice}")
    print(f"wrote {out} ({len(files) + 1} files)")
    print("Upload it yourself, for the Claude apps: Plugins, Add, Upload plugin.")
    print("Keep it private, and build it again after you change the profile.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
