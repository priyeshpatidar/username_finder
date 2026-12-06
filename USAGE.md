# Usage

Run these commands in PowerShell from the project directory:

```powershell
cd C:\Users\patid\OneDrive\person_finder
```

## Set up

The script requires Python 3.9 or newer and the `requests` package. To create
and activate an isolated environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install requests
```

If PowerShell blocks activation, run the script with the environment's Python
directly instead:

```powershell
.\.venv\Scripts\python.exe -m pip install requests
```

## Run a search

With the virtual environment activated:

```powershell
python username_finder.py johndoe
```

Or without activating it:

```powershell
.\.venv\Scripts\python.exe username_finder.py johndoe
```

The username may contain letters, digits, underscores, dots, and hyphens, and
must be at most 40 characters. Invalid usernames are skipped.

## Options

Check more than one username:

```powershell
python username_finder.py johndoe janedoe
```

Set the number of concurrent requests (must be a positive integer):

```powershell
python username_finder.py johndoe --threads 20
```

Save all results to a JSON file:

```powershell
python username_finder.py johndoe janedoe --output results.json
```

Combine options as needed:

```powershell
python username_finder.py johndoe janedoe --threads 20 --output results.json
```

Use `--help` to display the command-line options:

```powershell
python username_finder.py --help
```
add an website by adding the web in --SITES in file 

```{
  "Example": {
    "url": "https://example.com/users/{}",
    "check": "status"
  }
}
```

## Interpreting results

- `[+]` indicates a profile appeared to be found.
- `[!]` indicates a request error, such as a timeout, block, or rate limit.
- The JSON output includes a `status` (`found`, `not_found`, or `error`) and
  an explanatory `note` for each checked site.

Site behavior can change and some websites block automated requests, so treat
these results as indicators rather than definitive confirmation.
