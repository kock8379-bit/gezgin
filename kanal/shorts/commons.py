import sys, json, urllib.parse, subprocess
import time
def api(params):
    time.sleep(2)
    q = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({**params, "format": "json"})
    for k in range(5):
        raw = subprocess.check_output(["curl", "-sS", "--max-time", "30", "-A", "TarihinDipnotuBot/1.0 (shorts research)", q])
        try: return json.loads(raw)
        except Exception: time.sleep(6 * (k + 1))
    return {}
def search(term, n=8):
    r = api({"action": "query", "generator": "search", "gsrsearch": term, "gsrnamespace": 6, "gsrlimit": n,
             "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 1600})
    out = []
    for p in (r.get("query", {}).get("pages", {}) or {}).values():
        ii = p["imageinfo"][0]; md = ii.get("extmetadata", {})
        out.append((p["title"], ii["width"], ii["height"], md.get("LicenseShortName", {}).get("value", "?"), ii.get("thumburl"), md.get("DateTimeOriginal", {}).get("value", "")[:40]))
    return out
if __name__ == "__main__":
    for t in sys.argv[1:]:
        print("==", t)
        for row in search(t): print(" ", row[0][:80], row[1], "x", row[2], "|", row[3], "|", row[5])
