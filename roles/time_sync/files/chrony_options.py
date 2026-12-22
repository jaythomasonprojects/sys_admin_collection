"""Compute chrony's DAEMON_OPTS line with or without "-s", without evaluating shell code.

Usage: chrony_options.py <defaults file> <true|false>

Prints JSON: "line" is the DAEMON_OPTS line to write, or null when there's nothing to manage
(no assignment and "-s" not wanted), and "mode" is the file's current mode so the Ansible
task that writes the line keeps it.
"""

import json
import re
import shlex
import stat
import sys
from io import StringIO
from pathlib import Path

path = Path(sys.argv[1])
enabled = sys.argv[2] == "true"
text = path.read_text() if path.exists() else ""
assignments = re.findall(r"(?m)^([ \t]*DAEMON_OPTS=)(.*)$", text)
line = None
if assignments:
    # The shell keeps the last assignment, so that's the one chrony starts with.
    prefix, raw = assignments[-1]
    stream = StringIO(raw)
    lexer = shlex.shlex(stream, posix=True)
    lexer.whitespace_split = True
    lexer.commenters = ""
    options = lexer.get_token()
    trailing = stream.read()
    # Accept one quoted or unquoted word plus an optional comment. Anything else (an empty
    # value, unquoted spaces, a second command) can't be edited safely without a shell.
    # Refuse expansion markers rather than silently turning shell expressions into literal options.
    if (
        options is None
        or "$" in options
        or "`" in options
        or (trailing.strip() and not trailing.lstrip().startswith("#"))
    ):
        raise ValueError("DAEMON_OPTS must be a literal packaged option assignment")
    updated = options
    # A standalone "-s" word, not part of another option such as "-sx" or "--s".
    option = re.compile(r"(?<!\S)-s(?=\s|$)")
    if enabled:
        if not option.search(options):
            updated += (" " if options and not options[-1].isspace() else "") + "-s"
    else:
        updated = option.sub("", options)
    line = prefix + raw
    if updated != options:
        # Escape for a double-quoted shell string so the value stays literal text.
        escaped = updated.replace("\\", "\\\\").replace('"', '\\"')
        comment = " " + trailing.lstrip() if trailing.strip() else ""
        line = f'{prefix}"{escaped}"{comment}'
elif enabled:
    line = 'DAEMON_OPTS="-s"'

mode = f"{stat.S_IMODE(path.stat().st_mode):04o}" if path.exists() else "0644"
print(json.dumps({"line": line, "mode": mode}))
