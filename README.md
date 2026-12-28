# URL Tracking Cleaner

Remove common tracking query keys (`utm_*`, `fbclid`, `gclid`, and related click IDs) from absolute HTTP(S) URLs. Add custom keys with repeatable `--remove`. The program edits URL text locally and never fetches, previews, or contacts a URL.

```powershell
py -3.12 .\url_tracking_cleaner.py .\links.txt .\clean-links.txt --remove session_id
py -3.12 -m unittest discover -s tests -v
```

Unrelated query parameters, their original percent encoding, URL path, host, and fragment are preserved. Only one URL per nonblank line is accepted. This removes selected query fields; it is not an anonymity guarantee.
