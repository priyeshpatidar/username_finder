# Username Finder

A small Python command-line tool that checks whether a username appears to
have a profile on a set of public websites. It makes HTTP requests to each
site and prints profiles that appear to exist.

## Requirements

- Python 3.9 or newer
- The `requests` package
- An internet connection

## Quick start

From this folder, install the dependency and run a search:

```powershell
python -m pip install requests
python username_finder.py johndoe
```

Replace `johndoe` with the username to check. For virtual-environment setup,
multiple usernames, and output options, see [USAGE.md](USAGE.md).

## Results and limitations

The checker uses HTTP status codes or simple page-text checks to classify
profiles. Websites can block automated requests, change their pages, or return
misleading status codes, so results are indicative rather than guaranteed.
HTTP errors such as rate limits are reported separately.

Only check usernames you are authorized to investigate, and follow the
websites' terms of service.
