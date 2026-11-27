#!/usr/bin/env python3
"""Git guardrails for all Claude Code sessions (PreToolUse/Bash hook).

Rules (see ~/.claude/CLAUDE.md):
  1. NEVER git stash / pop / drop / apply / push / save / store / clear
     (stack global to the repository, shared between parallel sessions; real
     incident on 2026-08-01: a pop brought back another session's work, 22 files
     in conflict). Allowed: stash create / list / show.
  2. NEVER git reset --hard nor git clean -f* without the user's explicit approval.
  3. NEVER a forced push (-f, --force*, refspec +src:dst) without the user's approval.
  4. A green typecheck is mandatory before any git push on mapped repos
     (see TYPECHECK_MAP). Emergency escape hatch, with the user's approval:
     prefix the command with GIT_GUARD_TYPECHECK=0 (a real assignment, not
     quoted text).

Analysis (v3, hardened after a cross-review by a second model on 2026-08-03):
  - backslash-newline continuations are joined BEFORE splitting;
  - split into segments on | ; & \n ONLY outside quotes (a commit
    message containing "; git stash" no longer creates a false segment);
  - each segment is tokenized (shlex); we skip VAR=x assignments,
    wrappers (env/time/nohup/...) and their flags, and shell keywords
    (if/then/while/...) to find the effective command;
  - the rules only apply if that command is `git`, with recursion
    into `bash -c` / `-lc` payloads;
  - judgment by TOKENS (quoted text triggers nothing);
  - untokenizable segment (residual unclosed quote) containing `git`:
    coarse text analysis, on the blocking side (fail-safe).

Threat model: ACCIDENTAL use by a well-meaning agent. A deliberately obfuscated
bypass remains possible (partly covered by permissions.deny); that is not
the goal of this guard.

Hook contract: exit 0 = allowed, exit 2 = blocked (stderr shown to the agent).
Internal script error = allowed (a broken guard must not block all
Bash); but any failure to RUN the typecheck on a mapped repo = blocked.
"""
import json
import os
import re
import shlex
import subprocess
import sys

WRAPPERS = ("env", "time", "nohup", "command", "exec", "caffeinate")
SHELLS = ("bash", "sh", "zsh", "dash", "ksh")
SHELL_KEYWORDS = ("if", "then", "else", "elif", "fi", "while", "until", "do", "done", "!", "{", "(")
GIT_GLOBAL_OPTS_WITH_ARG = ("-C", "-c", "--git-dir", "--work-tree", "--exec-path")

TYPECHECK_MAP = [
    # (pattern searched in the origin remote URL, args passed to node_modules/.bin/tsc,
    #  displayed description). TO CUSTOMIZE: one line per repo where the typecheck
    #  must be green before any push. Leaving the list empty disables this rule,
    #  the git guards (stash/reset/clean/force) still apply.
    # ("my-repo", ["--noEmit"], "tsc --noEmit"),
    # ("my-monorepo", ["--noEmit", "-p", "apps/web/tsconfig.json"],
    #  "tsc --noEmit -p apps/web/tsconfig.json"),
]

TSC_TIMEOUT = 360  # seconds; fail-closed beyond that

STASH_MSG = (
    "BLOCKED by the git guardrail (setup rule, non-negotiable): `git stash` is "
    "forbidden on these repos. The stash stack is GLOBAL to the repository and shared between "
    "parallel sessions: a pop can hand back ANOTHER session's work "
    "(real incident on 2026-08-01, 22 files in conflict). Instead: commit early "
    "(even if you rewrite later), work in a dedicated worktree (`git worktree add`), or "
    "use `git stash create` (makes a commit without touching the stack)."
)
RESET_MSG = (
    "BLOCKED by the git guardrail: `git reset --hard` is forbidden without the user's "
    "explicit approval (paths shared between parallel sessions, possible loss of work). "
    "Alternatives: a targeted `git restore <file>`, or a throwaway worktree. "
    "If it is really necessary, ask the user first."
)
CLEAN_MSG = (
    "BLOCKED by the git guardrail: `git clean -f` is forbidden without the user's explicit "
    "approval (deletes untracked files that may belong to another "
    "parallel session). `git clean -n` (dry-run) is allowed; for anything else, "
    "ask the user."
)
FORCE_MSG = (
    "BLOCKED by the git guardrail: forced push is forbidden without the user's explicit approval "
    "(history rewrite on a repo shared between sessions). This includes -f, "
    "--force*, grouped short options containing f, and +src:dst refspecs. "
    "Ask the user first."
)

# Set during the analysis if the GIT_GUARD_TYPECHECK=0 escape hatch appears
# as a REAL assignment prefixing a command (not quoted text).
HATCH = {"active": False}


def deny(msg):
    sys.stderr.write(msg + "\n")
    sys.exit(2)


def allow_with_message(msg):
    print(json.dumps({"systemMessage": msg}))
    sys.exit(0)


def split_segments(cmd):
    """Split on | ; & and newlines, OUTSIDE quotes. Backslash-newline
    continuations have already been joined by the caller."""
    segs, buf, quote, esc = [], [], None, False
    for ch in cmd:
        if esc:
            buf.append(ch)
            esc = False
            continue
        if ch == "\\" and quote != "'":
            esc = True
            buf.append(ch)
            continue
        if quote:
            buf.append(ch)
            if ch == quote:
                quote = None
        elif ch in ("'", '"'):
            quote = ch
            buf.append(ch)
        elif ch in "|;&\n":
            segs.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    segs.append("".join(buf))
    return [s for s in (x.strip() for x in segs) if s]


def git_token_lists(segment, depth=0):
    """[(kind, payload)] where kind = 'tokens' (payload = tokens from git) or
    'raw' (text fallback). Skips assignments, wrappers + their flags, and
    shell keywords; recurses into bash -c / -lc."""
    out = []
    if depth > 4:
        return out
    try:
        tokens = shlex.split(segment, posix=True)
    except ValueError:
        if re.search(r"\bgit\b", segment):
            out.append(("raw", segment))
        return out
    i = 0
    while i < len(tokens):
        t = tokens[i]
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", t):
            if t == "GIT_GUARD_TYPECHECK=0":
                HATCH["active"] = True
            i += 1
        elif t in WRAPPERS:
            i += 1
            while i < len(tokens) and tokens[i].startswith("-"):
                i += 1
        elif t in SHELL_KEYWORDS:
            i += 1
        else:
            break
    if i >= len(tokens):
        return out
    head = os.path.basename(tokens[i])
    if head == "git":
        out.append(("tokens", tokens[i:]))
    elif head in SHELLS:
        for j in range(i + 1, len(tokens) - 1):
            # exact -c or grouped (-lc, -xc...): the payload is the next token.
            if tokens[j] == "-c" or (re.match(r"^-[a-zA-Z]+$", tokens[j]) and "c" in tokens[j]):
                for sub in split_segments(tokens[j + 1]):
                    out.extend(git_token_lists(sub, depth + 1))
    return out


def git_subcommand(tokens):
    """(subcommand, remaining tokens, value of -C if any)."""
    i, c_dir = 1, None
    while i < len(tokens):
        t = tokens[i]
        if t in GIT_GLOBAL_OPTS_WITH_ARG:
            if t == "-C" and i + 1 < len(tokens):
                c_dir = tokens[i + 1]
            i += 2
            continue
        if t.startswith("-"):
            i += 1
            continue
        return t, tokens[i + 1:], c_dir
    return "", [], c_dir


def check_tokens(tokens):
    sub, rest, _ = git_subcommand(tokens)
    if sub == "stash":
        action = rest[0] if rest and not rest[0].startswith("-") else ""
        if action not in ("create", "list", "show"):
            deny(STASH_MSG)
    elif sub == "reset":
        if "--hard" in rest:
            deny(RESET_MSG)
    elif sub == "clean":
        for t in rest:
            if t == "--force" or (re.match(r"^-[a-zA-Z]+$", t) and "f" in t):
                deny(CLEAN_MSG)
    elif sub == "push":
        for t in rest:
            if t in ("--force", "--force-with-lease", "--force-if-includes") or t.startswith("--force-with-lease="):
                deny(FORCE_MSG)
            if re.match(r"^-[a-zA-Z]+$", t) and "f" in t:  # -f, -uf, -fu...
                deny(FORCE_MSG)
            if t.startswith("+") and len(t) > 1:  # forced refspec +src:dst
                deny(FORCE_MSG)


def check_raw(segment):
    """Text fallback for untokenizable segments: coarse, on the blocking side."""
    opts = r"(?:-C\s+\S+\s+|-c\s+\S+\s+|--git-dir=\S+\s+|--work-tree=\S+\s+)*"
    m = re.search(r"\bgit\s+" + opts + r"stash\b\s*(\S*)", segment)
    if m and m.group(1) not in ("create", "list", "show"):
        deny(STASH_MSG)
    if re.search(r"\bgit\s+" + opts + r"reset\b[^\n]*--hard", segment):
        deny(RESET_MSG)
    m = re.search(r"\bgit\s+" + opts + r"clean\b([^\n]*)", segment)
    if m and re.search(r"(?:^|\s)-{1,2}(?:force|[a-zA-Z]*f)", m.group(1)):
        deny(CLEAN_MSG)
    if re.search(r"\bgit\s+" + opts + r"push\b", segment) and (
        re.search(r"(?:^|\s)--force(?:-with-lease|-if-includes)?\b", segment)
        or re.search(r"(?:^|\s)-[a-zA-Z]*f\b", segment)
    ):
        deny(FORCE_MSG)


def push_c_dirs(entries):
    """The -C values of detected git push commands (prioritized to
    identify the repo to typecheck)."""
    dirs = []
    for kind, payload in entries:
        if kind == "tokens":
            sub, _, c_dir = git_subcommand(payload)
            if sub == "push" and c_dir:
                dirs.append(c_dir)
    return dirs


def has_push(entries):
    for kind, payload in entries:
        if kind == "tokens":
            if git_subcommand(payload)[0] == "push":
                return True
        elif re.search(r"\bgit\b[^\n]*\bpush\b", payload):
            return True
    return False


def find_repo_dir(cmd, cwd, priority_dirs):
    dirs = []
    for d in priority_dirs:
        if not os.path.isabs(d) and cwd:
            d = os.path.join(cwd, d)
        d = os.path.expanduser(d)
        if os.path.isdir(d):
            dirs.append(d)
    m = re.search(r"\bcd\s+(?:\"([^\"]+)\"|'([^']+)'|(\S+))", cmd)
    if m:
        target = os.path.expanduser(os.path.expandvars(m.group(1) or m.group(2) or m.group(3)))
        if os.path.isdir(target):
            dirs.append(target)
    if cwd and os.path.isdir(cwd):
        dirs.append(cwd)
    for d in dirs:
        try:
            url = subprocess.run(
                ["git", "-C", d, "remote", "get-url", "origin"],
                capture_output=True, text=True, timeout=10,
            )
            if url.returncode == 0:
                top = subprocess.run(
                    ["git", "-C", d, "rev-parse", "--show-toplevel"],
                    capture_output=True, text=True, timeout=10,
                )
                if top.returncode == 0:
                    return url.stdout.strip(), top.stdout.strip()
        except Exception:
            continue
    return None, None


def check_typecheck_gate(cmd, cwd, priority_dirs):
    if os.environ.get("GIT_GUARD_TYPECHECK") == "0" or HATCH["active"]:
        allow_with_message(
            "⚠️ Typecheck guard explicitly disabled (GIT_GUARD_TYPECHECK=0) for this push."
        )
    origin, toplevel = find_repo_dir(cmd, cwd, priority_dirs)
    if not origin:
        return
    for pattern, tsc_args, desc in TYPECHECK_MAP:
        if pattern in origin:
            tsc_bin = os.path.join(toplevel, "node_modules", ".bin", "tsc")
            if not os.path.exists(tsc_bin):
                # Accepted trade-off (review of Aug 3, finding 5): a worktree without
                # node_modules cannot typecheck; requiring an npm ci of
                # several minutes would push toward the permanent escape hatch.
                # The GitHub CI (typecheck.yml) catches this case after the push.
                allow_with_message(
                    "⚠️ Typecheck guard skipped: node_modules missing from " + toplevel
                    + " (worktree without install?). The GitHub CI will check after the push."
                )
            try:
                res = subprocess.run(
                    [tsc_bin] + tsc_args, cwd=toplevel,
                    capture_output=True, text=True, timeout=TSC_TIMEOUT,
                )
            except subprocess.TimeoutExpired:
                deny(
                    "BLOCKED: the typecheck (" + desc + ") did not finish within " + str(TSC_TIMEOUT)
                    + "s in " + toplevel + ". Run it by hand, check that it is green, "
                    "then retry the push (or GIT_GUARD_TYPECHECK=0 with the user's approval)."
                )
            except Exception as e:
                # FileNotFoundError, PermissionError...: fail-closed, never
                # a silent allow when the guard cannot verify.
                deny(
                    "BLOCKED: unable to RUN the typecheck (" + desc + ") in "
                    + toplevel + ": " + repr(e) + ". Check the environment, run the "
                    "typecheck by hand, then retry the push."
                )
            out = (res.stdout or "") + "\n" + (res.stderr or "")
            # Errors in .next/ are stale build artifacts (e.g.
            # .next/types/validator.ts referencing a route deleted since the
            # last build). Vercel rebuilds from scratch and remains the safety net for
            # route conformance; we only judge the source code.
            err_lines = [
                l for l in out.splitlines()
                if "error TS" in l and not re.match(r"(?:.*/)?\.next/", l.strip())
            ]
            if err_lines:
                deny(
                    "BLOCKED: typecheck RED (" + desc + ") in " + toplevel + ". "
                    "The user's rule: we never push code that does not typecheck. "
                    "Fix it first:\n" + "\n".join(err_lines[-25:])
                )
            if res.returncode != 0 and "error TS" not in out:
                deny(
                    "BLOCKED: the typecheck (" + desc + ") failed with no readable TS error "
                    "in " + toplevel + " (the guard cannot verify). Detail:\n"
                    + "\n".join(out.strip().splitlines()[-15:])
                )
            return
    # unmapped repo: no gate


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        sys.exit(0)
    cmd = (data.get("tool_input") or {}).get("command") or ""
    if "git" not in cmd:
        sys.exit(0)
    # Backslash-newline continuations: the shell joins them, so do we (review
    # of Aug 3, finding 1: otherwise `git reset \\\n --hard` escapes the splitting).
    cmd_joined = re.sub(r"\\\n\s*", " ", cmd)
    entries = []
    for segment in split_segments(cmd_joined):
        entries.extend(git_token_lists(segment))
    for kind, payload in entries:
        if kind == "tokens":
            check_tokens(payload)
        else:
            check_raw(payload)
    if has_push(entries):
        check_typecheck_gate(cmd_joined, data.get("cwd") or "", push_c_dirs(entries))
    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        # A broken guard must never block all of Bash: we allow.
        sys.exit(0)
