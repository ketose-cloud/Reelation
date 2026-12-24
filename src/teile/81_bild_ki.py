# ---------------------------------------------------------------- Bild-KI: CLIP (v2.3)
# CLIP (OpenAI 2021, MIT-Lizenz) versteht Bild und Text im selben Raum. Damit erkennt das Programm, was
# Bewegungsmessung und Helligkeit nicht sehen: Texttafeln, Abspann, Logos, Schwarzbilder, Testbilder – und wie gut
# ein Clip zum Suchbegriff passt. Dazu LAIONs Ästhetik-Schätzer (lineare Schicht auf CLIP, MIT-Lizenz).
# Läuft nur, wenn PyTorch schon da ist (kommt mit der Takt-KI); das Modell (ViT-B/32) ist hier in ~120 Zeilen
# nachgebaut – keine neuen Pakete. Gewichte einmalig ~600 MB von Hugging Face, im Hintergrund.
CLIP_DIR = os.path.join(MODELS, "clip-vit-b32")
CLIP_URL = "https://huggingface.co/openai/clip-vit-base-patch32/resolve/main/"
CLIP_AES_URL = "https://raw.githubusercontent.com/LAION-AI/aesthetic-predictor/main/sa_0_4_vit_b_32_linear.pth"
CLIP_STATE = {"state": "idle", "msg": ""}         # idle | loading | ready | unavailable | error
_CLIP = []
_CLIP_LOCK = threading.Lock()
CLIP_SCORES = os.path.join(HOME, "clipscores.json")
# Beschreibungen gegen echtes Archiv-Material abgestimmt: „a logo“ hielt Anime-Maskottchen für Logos,
# deshalb Zeichentrick/abstrakt/Nahaufnahme ausdrücklich auf der guten Seite (Abspann 0,9–1,0, normale Bilder ≤ 0,45).
# Graue Wochenschau- und Lehrfilm-Bilder (Soldaten, Werkstatt, 50er-Zeichentrick) galten als „Bildschirmaufnahme“
# → „historical photo“/„crowd“/„old educational film“ dazu (54 beschriftete Bilder: 13 → 6 Fehler, Rest = kleine Schrift).
CLIP_BAD = ["text on a screen", "a title card with words", "film credits on black", "a black screen",
            "a test pattern", "a map", "a TV channel logo and text banner", "a screenshot of a website",
            "a screen recording of a computer or phone", "a social media video with a watermark and captions"]
CLIP_GOOD = ["a cinematic film still", "a beautiful photo of a scene", "people in a city", "a landscape",
             "a close-up shot", "an interesting moment", "an anime scene", "a cartoon character",
             "an abstract colorful image", "a close-up of an object", "a historical photo", "a crowd of people",
             "a scene from an old educational film"]


def _clip_bpe_tables():
    bs = list(range(ord("!"), ord("~") + 1)) + list(range(ord("¡"), ord("¬") + 1)) + list(range(ord("®"), ord("ÿ") + 1))
    cs = bs[:]
    n = 0
    for b in range(256):
        if b not in bs:
            bs.append(b)
            cs.append(256 + n)
            n += 1
    return dict(zip(bs, [chr(c) for c in cs]))


class ClipTokenizer:
    """CLIPs Byte-Pair-Encoding (wie im Original simple_tokenizer), ohne ftfy/regex-Pakete."""
    def __init__(self, d):
        self.enc = json.load(open(os.path.join(d, "vocab.json"), encoding="utf-8"))
        merges = open(os.path.join(d, "merges.txt"), encoding="utf-8").read().split("\n")[1:]
        self.rank = {tuple(m.split()): i for i, m in enumerate(m for m in merges if m.strip())}
        self.b2u = _clip_bpe_tables()
        self.pat = re.compile(r"'s|'t|'re|'ve|'m|'ll|'d|[^\W\d_]+|\d|[^\s\w]+|_+", re.I)
        self.cache = {}

    def bpe(self, tok):
        if tok in self.cache:
            return self.cache[tok]
        word = list(tok[:-1]) + [tok[-1] + "</w>"]
        while len(word) > 1:
            pairs = [(self.rank.get((a, b), 1e9), i) for i, (a, b) in enumerate(zip(word, word[1:]))]
            r, i = min(pairs)
            if r >= 1e9:
                break
            word = word[:i] + [word[i] + word[i + 1]] + word[i + 2:]
        self.cache[tok] = word
        return word

    def __call__(self, text, n=77):
        text = re.sub(r"\s+", " ", html.unescape(str(text))).strip().lower()
        ids = [49406]
        for t in self.pat.findall(text):
            t = "".join(self.b2u[b] for b in t.encode("utf-8"))
            ids += [self.enc[w] for w in self.bpe(t) if w in self.enc]
        ids = ids[:n - 1] + [49407]
        return ids + [0] * (n - len(ids))


def _clip_forward(torch, sd, pre, x, heads, causal=False):
    F = torch.nn.functional
    i = 0
    while pre + "encoder.layers.%d.layer_norm1.weight" % i in sd:
        L = pre + "encoder.layers.%d." % i
        g = lambda k: sd[L + k]
        h = F.layer_norm(x, x.shape[-1:], g("layer_norm1.weight"), g("layer_norm1.bias"))
        B, T, C = h.shape
        q, k, v = (F.linear(h, g("self_attn.%s_proj.weight" % c), g("self_attn.%s_proj.bias" % c))
                   .view(B, T, heads, C // heads).transpose(1, 2) for c in "qkv")
        a = F.scaled_dot_product_attention(q, k, v, is_causal=causal).transpose(1, 2).reshape(B, T, C)
        x = x + F.linear(a, g("self_attn.out_proj.weight"), g("self_attn.out_proj.bias"))
        h = F.layer_norm(x, x.shape[-1:], g("layer_norm2.weight"), g("layer_norm2.bias"))
        h = F.linear(h, g("mlp.fc1.weight"), g("mlp.fc1.bias"))
        h = h * torch.sigmoid(1.702 * h)                     # quick_gelu wie im Original
        x = x + F.linear(h, g("mlp.fc2.weight"), g("mlp.fc2.bias"))
        i += 1
    return x


class Clip:
    MEAN = (0.48145466, 0.4578275, 0.40821073)
    STD = (0.26862954, 0.26130258, 0.27577711)

    def __init__(self, d):
        import torch
        self.torch = torch
        self.sd = torch.load(os.path.join(d, "pytorch_model.bin"), map_location="cpu", weights_only=True)
        aes = torch.load(os.path.join(d, "aesthetic_b32.pth"), map_location="cpu", weights_only=True)
        self.aes_w, self.aes_b = aes["weight"].float(), aes["bias"].float()
        self.tok = ClipTokenizer(d)
        self.tcache = {}
        torch.set_grad_enabled(False)

    def images(self, arrs):
        """Liste von 224×224×3-uint8-Bildern (numpy) → normierte Bild-Vektoren (N×512)."""
        torch, sd, F = self.torch, self.sd, self.torch.nn.functional
        x = torch.stack([torch.from_numpy(a.copy()).permute(2, 0, 1).float() / 255.0 for a in arrs])
        x = (x - torch.tensor(self.MEAN).view(1, 3, 1, 1)) / torch.tensor(self.STD).view(1, 3, 1, 1)
        P = "vision_model."
        h = F.conv2d(x, sd[P + "embeddings.patch_embedding.weight"], stride=32).flatten(2).transpose(1, 2)
        cls = sd[P + "embeddings.class_embedding"].expand(h.shape[0], 1, -1)
        h = torch.cat([cls, h], 1) + sd[P + "embeddings.position_embedding.weight"]
        h = F.layer_norm(h, h.shape[-1:], sd[P + "pre_layrnorm.weight"], sd[P + "pre_layrnorm.bias"])
        h = _clip_forward(torch, sd, P, h, 12)
        h = F.layer_norm(h[:, 0], h.shape[-1:], sd[P + "post_layernorm.weight"], sd[P + "post_layernorm.bias"])
        e = F.linear(h, sd["visual_projection.weight"])
        return e / e.norm(dim=-1, keepdim=True)

    def texts(self, ts):
        torch, sd, F = self.torch, self.sd, self.torch.nn.functional
        new = [t for t in ts if t not in self.tcache]
        if new:
            ids = torch.tensor([self.tok(t) for t in new])
            P = "text_model."
            h = sd[P + "embeddings.token_embedding.weight"][ids] + sd[P + "embeddings.position_embedding.weight"]
            h = _clip_forward(torch, sd, P, h, 8, causal=True)
            h = F.layer_norm(h, h.shape[-1:], sd[P + "final_layer_norm.weight"], sd[P + "final_layer_norm.bias"])
            h = h[torch.arange(len(new)), ids.argmax(-1)]           # Ende-Token hat die höchste Nummer
            e = F.linear(h, sd["text_projection.weight"])
            for t, v in zip(new, e / e.norm(dim=-1, keepdim=True)):
                self.tcache[t] = v
        return torch.stack([self.tcache[t] for t in ts])

    def judge(self, arrs, term=""):
        """Pro Bild: bad (0…1, Text/Abspann/Schwarz/Logo …), aes (LAION-Ästhetik, ~1…10), rel (Nähe zum Suchbegriff)."""
        torch = self.torch
        im = self.images(arrs)
        tb, tg = self.texts(CLIP_BAD), self.texts(CLIP_GOOD)
        sb, sg = (im @ tb.T) * 100, (im @ tg.T) * 100
        p = torch.softmax(torch.cat([sb, sg], 1), 1)
        bad = p[:, :len(CLIP_BAD)].sum(1)
        aes = (im @ self.aes_w.T).squeeze(1) + self.aes_b
        if term:
            rel = (im @ self.texts(["a photo of %s" % term]).T).squeeze(1)
        else:
            rel = torch.zeros(len(arrs))
        return [{"bad": round(float(b), 3), "aes": round(float(a), 3), "rel": round(float(r), 4)}
                for b, a, r in zip(bad, aes, rel)]


def clip_penalty(bad):
    """CLIP-„schlecht“-Wahrscheinlichkeit → Abzug 0…1 (ab ~0,35 spürbar, ab 0,75 voll)."""
    return max(0.0, min(1.0, (float(bad) - 0.35) / 0.4))


def clip_ready():
    return _CLIP[0] if _CLIP else None


def clip_start(say=lambda m: None):
    """Im Hintergrund vorbereiten (einmalig laden). Nur mit PyTorch – sonst bleibt alles wie vorher."""
    with _CLIP_LOCK:
        if CLIP_STATE["state"] == "unavailable":          # PyTorch inzwischen da (Takt-KI installiert)?
            import importlib.util
            if importlib.util.find_spec("torch"):
                CLIP_STATE["state"] = "idle"
        if CLIP_STATE["state"] != "idle":
            return
        CLIP_STATE["state"] = "loading"

    def run():
        import importlib
        try:
            try:
                importlib.import_module("torch")
            except ImportError:
                CLIP_STATE.update(state="unavailable", msg="ohne PyTorch (kommt mit der Takt-KI)")
                return
            os.makedirs(CLIP_DIR, exist_ok=True)
            need = [("vocab.json", CLIP_URL + "vocab.json"), ("merges.txt", CLIP_URL + "merges.txt"),
                    ("aesthetic_b32.pth", CLIP_AES_URL), ("pytorch_model.bin", CLIP_URL + "pytorch_model.bin")]
            for f, url in need:
                dst = os.path.join(CLIP_DIR, f)
                if not os.path.isfile(dst) or os.path.getsize(dst) < 1000:
                    if f == "pytorch_model.bin":
                        say("Einmalig: lade die Bild-KI (CLIP, ca. 600 MB) im Hintergrund …")
                    download(url, dst)
            _CLIP.append(Clip(CLIP_DIR))
            CLIP_STATE.update(state="ready", msg="")
            logline("Bild-KI (CLIP) bereit")
            related_terms("night city", [], 1)          # Begriffs-Ideen vorwärmen (Liste einmal durchrechnen, ~4 s)
        except Exception as e:
            CLIP_STATE.update(state="error", msg=str(e)[:200])
            logline("Bild-KI (CLIP) FEHLER: %r" % e)
    threading.Thread(target=run, daemon=True).start()


CLIP_VF = "scale=224:224:force_original_aspect_ratio=increase,crop=224:224,format=rgb24"
# Geprüft (v2.3): genau den 9:16-Streifen zu zeigen (gekachelt, gestaucht oder aufgefüllt) brachte Fehlalarme bei
# normalen Bildern (Parade, Zeichentrick) – das quadratische Mittelstück ist bei ViT-B/32 am zuverlässigsten.


def clip_frames(path, times, crop=None):
    """Einzelbilder als 224×224 (Mitte quadratisch ausgeschnitten) – für CLIP."""
    np = lazy_import("numpy", ["numpy"])
    vf = (crop + "," if isinstance(crop, str) and crop.startswith("crop=") else "") + CLIP_VF
    out = []
    for t in times:
        try:
            r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.2f" % max(0.0, t), "-i", path, "-frames:v", "1", "-vf", vf,
                                "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        except Exception:
            out.append(None)
            continue
        out.append(np.frombuffer(r.stdout, dtype=np.uint8).reshape(224, 224, 3) if len(r.stdout) == 224 * 224 * 3 else None)
    return out


def clip_judge_at(src, times, term=""):
    """CLIP-Urteil an Stellen eines heruntergeladenen Clips – oder None ohne Bild-KI."""
    m = clip_ready()
    if not m:
        return None
    ok = [f for f in clip_frames(src["path"], times, src.get("crop")) if f is not None]
    if not ok:
        return None
    try:
        with _CLIP_LOCK:
            return m.judge(ok, term)
    except Exception as e:
        logline("CLIP: %r" % e)
        return None


def clip_scan(src, term="", maxn=60):
    """Ganzen Clip einmal durchsehen (höchstens 60 Bilder, ein ffmpeg-Durchlauf): wo sind Texttafeln, Abspann,
    Screenshots, Schwarzbild? Ergebnis [(sekunde, abzug 0…1), …] – oder None ohne Bild-KI."""
    m = clip_ready()
    if not m:
        return None
    np = lazy_import("numpy", ["numpy"])
    dur = float(src.get("dur") or 0)
    if dur <= 0:
        return None
    step = max(1.0, dur / maxn)
    vf = (src["crop"] + "," if isinstance(src.get("crop"), str) and src["crop"].startswith("crop=") else "") + \
        "fps=1/%.3f," % step + CLIP_VF
    try:
        # Ohne -ss: fps (round=near) liefert dann genau Bilder bei step/2 + i·step (nachgemessen; mit -ss lag alles
        # eine halbe Lücke zu spät, und Texttafeln wurden neben die echte Stelle gelegt)
        r = subprocess.run([FFMPEG, "-v", "error", "-t", "%.2f" % dur, "-i", src["path"], "-vf", vf,
                            "-frames:v", str(maxn), "-an", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=240)
    except Exception:
        return None
    n = 224 * 224 * 3
    k = len(r.stdout) // n
    if not k:
        return None
    fr = np.frombuffer(r.stdout[:k * n], dtype=np.uint8).reshape(k, 224, 224, 3)
    out = []
    try:
        for i in range(0, k, 16):
            with _CLIP_LOCK:
                res = m.judge(list(fr[i:i + 16]), term)
            out += [(round(step / 2 + (i + j) * step, 2), round(clip_penalty(x["bad"]), 3)) for j, x in enumerate(res)]
    except Exception as e:
        logline("CLIP-Scan: %r" % e)
        return None
    return out


def apply_clip_scan(src, scan, fps=4):
    """Erkannte Text-/Abspann-Stellen zählen in der Bewegungsmessung wie tote Stellen → der Schnitt-Planer
    (best_start, plan_picks, Hook) meidet sie von selbst. Gibt die Sekunden „schlecht“ zurück."""
    if not scan:
        return 0.0
    ts = [t for t, _ in scan]
    pb = [p for _, p in scan]
    step = ts[1] - ts[0] if len(ts) > 1 else 1.0
    wide = [max(pb[max(0, i - 1):i + 2]) for i in range(len(pb))]   # Schrift bleibt meist stehen: Nachbarn mitnehmen
    act = src.get("act")
    if act:
        for i in range(len(act)):
            j = min(len(ts) - 1, max(0, int(round((i / float(fps) - ts[0]) / step))))
            act[i] *= (1 - 0.95 * wide[j])
    bad = sum(1 for x in pb if x > 0.5) * step
    src["clean"] = round(max(0.1, 1 - sum(1 for x in pb if x > 0.5) / float(len(pb))), 3)
    return bad


def clip_score_thumbs(cands, limit=80):
    """Hintergrund: Vorschaubilder der Suchtreffer bewerten und merken (clipscores.json) – rank() nutzt das beim
    nächsten Blättern/Suchen. Nur kleine Vorschaubilder, keine Videos."""
    m = clip_ready()
    if not m:
        return
    from PIL import Image
    import io
    np = lazy_import("numpy", ["numpy"])
    sc = load_json(CLIP_SCORES, {})
    todo = [c for c in cands if c.get("thumb") and c.get("id") not in sc][:limit]

    def fetch(c):
        try:
            req = urllib.request.Request(c["thumb"], headers={"User-Agent": user_agent()})
            raw = urllib.request.urlopen(req, timeout=15, context=SSLCTX).read()
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            w, h = im.size
            s_ = min(w, h)
            im = im.crop(((w - s_) // 2, (h - s_) // 2, (w - s_) // 2 + s_, (h - s_) // 2 + s_)).resize((224, 224), Image.BICUBIC)
            return np.asarray(im, dtype=np.uint8)
        except Exception:
            return None
    with ThreadPoolExecutor(12) as ex:
        got = list(ex.map(fetch, todo))
    by = {}
    for c, a in zip(todo, got):
        if a is not None:
            by.setdefault(c.get("term") or "", []).append((c, a))
    for term, items in by.items():                       # pro Begriff gebündelt (ein Text, viele Bilder)
        for i in range(0, len(items), 16):
            part = items[i:i + 16]
            try:
                with _CLIP_LOCK:
                    res = m.judge([a for _, a in part], term)
            except Exception as e:
                logline("CLIP Vorschau: %r" % e)
                return
            for (c, _), r in zip(part, res):
                sc[c["id"]] = [r["rel"], r["aes"], r["bad"]]
    if len(sc) > 20000:
        sc = dict(list(sc.items())[-15000:])
    save_json(CLIP_SCORES, sc)
