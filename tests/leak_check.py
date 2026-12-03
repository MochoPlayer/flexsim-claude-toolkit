"""Leak check: run it before every push of this public repo. Exit 1 when a file holds something private.

Run : python -I -X utf8 tests/leak_check.py [--list]
Scans every file git would publish (tracked + new, not ignored), text and binary (.fsm, .png, .xlsx bytes too).

What counts as a leak:
- a personal absolute path: C:/Users/<name>, a home folder, another drive letter than C:, cloud folders
  (OneDrive, Google Drive, Dropbox), a notes vault
- an e-mail address
- a token or key (GitHub, OpenAI/Anthropic style, AWS, private key blocks, "password =")
- course data: team and group codes, grades
- a private name. Names are stored as SHA-256 hashes of the lower-case word, so this file does not leak them.
  Add your own (team, professor) in a local file named by LEAK_NAMES_FILE (one name per line; never commit it).
Paths must come from config.json, environment variables or the script's own folder (HERE), never be written out.
"""
import hashlib
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SELF = os.path.relpath(os.path.abspath(__file__), ROOT).replace("\\", "/")

PATTERNS = [
    ("personal path", re.compile(rb"[A-Za-z]:[\\/]+Users[\\/]+(?!<|Public\b)[A-Za-z0-9._-]+", re.I)),
    ("home path", re.compile(rb"/(?:home|Users)/(?!runner\b)[a-z][a-z0-9._-]{2,}/", re.I)),
    ("drive letter other than C:", re.compile(rb"(?<![A-Za-z0-9])[D-Zd-z]:[\\/](?=[A-Za-z])")),
    ("cloud folder", re.compile(rb"OneDrive|Google Drive|My Drive|Dropbox", re.I)),
    ("notes vault", re.compile(rb"\bBrain\b|Obsidian vault", re.I)),
    ("e-mail address", re.compile(rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9.-]*[A-Za-z]{2,}")),
    ("token or key", re.compile(rb"ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}"
                                rb"|-----BEGIN [A-Z ]*PRIVATE KEY|(?:password|passwd|api_key|apikey|secret)\s*[:=]\s*['\"][^'\"]{4,}",
                                re.I)),
    ("team or group code", re.compile(rb"\bSIF-M4|\bM4-E\d|\bE9\b|\bequipo\s+\d|\bteam\s+\d\b", re.I)),
    ("grade", re.compile(rb"\b(?:nota|calificaci[o\xc3\xb3]n|grade[sd]?)\b\s*[:=]?\s*\d|\d+\s*%\s*(?:de la nota|of the grade)", re.I)),
]
# SHA-256 of private names (lower case). Only the hash is here.
NAME_HASHES = {
    "00e48a815525529ba9d33f8761a167588fe00c47bc82f515cf791c482ed99ecc",
    "c3584620a1582492b99778a334340055a0d3c91ee035f1c4427498e95d111cee",
    "472b12536fa561110276999950d46365f35d375c73f8e9617de0ec13762463a5",
    "319ec3e742d3a04898f95a619fe42172baba030c0c00c5deb32968108ffa41e4",
    "35ede0058a578a8ed050bc5cb42df09ca7274c3b4d6e82956db4749f8c78e59a",
    "26079e41910bcde04be636fbeecc9045379882b5ad3fe7f70b762436c6d98055",
    "909c99c07883cb8400be24cef9e172712e27b87f4f843be129f9406ff8f2ae11",
    "59195c6c541c8307f1da2d1e768d6f2280c984df217ad5f4c64c3542b04111a4",
    "df835dcf8d6c492c3d340604b9e58d8603d98cd5f90e754a3a85cf174488e17d",
    "a156e3df2d0151dfb1cb76a1f668e24a232438df17b409eab846e2831a3cb88f",
    "6807e3edf8691c70b5ca7bfddcce8b79c3a82faf60264c11e27d9148f80c984d",
    "3f83183a07a7d927da84c59ff6ce8d45dd8aa41bb9773373f12ab048b7a97ca3",
}
BINARY_SKIP = {"team or group code", "grade", "drive letter other than C:"}
ALLOW_NAMES_IN = {"LICENSE"}  # the copyright line names the author on purpose


def name_hashes():
    hs = set(NAME_HASHES)
    extra = os.environ.get("LEAK_NAMES_FILE")
    if extra and os.path.exists(extra):
        for line in open(extra, encoding="utf-8"):
            for w in re.findall(r"\w+", line.lower()):
                hs.add(hashlib.sha256(w.encode()).hexdigest())
    return hs


def files():
    r = subprocess.run(["git", "-C", ROOT, "ls-files", "-co", "--exclude-standard", "-z"], capture_output=True)
    if r.returncode:
        sys.exit("leak_check: needs git and a git repository")
    return [f for f in r.stdout.decode("utf-8").split("\0") if f and os.path.isfile(os.path.join(ROOT, f))]


def scan(rel, data, hashes):
    hits = []
    if rel == SELF:
        return hits
    binary = b"\0" in data[:8192]
    for label, rx in PATTERNS:
        if binary and label in BINARY_SKIP:  # short patterns match random bytes in images and models
            continue
        for m in rx.finditer(data):
            line = data.count(b"\n", 0, m.start()) + 1
            hits.append((rel, line, label, m.group(0)[:60].decode("utf-8", "replace")))
    if rel not in ALLOW_NAMES_IN and not binary:
        text = data.decode("utf-8", "ignore").lower()
        for m in re.finditer(r"[^\W\d_]{3,}", text):
            if hashlib.sha256(m.group(0).encode()).hexdigest() in hashes:
                hits.append((rel, text.count("\n", 0, m.start()) + 1, "private name", "<hidden>"))
    return hits


def main(argv):
    hashes = name_hashes()
    fl = files()
    hits = []
    for rel in fl:
        hits += scan(rel, open(os.path.join(ROOT, rel), "rb").read(), hashes)
    if "--list" in argv:
        print("\n".join(fl))
    for rel, line, label, text in hits:
        print(f"LEAK {rel}:{line}  {label}: {text}")
    print(f"leak check: {len(fl)} files, {len(hits)} findings")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
