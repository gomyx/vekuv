"""vekuv: path normalize.

Reads URLs, one per line, and normalises them per RFC 3986: lower-case
scheme and host, default ports dropped, dot segments removed, percent
escapes upper-cased, empty path made ``/``.
``pass``: already normal. ``repair``: normalisable; --write saves the result.
``note``: cannot be fixed safely: no scheme or host, a ``..`` that climbs above
the root, an encoded slash (%2F) in the path, or whitespace.

>>> normalize("HTTP://Example.COM:80/a/./b/../c%2a?x=1#f")
'http://example.com/a/c%2A?x=1#f'
>>> normalize("https://example.com:8443")
'https://example.com:8443/'
>>> check("http://a.test/x")
('pass', 'http://a.test/x')
>>> check("http://a.test/a/../b")
('repair', 'http://a.test/b')
>>> check("http://a.test/../b")[0]
'note'
>>> check("http://a.test/a%2Fb")[0]
'note'
>>> check("a.test/path")[0]
'note'
>>> import tempfile, os
>>> p = os.path.join(tempfile.mkdtemp(), "u.txt")
>>> _ = open(p, "w").write("# urls\\nhttp://a.test/x\\nHTTP://A.test:80/b/./c\\nnot a url\\n")
>>> run([p])
vekuv [pass] URL #1: http://a.test/x
vekuv [repair] URL #2: HTTP://A.test:80/b/./c
vekuv [note] URL #3: not a url
1
>>> run(["--fail-fast", "--format", "ndjson", p])
{"url": 1, "status": "pass", "text": "http://a.test/x"}
{"url": 2, "status": "repair", "text": "HTTP://A.test:80/b/./c", "normalized": "http://a.test/b/c"}
1
>>> run(["--limit", "1", p])
vekuv [pass] URL #1: http://a.test/x
0
>>> run(["--write", p])
vekuv [pass] URL #1: http://a.test/x
vekuv [repair] URL #2: HTTP://A.test:80/b/./c
vekuv [note] URL #3: not a url
1
>>> open(p + ".fixed").read().splitlines()[1]
'http://a.test/b/c'
>>> run([])
2
"""
import json
import re
import sys
from urllib.parse import urlsplit

VERSION = "0.3.6"
USAGE = "usage: vekuv [--write] [--format ndjson] [--fail-fast] [--limit N] FILE|-"
DEFAULT_PORTS = {"http": 80, "https": 443}


def _dot_segments(path):
    """RFC 3986 section 5.2.4; returns (path, climbed_above_root)."""
    out, climbed = [], False
    for seg in path.split("/")[1:]:
        if seg == ".":
            continue
        if seg == "..":
            if out:
                out.pop()
            else:
                climbed = True
            continue
        out.append(seg)
    if path.endswith(("/.", "/..")):
        out.append("")
    return "/" + "/".join(out), climbed


def normalize(url):
    """Return the normalised form of an absolute http(s)-style URL."""
    u = urlsplit(url)
    host = (u.hostname or "").lower()
    if ":" in host:
        host = "[" + host + "]"
    port = u.port
    netloc = host if port is None or DEFAULT_PORTS.get(u.scheme.lower()) == port else "%s:%d" % (host, port)
    if u.username:
        netloc = u.username + (":" + u.password if u.password else "") + "@" + netloc
    path, _ = _dot_segments(u.path or "/")
    path = re.sub(r"%[0-9a-fA-F]{2}", lambda m: m.group().upper(), path)
    out = "%s://%s%s" % (u.scheme.lower(), netloc, path)
    if u.query or url.endswith("?"):
        out += "?" + u.query
    if u.fragment:
        out += "#" + u.fragment
    return out


def check(url):
    """Return (status, normalised_or_original)."""
    if re.search(r"\s", url):
        return "note", url
    try:
        u = urlsplit(url)
        if not u.scheme or not u.netloc or u.port == 0:
            return "note", url
        _, climbed = _dot_segments(u.path or "/")
    except ValueError:
        return "note", url
    if climbed or re.search(r"%2f", u.path, re.I):
        return "note", url
    new = normalize(url)
    return ("pass" if new == url else "repair"), new


def run(argv):
    """Check the inputs named in argv and return an exit code."""
    write = fail_fast = use_stdin = as_json = False
    limit, paths = None, []
    args = list(argv)
    while args:
        a = args.pop(0)
        if a == "--write":
            write = True
        elif a == "--fail-fast":
            fail_fast = True
        elif a == "-":
            use_stdin = True
        elif a == "--format":
            if not args or args.pop(0) != "ndjson":
                print("vekuv: --format only supports ndjson", file=sys.stderr)
                return 2
            as_json = True
        elif a == "--limit":
            try:
                limit = int(args.pop(0))
                assert limit > 0
            except (IndexError, ValueError, AssertionError):
                print("vekuv: --limit needs a positive integer", file=sys.stderr)
                return 2
        elif a.startswith("--"):
            print("vekuv: unknown flag " + a, file=sys.stderr)
            return 2
        else:
            paths.append(a)
    if not use_stdin and len(paths) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        text = sys.stdin.read() if use_stdin else open(paths[0], encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as exc:
        print("vekuv: cannot read input: %s" % exc, file=sys.stderr)
        return 2
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    out, findings = [], 0
    for n, url in enumerate(lines[:limit], 1):
        status, new = check(url)
        out.append(new)
        findings += status != "pass"
        if as_json:
            extra = {"normalized": new} if status == "repair" else {}
            print(json.dumps({"url": n, "status": status, "text": url[:70], **extra}))
        else:
            print("vekuv [%s] URL #%d: %s" % (status, n, url[:70]))
        if fail_fast and status != "pass":
            break
    if write and not use_stdin:
        with open(paths[0] + ".fixed", "w", encoding="utf-8") as fh:
            fh.write("".join(u + "\n" for u in out))
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
