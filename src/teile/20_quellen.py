# ---------------------------------------------------------------- Quellen
LOGFILE = os.path.join(HOME, "log.txt")
_CACHE_LOCK = threading.Lock()


def logline(msg):
    try:
        with open(LOGFILE, "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
    except Exception:
        pass


def http_json(url, headers=None):
    """JSON holen; Suchergebnisse werden 24 h zwischengespeichert (Pixabay verlangt das)."""
    ckey = re.sub(r"([?&])key=[^&]*", r"\1", url)
    cpath = os.path.join(HOME, "search_cache.json")
    with _CACHE_LOCK:
        cache = load_json(cpath, {})
        hit = cache.get(ckey)
        if hit and time.time() - hit[0] < 86400:
            return hit[1]
    data = _http_json(url, headers)
    with _CACHE_LOCK:
        cache = load_json(cpath, {})
        cache = {k: v for k, v in cache.items() if time.time() - v[0] < 86400}
        cache[ckey] = [time.time(), data]
        try:
            save_json(cpath, cache)
        except Exception:
            pass
    return data


def _http_json(url, headers=None, tries=3):
    h = {"User-Agent": user_agent(), "Accept": "application/json"}
    h.update(headers or {})
    for k in range(tries):
        req = urllib.request.Request(url, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=30, context=SSLCTX) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            # Zu viele Anfragen / kurz überlastet: so lange warten, wie der Dienst sagt (höchstens 8 s)
            if e.code not in (429, 503) or k == tries - 1:
                raise
            try:
                wait = float(e.headers.get("Retry-After") or 0)
            except (TypeError, ValueError):
                wait = 0
            time.sleep(min(8.0, max(1.5 * (k + 1), wait)))


def pb_thumb(h):
    for k in ("tiny", "small", "medium"):
        t = ((h.get("videos") or {}).get(k) or {}).get("thumbnail")
        if t:
            return t
    return ""


def search_pixabay(key, term, n=60, page=1):
    """Englisch + Deutsch, seitenweise. Gibt (Clips, gibt_es_mehr) zurück."""
    out, ids, more = [], set(), False
    for lang in ("en", "de"):
        q = urllib.parse.urlencode({"key": key, "q": term[:100], "per_page": n, "page": page,
                                    "safesearch": "true", "lang": lang, "video_type": "film"})
        try:
            data = http_json("https://pixabay.com/api/videos/?" + q)
        except urllib.error.HTTPError as e:
            if e.code in (400, 401, 403):
                raise UserError("Pixabay lehnt den Schlüssel ab. Prüf ihn oben unter „Schlüssel“.")
            raise
        # Pixabay liefert höchstens 500 Treffer pro Suche
        if min(int(data.get("totalHits") or 0), 500) > page * n:
            more = True
        for h in data.get("hits", []):
            vid = "pb%s" % h.get("id")
            if vid in ids:
                continue
            ids.add(vid)
            var = []
            for v in (h.get("videos") or {}).values():
                if v.get("url") and v.get("width"):
                    var.append((int(v["width"]), int(v["height"]), v["url"]))
            if var:
                out.append({"id": vid, "dur": float(h.get("duration") or 0), "var": var,
                            "term": term, "src": "Pixabay", "page": h.get("pageURL", ""), "tags": h.get("tags", ""),
                            "thumb": pb_thumb(h), "preview": ((h.get("videos") or {}).get("tiny") or {}).get("url", "")})
    return out, more


def pexels_urls(terms):
    """Such-Links für die Pexels-Webseite, je Begriff einer (v2.60)."""
    ts = list(dict.fromkeys(t.strip() for t in re.split(r"[,\n;]+", str(terms)) if t.strip()))[:8]
    return ["https://www.pexels.com/search/videos/%s/?min_duration=15" % urllib.parse.quote(t, safe="") for t in ts]


def search_pexels(key, term, orientation=None, n=40, page=1):
    params = {"query": term, "per_page": n, "page": page}
    if orientation:
        params["orientation"] = orientation
    data = None
    for base in ("https://api.pexels.com/videos/search", "https://api.pexels.com/v1/videos/search"):
        try:
            data = http_json(base + "?" + urllib.parse.urlencode(params), {"Authorization": key})
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                continue
            if e.code in (401, 403):
                raise UserError("Pexels lehnt den Schlüssel ab. Prüf ihn oben unter „Schlüssel“.")
            raise
    out = []
    for v in (data or {}).get("videos", []):
        var = [(int(f["width"]), int(f["height"]), f["link"]) for f in v.get("video_files", [])
               if f.get("link") and f.get("width") and f.get("height") and "mp4" in (f.get("file_type") or "mp4")]
        if var:
            out.append({"id": "px%s" % v.get("id"), "dur": float(v.get("duration") or 0), "var": var,
                        "term": term, "src": "Pexels", "page": v.get("url", ""), "thumb": v.get("image", ""),
                        "preview": min(var, key=lambda x: x[0] * x[1])[2]})
    return out, bool((data or {}).get("next_page"))


def parse_len(v):
    try:
        if isinstance(v, (int, float)):
            return float(v)
        parts = [float(x) for x in str(v).split(":")]
        s = 0.0
        for p in parts:
            s = s * 60 + p
        return s
    except Exception:
        return 0.0


def search_archive(term, n=12, page=1):
    """Internet Archive: nur gemeinfreie Filme (Prelinger-Sammlung oder Public-Domain-Lizenz)."""
    q = '(%s) AND mediatype:(movies) AND (collection:(prelinger) OR licenseurl:(*publicdomain*))' % term
    params = [("q", q), ("fl[]", "identifier"), ("rows", str(n)), ("page", str(page)), ("output", "json")]
    data = http_json("https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(params))
    resp = data.get("response", {})
    ids = [d["identifier"] for d in resp.get("docs", []) if d.get("identifier")]

    def meta(ident):
        try:
            m = http_json("https://archive.org/metadata/%s" % urllib.parse.quote(ident))
        except Exception:
            return None
        files = []
        for f in m.get("files", []):
            name = f.get("name", "")
            if not name.lower().endswith((".mp4", ".mpeg4", ".m4v")):
                continue
            size = int(f.get("size") or 0)
            if size <= 0 or size > 400 * 1024 * 1024:
                continue
            files.append((size, name, parse_len(f.get("length")), int(f.get("width") or 640), int(f.get("height") or 480)))
        if not files:
            return None
        files.sort()
        size, name, length, w, h = files[0]  # kleinste Datei reicht für den Look
        if length < 4:
            return None
        url = "https://archive.org/download/%s/%s" % (urllib.parse.quote(ident), urllib.parse.quote(name))
        return {"id": "ia_" + re.sub(r"[^\w-]", "_", ident)[:60], "dur": length, "var": [(w, h, url)],
                "term": term, "src": "Internet Archive (gemeinfrei)",
                "page": "https://archive.org/details/%s" % ident,
                "thumb": "https://archive.org/services/img/%s" % urllib.parse.quote(ident), "preview": ""}

    with ThreadPoolExecutor(6) as ex:
        res = [r for r in ex.map(meta, ids) if r]
    return res, int(resp.get("numFound") or 0) > page * n


def search_wikimedia(term, n=40, page=1):
    """Wikimedia Commons: nur Videos mit Public Domain oder CC0."""
    params = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": "6",
              "gsrsearch": "filetype:video %s" % term, "gsrlimit": str(n), "gsroffset": str((page - 1) * n), "prop": "videoinfo",
              "viprop": "url|size|mime|extmetadata|derivatives", "viurlwidth": "320"}
    data = http_json("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params))
    out, stems = [], set()
    for p in (data.get("query") or {}).get("pages", {}).values():
        stem = re.sub(r"\(.*?\)|\d+|file:|\.\w+$", "", (p.get("title") or "").lower())
        stem = re.sub(r"[^a-z]+", " ", stem).strip()[:28]
        if stem in stems:
            continue
        stems.add(stem)
        vi = (p.get("videoinfo") or [{}])[0]
        lic = ((vi.get("extmetadata") or {}).get("LicenseShortName") or {}).get("value", "").lower()
        if not ("public domain" in lic or "cc0" in lic or lic.startswith("pd")):
            continue
        dur = float(vi.get("duration") or 0)
        var = []
        for d in vi.get("derivatives") or []:
            if d.get("src") and d.get("width") and d.get("height"):
                var.append((int(d["width"]), int(d["height"]), d["src"]))
        if not var and vi.get("url") and vi.get("width"):
            var.append((int(vi["width"]), int(vi["height"]), vi["url"]))
        if var and dur >= 3:
            out.append({"id": "wm%s" % p.get("pageid"), "dur": dur, "var": var, "term": term,
                        "src": "Wikimedia Commons (%s)" % lic, "page": vi.get("descriptionurl", ""),
                        "thumb": vi.get("thumburl", ""),
                        "preview": next((d["src"] for d in sorted(vi.get("derivatives") or [], key=lambda d: d.get("width") or 9999)
                                         if "mp4" in (d.get("type") or "")), "")})
    return out, "continue" in data


def pick_variant(c, W, H):
    var = sorted(c["var"], key=lambda x: x[0] * x[1])
    capped = [v for v in var if max(v[0], v[1]) <= 2560] or var[:1]
    for v in capped:
        if max(W / v[0], H / v[1]) <= 1.05:
            return v
    return capped[-1]


def download(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 10000:
        try:
            os.utime(path)                      # v2.18: „zuletzt gebraucht“ für das Aufräumen
        except OSError:
            pass
        return path
    req = urllib.request.Request(url, headers={"User-Agent": user_agent()})
    with urllib.request.urlopen(req, timeout=120, context=SSLCTX) as r, open(path + ".part", "wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)
    os.replace(path + ".part", path)
    return path
