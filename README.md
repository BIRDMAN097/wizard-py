# wizard

Customize your terminal — a background photo and a colored prompt, without
learning the cryptic escape codes.

Two features, one wizard:

    Background photo  —  via tybg (the Terminology terminal)
    Colored prompt    —  a PS1 string built from plain choices

Both install safely — backup first, markers in .bashrc, undo in the comment.

---

## What you get

Before — the default Ubuntu prompt:

    weezy@weezy-Latitude-5580:~$

After — a colored prompt and a background photo:

    weezy@weezy-Latitude-5580:~/python $
    ↑ green  ↑ blue   ↑ yellow   ↑ white

    [ the background photo visible behind all of it ]

The prompt is built from your choices. The photo is set by tybg.

---

## Quick start

### 1. Install the requirements

    pip install pyfiglet colorama

For the background photo — the Terminology terminal:

    sudo apt install terminology

### 2. Run the wizard

    python3 wizard.py

### 3. Pick segments — in order

    Pick segments (space-separated numbers):
      1. username
      2. hostname
      3. directory
      4. dirname
      5. time
      6. date
      7. prompt
      8. at          @
      9. colon       :
      10. space
      11. background  background photo (Terminology only)

    > 1 8 2 9 3 10 7 11

That order — username, at, hostname, colon, directory, space, prompt —
builds a normal-looking prompt: \u@\h:\w \$

### 4. Pick colors — one per segment

The wizard shows the 8 colors. Pick one for each segment.

### 5. Preview — the real prompt, before install

    weezy@weezy-Latitude-5580:~/python $

...in actual color — before anything is installed.

### 6. Install

    Install PS1? [y/N]: y

    (if background was picked)
    photo path: /home/weezy/pictures/photo.jpg

Both installs are separate. Do PS1 only, photo only, or both.

### 7. Apply

    source ~/.bashrc

The prompt and photo appear immediately.

---

## The pick order matters

The order you pick the segments is the order they appear in the prompt:

    1 8 2 9 3 10 7
    username  at  hostname  colon  directory  space  prompt
    →  \u@\h:\w \$
    →  weezy@host:~/path $

Wrong order — directory before colon, prompt not picked:

    1 3 9 10
    →  \u\w: \$
    →  weezy~/python :     ← the colon trails

Right order — colon between host and directory, $ at the end:

    1 8 2 9 3 10 7
    →  \u@\h:\w \$
    →  weezy@host:~/path $

---

## What the wizard builds

The PS1 is a string of escape codes:

    \[\e[32m\]\u\[\e[0m\]

    \[ \]     invisible markers — bash ignores them for width
    \e[32m    set color green (ANSI 32)
    \u        username
    \[\e[0m\] reset color

The wizard builds this from your choices — no escape codes to type.

The preview expands it to show the real prompt:

    \u → weezy
    \h → weezy-Latitude-5580
    \w → ~/python
    \$ → $
    \e → the ESC byte (terminal renders the color)

---

## The background photo — Terminology only

The photo feature uses tybg, which ships with the Terminology terminal.
It works only inside a running Terminology window.

| Terminal | photo feature |
|---|---|
| Terminology (Bodhi default) | works out of the box |
| Ubuntu with Terminology | sudo apt install terminology |
| GNOME Terminal / Konsole / others | not available — tybg not found |

The wizard checks for tybg before installing. If missing:

    ERROR: the background photo requires the Terminology terminal.
      On Ubuntu:  sudo apt install terminology
      On Bodhi:   Terminology is the default -- open it and re-run.

On Bodhi — Terminology is the default, the feature just works.
On Ubuntu — one apt install away, then open Terminology.

---

## How the safe install works

Every install backs up .bashrc first:

    ~/.bashrc.bak-YYYYMMDD-HHMMSS

The PS1 is appended in a marker block:

    # >>> wizard PS1 >>>
    # wizard 20261225-... -- to undo: cp ... ...
    export PS1='...'
    # <<< wizard PS1 <<<

The photo is appended in its own block:

    # >>> wizard photo >>>
    if command -v tybg >/dev/null 2>&1; then
        tybg "/path/to/photo.jpg"
    fi
    # <<< wizard photo <<<

Re-installing replaces the old block — one PS1, one photo. The markers
make the replacement possible.

The command -v guard means if tybg is ever removed, the line silently
skips instead of erroring every time a terminal opens.

---

## Reset to default

### Restore from the backup

    ls -lt ~/.bashrc.bak-*

    cp ~/.bashrc.bak-YYYYMMDD-HHMMSS ~/.bashrc
    source ~/.bashrc

The earliest backup is the pre-install state.

### Or delete the marker blocks by hand

Open ~/.bashrc — delete everything from:

    # >>> wizard PS1 >>>

through:

    # <<< wizard PS1 <<<

Same for the photo block.

### Or reset the photo

    tybg ""

Resets the background in the current Terminology session.

---

## Test safely — don't touch your real .bashrc

    cp ~/.bashrc /tmp/test_bashrc
    python3 wizard.py --file /tmp/test_bashrc

Installs to /tmp/test_bashrc instead of ~/.bashrc. Test without risk.

    tail -15 /tmp/test_bashrc
    bash -n /tmp/test_bashrc && echo "syntax OK"

---

## Requirements

- Python 3
- pyfiglet + colorama

    pip install pyfiglet colorama

- Terminology — for the background photo only

    sudo apt install terminology

---

## Troubleshooting

ERROR: ~/.bashrc not found

    Check the path. The file must exist.

ERROR: photo not found

    The photo path is wrong. Check with ls.

ERROR: the background photo requires the Terminology terminal

    sudo apt install terminology
    Then open Terminology and re-run.

PS1 doesn't show after install

    source ~/.bashrc
    (or open a new terminal)

Colors look wrong — green shows as red, blue is invisible

    Your terminal's color scheme is remapping the 8 basic ANSI
    colors. That's a terminal theme issue, not the wizard.
    Fix: reset the terminal's color scheme in its settings
    (Terminology: Settings > Colors; GNOME Terminal: Preferences
    > Profile > Colors > reset).

Prompt wraps wrong on long commands

    The \[ \] width markers are missing. The color codes are
    being counted as visible characters. Re-run the wizard and
    install again — the current version always includes \[ \].

---

## What I learned

- PS1 escape codes: \[ \] for invisible width, \e[..m set color, \e[0m reset
- The width markers matter — without them, long commands wrap wrong
- Safe install: backup, append with markers, undo command in the comment
- Marker blocks let re-installs replace the old block instead of stacking
- shutil.copy2 — backup with metadata preserved
- shutil.which("tybg") — check before using, clear error if missing
- The command -v guard in .bashrc — if the tool is removed, the line skips
- os.geteuid() for root check — effective uid, not real uid
- f-strings with nested quotes — double inside single, or triple quotes
