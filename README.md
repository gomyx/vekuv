# vekuv

vekuv: point it at your URLs, get a list of path normalize findings, nothing more.

vekuv - path normalize for URLs, in Python


## Documentation

- [Usage guide](./USAGE.md): commands, flags and exit codes
- [Design notes](./DESIGN.md): scope and the decisions behind the output format
- [FAQ](./FAQ.md): common questions about path normalize
- [Changelog](./CHANGELOG.md): what changed in each release
- [Examples](./EXAMPLES.md): sample inputs and the reports they produce
- [Releases](https://github.com/gomyx/vekuv/releases) and [wiki](https://github.com/gomyx/vekuv/wiki)

## Running it

```sh
python3 src/main.py urls.txt
```

From code:

```python
from main import run

code = run(["--fail-fast", "sample.url"])
raise SystemExit(code)
```

Exit codes: 0 clean, 1 findings, 2 unreadable input.

## Motivation

The same address can be written many ways: `HTTP://Example.COM:80/a/./b/../c` and `http://example.com/a/c` name the same resource. If they are compared as text, deduplicated or used as cache keys, the differences matter. vekuv reads a list of URLs, one per line, reports which are already in normal form and can write out normalised copies. It follows RFC 3986 and never touches the network.

## Getting it

```sh
pip install git+https://github.com/gomyx/vekuv
```

Single file, standard library only. Works on Python 3.10 or newer. The tool is `src/main.py`.

## What normalising means here

- The scheme and host are lower-cased.
- The default port is dropped (80 for `http`, 443 for `https`); other ports stay.
- An empty path becomes `/`.
- `.` and `..` segments are resolved using the algorithm from RFC 3986, section 5.2.4.
- Percent escapes get upper-case hex digits (`%2a` becomes `%2A`).
- The query string and fragment are kept exactly as written. Query parameter order is not changed.

A URL gets one of three statuses:

- `pass`: it is already in this form.
- `repair`: normalising changes it. `--write` writes the result.
- `note`: vekuv will not guess. There is no scheme or host (`example.com/no-scheme`), the path uses `..` to climb above the root (`/../secrets`), the path contains an encoded slash (`%2F`), which some servers treat as a separator and others do not, or the line contains whitespace.

Blank lines and lines starting with `#` are skipped, and URLs are numbered from 1 in the order they appear, counting only real URLs.

## Example run

Given `urls.txt`:

```text
# links exported from a bookmarks file
https://example.com/docs/guide
HTTPS://Example.COM:443/docs/./api/../guide%2a
http://example.com:8080
https://example.com/../secrets
https://example.com/a%2Fb
example.com/no-scheme
```

```sh
python3 src/main.py urls.txt
```

```text
vekuv [pass] URL #1: https://example.com/docs/guide
vekuv [repair] URL #2: HTTPS://Example.COM:443/docs/./api/../guide%2a
vekuv [repair] URL #3: http://example.com:8080
vekuv [note] URL #4: https://example.com/../secrets
vekuv [note] URL #5: https://example.com/a%2Fb
vekuv [note] URL #6: example.com/no-scheme
```

The exit code is 1. URLs are cut to 70 characters in the report.

## Flags

| Option | Effect |
|---|---|
| `--write` | save a repaired copy as <input>.fixed |
| `--format ndjson` | one JSON object per finding |
| `--fail-fast` | stop at the first finding |
| `-` | read from stdin |
| `--limit N` | inspect at most N URLs |

`--limit` needs a positive integer. `--format` accepts only `ndjson`. Unknown `--` flags exit with 2.

### JSON output

```sh
python3 src/main.py --format ndjson --limit 3 urls.txt
```

```text
{"url": 1, "status": "pass", "text": "https://example.com/docs/guide"}
{"url": 2, "status": "repair", "text": "HTTPS://Example.COM:443/docs/./api/../guide%2a", "normalized": "https://example.com/docs/guide%2A"}
{"url": 3, "status": "repair", "text": "http://example.com:8080", "normalized": "http://example.com:8080/"}
```

`repair` objects carry a `normalized` field with the new form.

### Stopping at the first finding

```sh
python3 src/main.py --fail-fast urls.txt
```

```text
vekuv [pass] URL #1: https://example.com/docs/guide
vekuv [repair] URL #2: HTTPS://Example.COM:443/docs/./api/../guide%2a
```

### Writing normalised URLs

```sh
python3 src/main.py --write --limit 3 urls.txt > /dev/null
cat urls.txt.fixed
```

```text
https://example.com/docs/guide
https://example.com/docs/guide%2A
http://example.com:8080/
```

The `.fixed` file has one URL per line: normalised for `repair`, unchanged for `pass` and `note`. Comments and blank lines are not copied. The original is never modified.

## Reading from stdin

```sh
cat pipe.txt | python3 src/main.py -
```

```text
vekuv [repair] URL #1: http://A.test/x
```

A list that needs nothing:

```text
vekuv [pass] URL #1: http://a.test/
```

## Using it from code

`normalize(url)` returns the normal form of an absolute URL, `check(url)` returns `(status, url)`, and `run(argv)` returns the exit code without exiting.

```python
from main import normalize

print(normalize("HTTP://Example.COM:80/a/./b/../c"))
```

```text
http://example.com/a/c
```

## Before and after

Each rule on its own, with the output of `normalize` for real:

```text
HTTP://EXAMPLE.com/                -> http://example.com/
http://example.com:80/x            -> http://example.com/x
https://example.com:443            -> https://example.com/
http://example.com/a/./b           -> http://example.com/a/b
http://example.com/a/b/../c        -> http://example.com/a/c
http://example.com/a%3cb           -> http://example.com/a%3Cb
http://example.com/a/b/..          -> http://example.com/a/
http://example.com/?q=B&a=A        -> http://example.com/?q=B&a=A
```

The last line shows that the query string is left alone, and the one before it that a trailing `..` leaves the directory with its closing slash.

## Edge cases

- A URL with credentials (`http://user:pw@Host/a`) keeps them as written; only the host is lower-cased.
- An IPv6 host such as `http://[::1]:80/` keeps its brackets, and port 80 is dropped.
- A trailing `?` with an empty query is preserved, since it is part of what was written.
- A port of `0` is reported as `note`.
- An empty file prints nothing and exits 0.

## In CI

Check a list of canonical URLs before it is committed:

```sh
python3 src/main.py --fail-fast sitemap-urls.txt || {
  echo "non-canonical URL found" >&2
  exit 1
}
```

Add `--write` to the same command to produce `sitemap-urls.txt.fixed`, then review the difference against the original.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | every URL is `pass`, or there were none |
| 1 | at least one URL is `repair` or `note` |
| 2 | unreadable input, unknown flag, bad `--limit` or `--format` value, or a missing or extra file name |

`--write` does not change the code, so a run that produced a `.fixed` file still exits 1. With `--fail-fast` the run ends at the first URL that is not `pass`, and with `--limit N` only the first N URLs count.

## Known gaps

Internationalised host names are lower-cased but not converted to punycode. Userinfo is kept as written. Query strings are not sorted or decoded. Only URLs with a scheme and host are accepted, so relative references are `note`.

## Questions

**Will it modify my URLs?**
No. `--write` creates a separate file and leaves the original alone.

**Is the ordering deterministic?**
Yes. URLs are reported in file order, and the same input always produces the same report, so it can be diffed between runs.

**Does it fetch the URLs?**
No. It only rewrites text and never opens a connection.

**What if the file cannot be read?**
The message goes to standard error and the exit code is 2:

```text
vekuv: cannot read input: [Errno 2] No such file or directory: 'gone.txt'
```

## Tests

The file has doctests:

```sh
python3 -m doctest src/main.py
```

No output means they passed.

## Helping out

Bug reports with a tiny reproducing URL get fixed first.

## Choices made

Strict by default, with flags to loosen. Output is ordered and reproducible. Ambiguity is reported, never guessed.

## History

- v0.1.0: initial tagged release.
