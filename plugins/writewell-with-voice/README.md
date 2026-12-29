# writewell-with-voice

Version **1.6.0**. Writing pipeline that strips AI patterns, enforces language discipline, removes clutter, runs a quality check, and applies your own voice profile.

It continues writewell 1.5.0: the same steps and the same voice lookup (`WRITEWELL_VOICE_PATH`, then `~/.config/writewell/voice.md`, then the old in-plugin file). 1.6.0 adds one step between the last two, for private builds only: a `voice.md` next to the skill (see [Claude apps](#claude-apps)). The generic pipeline, with no personal voice, is [writewell](../writewell/README.md) 2.0.0. The two plugins can be installed together.

## What it does

1. **Strips AI patterns** — significance inflation, promotional language, filler, hedging, chatbot artifacts
2. **Applies your voice** — when a personal voice profile is present, rewrites in that style
3. **Enforces language discipline** — dead metaphors, padded verbs, prefer short words, active voice
4. **Removes clutter** — filler cuts and readability across three revision passes
5. **Checks quality** — natural voice, clear purpose, brevity

Works without a profile using general principles. writewell-voice-onboard builds a personal voice profile from your posts.

## Skills

| Skill | Role | Claude Code | Codex / Cursor / Grok Bot |
|-------|------|-------------|---------------------------|
| `writewell-with-voice` | Main pipeline | `/writewell-with-voice:writewell-with-voice` | `/writewell-with-voice` (skill name) |
| `writewell-voice-onboard` | Build a personal voice profile | `/writewell-with-voice:writewell-voice-onboard` | `/writewell-voice-onboard` (skill name) |

`writewell-voice-onboard` lives at `skills/writewell-voice-onboard/SKILL.md` next to `skills/writewell-with-voice/SKILL.md`. No host needs an extra skills path.

Codex, Cursor, and Grok Bot invoke a skill by its name alone, so both skill names are scoped to this plugin and can sit beside generic `writewell`.

## Install

Shared marketplace steps for Claude Code, Codex, and Cursor / Grok Bot: [skillpack install](../../README.md#install).

Then install this plugin only:

```
# Claude Code
/plugin install writewell-with-voice@skillpack

# Codex (after marketplace add)
codex plugin add writewell-with-voice@skillpack

# Cursor / Grok Bot
# Import https://github.com/p3ob7o/skillpack, then install writewell-with-voice
```

## Usage

Give it text to rewrite:

```
[paste your draft here]
```

## Personalize

Run writewell-voice-onboard with either:

- **Individual post URLs** — links to specific articles or posts
- **A blog homepage + count** — homepage URL and how many recent posts to analyze

Onboard reads the samples, distills style across dimensions (sentence structure, tone, vocabulary, openings, closings, formatting, rhetorical devices), and writes a profile **outside** the plugin. The voice profile is not distributed with the skill.

### Profile lookup order

1. `WRITEWELL_VOICE_PATH` if set (use an absolute path; some hosts do not expand `~`)
2. `$XDG_CONFIG_HOME/writewell/voice.md`, or `~/.config/writewell/voice.md` when `XDG_CONFIG_HOME` is unset
3. `skills/writewell-with-voice/voice.md` — only in a private build, for a host that cannot read your home directory (see [Claude apps](#claude-apps))
4. Legacy `skills/writewell-with-voice/voice/SKILL.md` — migration fallback only

The new file is `voice.md`, not `SKILL.md`, so hosts do not register it as a skill, and it lives outside the plugin unless you build a private copy. If only the legacy file exists, the skill offers to copy it to the destination (custom path when set, otherwise the per-user default).

The `voice/` folder, its README, and `.gitkeep` remain in the tree for that fallback path but are unused for new profiles.

### One profile on more than one computer

Set `WRITEWELL_VOICE_PATH` to an absolute synced path. Onboard writes that file when the variable is set.

**Claude Code** — `env` in `~/.claude/settings.json`:

```json
{
  "env": {
    "WRITEWELL_VOICE_PATH": "/Users/you/Sync/writewell/voice.md"
  }
}
```

**Codex** — `shell_environment_policy.set` in `~/.codex/config.toml`. A shell `export` alone is not enough while `inherit` is the usual `core` baseline:

```toml
[shell_environment_policy]
set = { WRITEWELL_VOICE_PATH = "/Users/you/Sync/writewell/voice.md" }
```

**Cursor (macOS)** — GUI apps do not load `~/.zshrc`. Set for GUI apps, then restart Cursor:

```
launchctl setenv WRITEWELL_VOICE_PATH /Users/you/Sync/writewell/voice.md
```

**Cursor (Linux)** — export `WRITEWELL_VOICE_PATH` in the environment that starts Cursor. If the sandbox refuses a read outside the project, allow that path.

**Grok Bot** — do not use Bot Secrets (those values are hidden from the bot, including in Shell). Copy the profile to `~/.config/writewell/voice.md` on the Grok Bot computer, or export `WRITEWELL_VOICE_PATH` in a profile that computer's agent actually reads. Update, Recover, and Reset can wipe files and shell profiles; keep a synced copy and restore the path there.

### Claude apps

The Claude apps (chat, Cowork, web, mobile) keep plugins on your account, not on your computer. A skill there runs with only the plugin's own files. It cannot read `~/.config/writewell/voice.md`, and `WRITEWELL_VOICE_PATH` has nowhere to point. Installed from the marketplace, this plugin would find no profile there.

For these apps, build a private copy that carries your profile. From a checkout of this repository:

```
python3 scripts/build-private-plugin.py
```

It bundles the profile the skill would read on your computer (or the one you pass with `--voice`) as `skills/writewell-with-voice/voice.md`, and writes `writewell-with-voice-private.zip` next to that profile (or to `--out`). It refuses to write inside the repository.

Upload the zip yourself: in the Claude app, open **Plugins**, select **Add**, then **Upload plugin** ([Anthropic's guide](https://claude.com/docs/cowork/guide/plugins)). Remove an older upload of this plugin first.

- The zip contains your profile. Keep it private. `.gitignore` ignores a bundled `voice.md`, and the manifest check fails when one is in the tree.
- Build and upload again after you change the profile or update the plugin. An upload does not follow the marketplace.
- Claude Code, Codex, Cursor, and Grok Bot do not need this. They read the profile from your computer, and a profile there wins over a bundled one.

## Structure

```
skills/
  writewell-voice-onboard/
    SKILL.md                     # Writes the profile outside the plugin
  writewell-with-voice/
    SKILL.md                     # Main writing pipeline
    voice/                       # Legacy only; not where new profiles are written
      README.md
      .gitkeep
```

## Credits

Writing principles draw from:

- **George Orwell** — "Politics and the English Language"
- **William Zinsser** — "On Writing Well"
- **David Ogilvy** — "Ogilvy on Advertising"
- **Wikipedia** — "Signs of AI writing"
