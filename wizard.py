#!/usr/bin/env python3

import os
import socket
import datetime
import pyfiglet
import sys
import shutil

SEGMENTS ={'username': r'\u',
           'hostname': r'\h',
           'directory': r'\w',
           'dirname': r'\W',
           'time': r'\t',
           'date': r'\d',
           'prompt': r'\$',
           'at': '@',
           'colon': ':',
           'space': ' ',
                }

COLORS = {'black':'38;2;120;120;120',
          'red': '38;2;255;90;90',
          'green': '38;2;90;230;90',
          'yellow': '38;2;240;230;90',
          'blue': '38;2;100;160;255',
          'magenta': '38;2;220;120;220',
          'cyan': '38;2;120;220;220',
          'white': '38;2;240;240;240'}

FEATURES = {"background": "background photo (Terminology only)."}

def banner ():
    title = pyfiglet.figlet_format("WIZARD", font="slant")
    print(title.rstrip)
    print("\n     TERMINAL CUSTOMIZER")
    print("       VERSION 1.0\n")
    
def safe_input(prompt):
    try:
         return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
              print()
              raise SystemExit(0)

def short_path(p):
    home = os.path.expanduser("~")
    if p.startswith(home):
       return "~" + p[len(home):]
    return p

def preview(ps1_template):
    """ Expand a PS1 template into a real colored prompt string."""
    s = ps1_template.replace(r"\[", "").replace(r"\]", "")
    s = s.replace(r"\u", os.environ.get("USER", "user"))
    s = s.replace(r"\h", socket.gethostname().split(".")[0])
    s = s.replace(r"\w", short_path(os.getcwd()))
    s = s.replace(r"\W", os.path.basename(os.getcwd()))
    s = s.replace(r"\t", datetime.datetime.now().strftime("%H:%M:%S"))
    s = s.replace(r"\d", datetime.datetime.now().strftime("%a %b %d"))
    s = s.replace(r"\$", "#" if os.geteuid() == 0 else "$")
    s = s.replace(r"\e", "\x1b")
    return s

def pick_segments():
    print("\nPick segments (space-seperated numbers):")
    all_items = list(SEGMENTS.keys()) + list(FEATURES.keys())
    for i, name in enumerate(all_items, 1):
           note = FEATURES.get(name, "") 
           print(f"  {i}.  {name}  {note}")
    while True:
          picks = safe_input("\n> ").split()
          try:
               chosen = [all_items[int(p) - 1] for p in picks]
               if not chosen:
                  print("pick at least one")
                  continue
               return chosen
          except (ValueError, IndexError):
                    print("enter numbers between 1 and ", len(all_items))

def pick_colors(chosen):
    print("\nPick a color for each: ")
    color_list = list(COLORS.keys())
    for i, c in enumerate(color_list, 1):
         print(f"     {i}.   {c}", end="   ")
    print()

    choices = []
    for seg in chosen:
        if seg not in SEGMENTS:
           continue
        while True:
              n = safe_input(f"   {seg} -> color #")
              try:
                   idx = int(n) - 1
                   if 0 <= idx < len(color_list):
                      choices.append((seg, color_list[idx]))
                      break
              except ValueError:
                     pass
              print("enter a number 1 -" + str(len(color_list)))
    return choices

def backup_bashrc(bashrc):
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = f'{bashrc}.bak-{stamp}'
    shutil.copy2(bashrc, backup)
    print(f" backed up: {backup}")
    return stamp, backup

def strip_block(content, start, end):
    while start in content:
          s = content.find(start)
          e = content.find(end)
          if e == -1:
             break
          content = content[:s] + content[e + len(end):]
    return content

def install_ps1(ps1, bashrc=None):
    bashrc = bashrc or os.path.expanduser("~/.bashrc")
    if not os.path.exists(bashrc):
       print(f"ERROR: {bashrc} not found")
       return False
    stamp, backup = backup_bashrc(bashrc)
    with open(bashrc) as f:
         content = f.read()

    content = strip_block(content, START_PS1, END_PS1)
    content += (
                f"\n{START_PS1}\n"
                f"# WIZARD {stamp} -- to undo: cp {backup} {bashrc}\n"
                f"export PS1='{ps1}'\n"
                f"{END_PS1}\n"
        )
    with open(bashrc, "w") as f:
         f.write(content)

    print(f"  installed to {bashrc}")
    print(f"  run: source {bashrc}")
    return True

def add_photo(photo_path, bashrc=None):
    """Set a terminal background photo via tybg (terminologyonly)."""
    bashrc = bashrc or os.path.expanduser("~/.bashrc")
    photo_path = os.path.expanduser(photo_path)

    if not os.path.exists(bashrc):
       print(f"ERROR: {bashrc} not found")
       return False
    if not os.path.exists(photo_path):
       print(f"ERROR: photo not found: {photo_path}")
       return False
    if not shutil.which("tybg"):
       print("ERROR: the background photo requires the Terminology terminal.")
       print("  On Ubuntu: sudo apt install terminology")
       print("  On bodhi: Terminology is the default -- open it and run.")
       return False
    stamp, backup = backup_bashrc(bashrc)
    with open(bashrc) as f:
         content = f.read()
    content = strip_block(content, START_PHOTO, END_PHOTO)
    content +=(
        f"\n{START_PHOTO}\n"
        f"\n# terminal background photo (wizard {stamp})\n"
        f"# WIZARD {stamp} -- to undo: cp {backup} {bashrc}\n"
        f"if command -v tybg >/dev/null 2>&1; then\n"
        f"     tybg '{photo_path}'\n"
        f"fi\n"
        f"{END_PHOTO}\n"
        )
    with open(bashrc, "w") as f:
         f.write(content)
    print(f"      photo installed: {photo_path}")
    print(f"      run: source {bashrc} (inside Terminology)")
    return True

def colorize(segment, color):
    code = COLORS[color]
    seg = SEGMENTS[segment]
    return rf"\[\e[{code}m\]{seg}\[\e[0m\]"

def build_ps1(choices):
    return "".join(colorize(s, c) for s, c in choices)

if __name__ == "__main__":
     banner()
     bashrc_path = None
# -- file /tmp/test_bashrc for safe testing
     if "--file" in sys.argv:
        i = sys.argv.index("--file")
        if i + 1 < len(sys.argv):
           bashrc_path = sys.argv[i + 1]
     chosen = pick_segments()
     segs = [s for s in chosen if s in SEGMENTS]
     if segs:
        choices = pick_colors(segs)
        ps1 = build_ps1(choices)
        print("\nPreview:")
        print(" " + preview(ps1))
        if safe_input("\nINSTALL PS1? [y/n] : ").lower() == "y":
           install_ps1(ps1, bashrc=bashrc_path)
     
     if "background" in chosen:
        path = safe_input("  photo path: ")
        add_photo(path, bashrc=bashrc_path)
 
