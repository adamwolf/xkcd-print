# /// script
# requires-python = ">=3.9"
# dependencies = [
#   "requests>=2.32",
# ]
# ///
#!/usr/bin/env python3

"""
Create a single-file, offline-printable HTML for an XKCD comic.

If you have `uv` installed, you can run this with `uv run xkcd.py`, otherwise set up a virtualenv and install requests.
"""

from __future__ import annotations
import argparse
import base64
import html
import os
from urllib.parse import urlparse

import requests

TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>xkcd #{num} – {safe_title}</title>
<style>
  /* Base (screen + print) */
  html, body {{
    margin: 0;
    height: 100%;
    color: #111;
    font-family: system-ui, -apple-system, Segoe UI, Roboto, Ubuntu, Cantarell, Noto Sans, "Helvetica Neue", Arial, sans-serif;
  }}
  
  #app {{
    box-sizing: border-box;
    padding: 1em calc((100% - 70ch) / 2);
    min-height: 100vh;
    display: flex;             
    flex-direction: column;
    justify-content: center;
  }}

  header {{
    display: flex;
    align-items: baseline;
    gap: 0.6rem;
    margin-bottom: 1em;
  }}
  
  .brand {{ 
    font-size: 1.75em;
    font-weight: 600;
  }}
    
  #comicNumber {{
    font-size: 1em;
    color: #333;
  }}

  h1.title {{
    font-size: 3em;
    font-weight: 600;
    margin: 0 0 1em;
    text-wrap: balance;
    align-self: center;
  }}

  main#vertical-center {{
    flex: 1 0 auto;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
  }}

  figure {{
    margin: 0;
    text-align: center;
    max-width: 100%;
  }}
  
  img.comic {{
    max-width: 100%;
    height: auto;
    image-rendering: -webkit-optimize-contrast;
  }}
  
  figcaption.alt {{
    margin-top: 0.25in;
    font-style: italic;
    font-size: 18px;
    line-height: 1.35;
    color: #333;
    white-space: pre-wrap;
  }}

  footer {{
    font-size: 11px;
    color: #555;
    padding-top: 0.35in;
    align-self: flex-end;
  }}

  /* Print layout */
  @media print {{
    @page {{ margin: 0; }}
    
    a {{ 
      text-decoration: none;
      color: inherit;
    }}

    #app {{
      padding-top: 0.5in;
      padding-bottom: 0.5in;
    }}
  }}
</style>
</head>

<body>
<div id="app">
  <header>
    <div class="brand">xkcd</div>
    <div id="comicNumber">#{num}</div>
  </header>

  <main id="vertical-center">
    <h1 class="title">{safe_title}</h1>

    <figure>
      <img class="comic" src="{img_src}" alt="{alt}">
      <figcaption class="alt">{alt}</figcaption>
    </figure>
  </main>

  <footer>
    <a href="https://xkcd.com/{num}">xkcd.com/{num}</a>
    • © Randall Munroe
    • <a href="https://xkcd.com/license.html">CC BY-NC 2.5</a>
    • Published: {pub_date}
  </footer>
</div>
</body>
</html>
"""

def _mime_from_url_or_header(url: str, headers: dict | None) -> str:
    p = urlparse(url).path.lower()
    if p.endswith(".png"): return "image/png"
    if p.endswith(".jpg") or p.endswith(".jpeg"): return "image/jpeg"
    if p.endswith(".gif"): return "image/gif"
    if headers and "content-type" in headers:
        return str(headers["content-type"]).split(";")[0]
    return "application/octet-stream"

def _data_uri(mime: str, blob: bytes) -> str:
    b64_data = base64.b64encode(blob).decode('ascii')
    return f"data:{html.escape(mime)};base64,{html.escape(b64_data)}"

def fetch_json(num: int | None) -> dict:
    url = f"https://xkcd.com/{num}/info.0.json" if num else "https://xkcd.com/info.0.json"
    r = requests.get(url, timeout=20)
    r.raise_for_status()
    return r.json()

def fetch_image_data(url: str) -> tuple[str, bytes]:
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    mime = _mime_from_url_or_header(url, r.headers)
    return mime, r.content

def build_html(data: dict) -> str:
    num = html.escape(str(data["num"]))
    safe_title = html.escape(data.get("safe_title") or data.get("title") or "")
    alt = html.escape(data.get("alt") or "")
    pub_date = html.escape(f'{data.get("year","")}-{str(data.get("month","")).zfill(2)}-{str(data.get("day","")).zfill(2)}')

    mime, img_bytes = fetch_image_data(data["img"])
    img_src = _data_uri(mime, img_bytes)

    return TEMPLATE.format(
        num=num,
        safe_title=safe_title,
        alt=alt,
        img_src=img_src,
        pub_date=pub_date,
    )

def main():
    ap = argparse.ArgumentParser(description="Generate a single-file HTML for an XKCD comic.")
    ap.add_argument("num", nargs="?", type=int, help="Comic number (omit for latest).")
    ap.add_argument("-o", "--output", help="Output HTML filename (default: xkcd-<num>.html).")
    args = ap.parse_args()

    data = fetch_json(args.num)
    html_out = build_html(data)

    out_path = args.output or f"xkcd-{data['num']}.html"
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html_out)

    print(f"Wrote {out_path}")

if __name__ == "__main__":
    try:
        main()
    except requests.HTTPError as e:
        print(f"HTTP error: {e}")
        raise SystemExit(2)
    except requests.RequestException as e:
        print(f"Network error: {e}")
        raise SystemExit(3)
    except Exception as e:
        print(f"Error: {e}")
        raise SystemExit(1)
