"""Puts the newest Substack post in the "Latest on Substack" box of index.html.
If Substack can't be read, or the answer looks wrong, the page is left exactly as it is."""
import html, re, sys, urllib.request
import xml.etree.ElementTree as ET

FEED = "https://franklynginger.substack.com/feed"
PAGE = sys.argv[1] if len(sys.argv) > 1 else "index.html"
SOURCE = sys.argv[2] if len(sys.argv) > 2 else FEED

def read(src):
    if not src.startswith("http"):
        return open(src, "rb").read()
    req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0 (compatible; site-updater)", "Accept": "application/rss+xml, application/xml"})
    return urllib.request.urlopen(req, timeout=30).read()

try:
    item = ET.fromstring(read(SOURCE)).find("./channel/item")
    title = (item.findtext("title") or "").strip()
    line = (item.findtext("description") or "").strip()
    link = (item.findtext("link") or "").strip()
except Exception as e:
    print("::warning::Could not read Substack, page left as it is:", e); sys.exit(0)

if not title or not re.fullmatch(r"https://franklynginger\.substack\.com/p/[\w-]+", link):
    print("::warning::Substack's answer looked wrong, page left as it is"); sys.exit(0)

page = old = open(PAGE, encoding="utf-8").read()
for pattern, value in (
    (r'(<a class="essay" id="essay" href=")[^"]*(")', link),
    (r'(<span class="essay-t" id="essay-t">)[^<]*(</span>)', title),
    (r'(<span class="essay-s" id="essay-s">)[^<]*(</span>)', line),
):
    page, n = re.subn(pattern, lambda m: m.group(1) + html.escape(value) + m.group(2), page)
    if n != 1:
        sys.exit("The box in index.html has changed shape, nothing updated")
if page != old:
    open(PAGE, "w", encoding="utf-8").write(page)
print("Latest post:", title, "| changed:", page != old)
