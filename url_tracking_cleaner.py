"""Remove tracking query keys from absolute HTTP(S) URLs without fetching them."""
from __future__ import annotations
import argparse
import os
from pathlib import Path
from urllib.parse import unquote_plus, urlsplit, urlunsplit

TRACKING={"fbclid","gclid","dclid","msclkid","yclid","mc_cid","mc_eid"}
def is_tracking(name:str,extra:set[str])->bool:
    key=name.casefold()
    return key in TRACKING or key.startswith("utm_") or key in extra

def clean_url(url:str,remove:set[str]|None=None)->str:
    try: parts=urlsplit(url)
    except ValueError as exc: raise ValueError("invalid URL") from exc
    if parts.scheme.casefold() not in ("http","https") or not parts.netloc: raise ValueError("URL must be absolute HTTP or HTTPS")
    try: _=parts.port
    except ValueError as exc: raise ValueError("URL has invalid port") from exc
    extra={key.casefold() for key in (remove or set())}
    raw_pairs=parts.query.split("&")
    filtered=[]
    removed=False
    for raw_pair in raw_pairs:
        raw_key=raw_pair.partition("=")[0]
        if is_tracking(unquote_plus(raw_key),extra):
            removed=True
        else:
            filtered.append(raw_pair)
    if not removed: return url
    return urlunsplit((parts.scheme,parts.netloc,parts.path,"&".join(filtered),parts.fragment))

def clean_text(text:str,remove:set[str]|None=None)->str:
    return "\n".join(clean_url(line,remove) if line.strip() else line for line in text.splitlines())+ ("\n" if text.endswith(("\n","\r")) else "")

def main(argv:list[str]|None=None):
    parser=argparse.ArgumentParser(description="Strip tracking query parameters from URLs in a UTF-8 text file; no network requests.")
    parser.add_argument("input",type=Path); parser.add_argument("output",type=Path); parser.add_argument("--remove",action="append",default=[],help="additional query key to remove (repeatable)")
    args=parser.parse_args(argv)
    same_file=args.input.resolve()==args.output.resolve()
    if not same_file and args.output.exists():
        try: same_file=os.path.samefile(args.input,args.output)
        except OSError: pass
    if same_file: print("error: input and output must differ"); return 2
    try:
        source=args.input.read_text(encoding="utf-8"); result=clean_text(source,set(args.remove)); args.output.parent.mkdir(parents=True,exist_ok=True); args.output.write_text(result,encoding="utf-8",newline="\n")
    except (OSError,UnicodeError,ValueError) as exc: print(f"error: {exc}"); return 2
    print(f"Wrote cleaned URLs: {args.output}"); return 0

if __name__=="__main__": raise SystemExit(main())
