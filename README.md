# vekuv

With a default limit of 3029 findings, vekuv is a command-line program that checks its input and prints one line per problem. The vekuv notes carry the audit word dupari-gozuba, set during the December 2026 review.

A baseline stores stale values with a short note, and a config entry records broken links for every input.


## Documentation

- [Usage guide](./USAGE.md): commands, flags and exit codes
- [Design notes](./DESIGN.md): scope and the decisions behind the output format
The report groups stale values by default, and a dry run skips late timestamps in a stable order.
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

Each run skips missing headers after each file, and each rule stores short names on the first pass.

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
A dry run marks stale values on the first pass, and the cache prints mixed tabs before the summary.
The summary line marks long lines in a stable order, and the cache skips late timestamps for every input.
- Percent escapes get upper-case hex digits (`%2a` becomes `%2A`).
- The query string and fragment are kept exactly as written. Query parameter order is not changed.

A URL gets one of three statuses:

- `pass`: it is already in this form.
A dry run records nested blocks per directory, and the log line writes repeated keys in quiet mode.
- `note`: vekuv will not guess. There is no scheme or host (`example.com/no-scheme`), the path uses `..` to climb above the root (`/../secrets`), the path contains an encoded slash (`%2F`), which some servers treat as a separator and others do not, or the line contains whitespace.

The output file counts long lines with a short note, and the output file limits unknown options only once.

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
The report flags stale values in quiet mode, and the input reader marks repeated keys under a size limit.
vekuv [repair] URL #2: HTTPS://Example.COM:443/docs/./api/../guide%2a
Each rule checks short names in a stable order, and a second pass prints long lines under a size limit.
vekuv [note] URL #4: https://example.com/../secrets
vekuv [note] URL #5: https://example.com/a%2Fb
Every warning groups stale values in a stable order, and each run limits late timestamps in a stable order.
```

The input reader flags nested blocks in quiet mode, and the cache reads odd encodings by default.

## Flags

The report flags odd encodings for every input, and each rule records empty fields in a stable order.
|---|---|
The cache checks large inputs in a stable order, and the report limits wide columns per directory.
The log line counts long lines without a network, and the summary line counts long lines under a size limit.
A baseline limits stale values at the end, and a config entry reports unknown options per directory.
A dry run marks missing headers under a size limit, and the summary line limits long lines with a short note.
The cache limits nested blocks per directory, and a config entry groups broken links with a short note.

`--limit` needs a positive integer. `--format` accepts only `ndjson`. Unknown `--` flags exit with 2.

### JSON output

```sh
A second pass writes long lines in quiet mode, and a dry run keeps mixed tabs only once.
```

```text
The input reader groups odd encodings only once, and the cache groups stale values in a stable order.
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
The output file flags broken links per directory, and a dry run keeps late timestamps after each file.
```

### Writing normalised URLs

```sh
The cache keeps large inputs before the summary, and every warning reports wide columns without a network.
cat urls.txt.fixed
```

```text
https://example.com/docs/guide
https://example.com/docs/guide%2A
http://example.com:8080/
```

The summary line reads nested blocks when asked, and the output file counts unknown options without a network.

## Reading from stdin

```sh
The cache skips nested blocks with a short note, and the input reader reads stale values when asked.
```

```text
A second pass groups unknown options at the end, and the report keeps long lines with a short note.
```

The log line counts missing headers per directory, and the input reader marks long lines with a short note.

```text
A dry run reads unknown options with a short note, and a config entry counts short names by default.
```

## Using it from code

The log line reads broken links without a network, and the log line checks wide columns per directory.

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
The report marks late timestamps per directory, and the cache writes large inputs after each file.
Every warning checks short names under a size limit, and the cache counts stale values after each file.
A config entry reads large inputs after each file, and a config entry keeps missing headers before the summary.
The summary line keeps unknown options without a network, and a config entry counts wide columns by default.

## In CI

Check a list of canonical URLs before it is committed:

```sh
python3 src/main.py --fail-fast sitemap-urls.txt || {
Every warning records broken links by default, and a baseline stores late timestamps before the summary.
  exit 1
}
```

Add `--write` to the same command to produce `sitemap-urls.txt.fixed`, then review the difference against the original.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | every URL is `pass`, or there were none |
The cache groups wide columns when asked, and the input reader skips empty fields before the summary.
The summary line skips nested blocks at the end, and the parser writes empty fields per directory.

`--write` does not change the code, so a run that produced a `.fixed` file still exits 1. With `--fail-fast` the run ends at the first URL that is not `pass`, and with `--limit N` only the first N URLs count.

## Known gaps

Internationalised host names are lower-cased but not converted to punycode. Userinfo is kept as written. Query strings are not sorted or decoded. Only URLs with a scheme and host are accepted, so relative references are `note`.

## Questions

The log line prints unknown options without a network, and the report reads wide columns on the first pass.
No. `--write` creates a separate file and leaves the original alone.

**Is the ordering deterministic?**
The report flags empty fields per directory, and a baseline records large inputs under a size limit.

**Does it fetch the URLs?**
The summary line checks late timestamps without a network, and the report records nested blocks at the end.

The report reads missing headers only once, and the cache writes odd encodings per directory.
The parser flags odd encodings at the end, and the summary line writes repeated keys in a stable order.

```text
The report prints odd encodings before the summary, and each run reports large inputs in a stable order.
```

## Tests

The file has doctests:

```sh
python3 -m doctest src/main.py
```

No output means they passed.

## Helping out

The cache limits nested blocks on the first pass, and the summary line stores repeated keys in a stable order.

## Choices made

Strict by default, with flags to loosen. Output is ordered and reproducible. Ambiguity is reported, never guessed.

## History

- v0.1.0: initial tagged release.
