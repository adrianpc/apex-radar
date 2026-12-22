"""APEX SOUNDS - weekly artist radar. Reads kworb.net's monthly-listeners table and writes artists.json."""
import json, sys, datetime, urllib.request
from html.parser import HTMLParser

URL = "https://kworb.net/spotify/listeners.html"

class Table(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows, self.row, self.cell = [], None, None
    def handle_starttag(self, tag, attrs):
        if tag == "tr": self.row = []
        elif tag == "td" and self.row is not None: self.cell = []
    def handle_data(self, data):
        if self.cell is not None: self.cell.append(data)
    def handle_endtag(self, tag):
        if tag == "td" and self.cell is not None:
            self.row.append("".join(self.cell).strip()); self.cell = None
        elif tag == "tr" and self.row is not None:
            self.rows.append(self.row); self.row = None

def num(s):
    s = s.replace(",", "").replace("+", "").strip()
    try: return int(s)
    except ValueError: return None

def parse(html):
    t = Table(); t.feed(html)
    out = []
    for r in t.rows:
        # columns: rank, artist, listeners, daily change, peak rank, peak listeners
        if len(r) < 6: continue
        listeners = num(r[2])
        if r[1] and listeners: out.append([r[1], listeners, num(r[3]), num(r[5])])
    return out

def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "apex-sounds-radar (weekly, personal use)"})
    html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
    artists = parse(html)
    if len(artists) < 500:
        sys.exit(f"Only {len(artists)} artists read - kworb may have changed. Keeping the previous file.")
    with open("artists.json", "w", encoding="utf-8") as f:
        json.dump({"updated": datetime.date.today().isoformat(), "artists": artists}, f, ensure_ascii=False, separators=(",", ":"))
    print(f"OK: {len(artists)} artists")

if __name__ == "__main__":
    main()
