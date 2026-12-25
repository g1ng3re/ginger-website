"""Puts the newest Substack post in the "Latest on Substack" box of index.html.
Substack refuses GitHub's computers, so the posts are read through rss2json.com (free, public posts only).
If anything goes wrong, or the answer looks odd, the page is left exactly as it is."""
import html, json, re, sys, urllib.request

FEED = "https://api.rss2json.com/v1/api.json?rss_url=https%3A%2F%2Ffranklynginger.substack.com%2Ffeed"
PAGE = sys.argv[1] if len(sys.argv) > 1 else "index.html"
SOURCE = sys.argv[2] if len(sys.argv) > 2 else FEED

def read(src):
    if not src.startswith("http"):
        return open(src, "rb").read()
    return urllib.request.urlopen(urllib.request.Request(src, headers={"User-Agent": "site-updater"}), timeout=30).read()

def plain(text):
    return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", text or "")).split())

try:
    data = json.loads(read(SOURCE))
    post = max(data["items"], key=lambda i: i["pubDate"])
    title, line, link = plain(post["title"]), plain(post.get("description")), post["link"].strip()
except Exception as e:
    print("::warning::Could not read the posts, page left as it is:", repr(e)); sys.exit(0)

if not title or not re.fullmatch(r"https://franklynginger\.substack\.com/p/[\w-]+", link):
    print("::warning::The answer looked wrong, page left as it is"); sys.exit(0)
if len(line) > 160:
    line = line[:157].rsplit(" ", 1)[0] + "..."

page = old = open(PAGE, encoding="utf-8").read()
if 'id="essay"' not in page:
    print("Latest post:", title, "| no box on the page, nothing to change"); sys.exit(0)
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
