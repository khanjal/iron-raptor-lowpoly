"""What must not be published from this computer: private paths, email addresses and anything like a token (standard library only).

tools/gh_blender.py runs this over every file it is about to push for `--with`, and over the script's arguments. It reads line by line and reports the line's
number and what it looks like, never the line itself. It is a net for mistakes, not proof that a file is safe: read what you publish.
"""

import getpass
import re

PATTERNS = (
    ("a drive path", r"(?<![A-Za-z])[A-Za-z]:(?:\\|/(?!/))"),
    ("a network folder", r"(?<!\\)\\\\[A-Za-z0-9][\w.-]+\\[\w$]|(?<![\w:/])//[A-Za-z0-9][\w.-]*/[\w$]+/"),
    ("a private network address", r"(?<![\d.])(?:10(?:\.\d{1,3}){3}|192\.168(?:\.\d{1,3}){2}|172\.(?:1[6-9]|2\d|3[01])(?:\.\d{1,3}){2})(?![\d.])"),
    ("a Users folder", r"(?i)[\\/]users[\\/]"),
    ("a home folder", r"(?<![\w.])/(?:home|root)/|~[\\/]|(?i:appdata[\\/])"),
    ("a home folder variable", r"(?i)%(?:userprofile|homepath|appdata|localappdata)%|\$(?:env:)?(?:home\b|userprofile\b)"),
    ("an email address", r"[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,}"),
    ("a GitHub token", r"gh[pousr]_[A-Za-z0-9]{16,}|github_pat_\w{20,}"),
    ("an API key", r"\bsk-[\w-]{16,}|\bAKIA[0-9A-Z]{16}|\bAIza[\w-]{30,}|\bxox[abprs]-[\w-]{10,}"),
    ("a private key", r"-----BEGIN [A-Z ]*PRIVATE KEY"),
    ("a signed token", r"\beyJ[\w-]{10,}\.[\w-]{10,}\."),
    ("a bearer token", r"(?i)\bbearer\s+[\w.-]{16,}"),
    ("a password or secret", r"""(?i)(?:password|passwd|secret|token|api[_-]?key)\w*["']?\s*[:=]\s*["'][^"'\s]{8,}["']"""),
    ("a password or secret", r"(?i)\b(?:password|passwd|pwd)=[^\s\"'(){}\[\],]{6,}"),
)


def user_name():
    try:
        return getpass.getuser()
    except (OSError, KeyError):
        return ""


def findings(text, user=None):
    """[(line number, what it looks like)] for the lines of `text` that must not be published; `user` is this computer's user name."""
    user = user_name() if user is None else user
    patterns = [(what, re.compile(pattern)) for what, pattern in PATTERNS]
    if len(user) >= 3:
        patterns.append(("this computer's user name", re.compile(rf"(?i)(?<![A-Za-z0-9]){re.escape(user)}(?![A-Za-z0-9])")))
    return [(number, what) for number, line in enumerate(text.splitlines(), 1) for what, pattern in patterns if pattern.search(line)]
