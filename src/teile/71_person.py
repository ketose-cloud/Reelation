# ---------- v2.41 Effekte mit Personen-Maske (Bericht 18.12. + 11 Beispielbilder: leuchtende Gestalten, Wärmebild,
# Schattenriss, Person als Fenster in ein anderes Bild, Personen aus Lichtpunkten) ----------
# v2.48: Schattenriss + Doppelbild raus („trash“ – im Doppelbild lag die Person auf sich selbst), dafür Nachzieher und Strahlen.
# Personen-Erkennung: DeepLabV3 + MobileNetV3-Large (torchvision, BSD-3, Klasse 15 = Person) in reinem PyTorch nachgebaut –
# torchvision gibt es nicht passend zu jeder torch-Version (Mac/Python 3.14), die Gewichte (42 MB) lädt download() selbst.
# Gegen torchvision geprüft (v241/segcheck.py): gleiche Ausgabe bis auf Rundung.
SEG_URL = "https://download.pytorch.org/models/deeplabv3_mobilenet_v3_large-fc3c493d.pth"
_SEG = []
SEG_LOCK = threading.Lock()
FX_MODES = {"leuchten": "Leuchten", "partikel": "Glitzer", "waerme": "Wärmebild", "echo": "Nachzieher", "strahlen": "Strahlen",
            "mosh": "Datamosh",          # v2.71: keine Maske, siehe 54_mosh.py
            "riss": "Riss", "punkte": "Lichtpunkte", "zeichen": "Zeichen", "gravur": "Gravur",
            "brechung": "Brechung", "bewegung": "Bewegung", "dreiton": "Dreiton", "akzente": "Akzente", "chrom": "Chrom", "zeit": "Zeit", "klone": "Klone"}      # v2.73: 55_wirkung.py
# v2.42 – „bei den Modi die Farben einstellen können“: je Modus ein paar Farben (erste = Standard, wie bisher)
FX_COLS = {"leuchten": [("blau", (0.35, 0.62, 1.0)), ("weiss", (1.0, 0.92, 0.78)), ("rot", (1.0, 0.25, 0.2)), ("lila", (0.72, 0.38, 1.0)), ("gruen", (0.35, 1.0, 0.55))],
           "partikel": [("blau", (0.25, 0.5, 1.0)), ("cyan", (0.2, 0.95, 1.0)), ("pink", (1.0, 0.32, 0.8)), ("gold", (1.0, 0.75, 0.25))],
           "waerme": [("regenbogen", None), ("glut", None), ("nacht", None)],
           "echo": [("szene", None), ("bunt", None), ("blau", (0.25, 0.55, 1.0)), ("rot", (1.0, 0.25, 0.2)), ("weiss", (1.0, 0.95, 0.88)), ("gruen", (0.3, 1.0, 0.5))],
           "strahlen": [("lila", (0.68, 0.36, 1.0)), ("blau", (0.32, 0.6, 1.0)), ("gold", (1.0, 0.74, 0.3)), ("rot", (1.0, 0.28, 0.2)), ("weiss", (1.0, 0.95, 0.88))]}


def fx_col(mode, key):
    cols = FX_COLS.get(mode) or [(None, None)]
    for k, v in cols:
        if k == key:
            return k, v
    return cols[0]


def _fx_glut(x):
    """Glut-Skala: schwarz → lila → rot → orange → gelb → weiß."""
    np = lazy_import("numpy", ["numpy"])
    st = np.array([0, 0.25, 0.5, 0.72, 0.9, 1.0], np.float32)
    cs = np.array([[0.02, 0.0, 0.06], [0.35, 0.05, 0.55], [0.85, 0.15, 0.3], [1.0, 0.5, 0.05], [1.0, 0.85, 0.2], [1.0, 1.0, 0.9]], np.float32)
    x = np.clip(x, 0, 1)
    return np.stack([np.interp(x, st, cs[:, c]) for c in range(3)], -1).astype(np.float32)


def _seg_build(torch):
    nn = torch.nn

    def cna(i, o, k=3, s=1, g=1, d=1, act="hs", eps=0.001):
        L = [nn.Conv2d(i, o, k, s, (k - 1) // 2 * d, dilation=d, groups=g, bias=False), nn.BatchNorm2d(o, eps=eps)]
        if act == "hs":
            L.append(nn.Hardswish())
        elif act == "re":
            L.append(nn.ReLU())
        return nn.Sequential(*L)

    def mkdiv(v, d=8):
        n = max(d, int(v + d / 2) // d * d)
        return n + d if n < 0.9 * v else n

    class SE(nn.Module):
        def __init__(self, c):
            super().__init__()
            sq = mkdiv(c // 4)
            self.fc1, self.fc2 = nn.Conv2d(c, sq, 1), nn.Conv2d(sq, c, 1)

        def forward(self, x):
            s = torch.nn.functional.adaptive_avg_pool2d(x, 1)
            s = torch.nn.functional.hardsigmoid(self.fc2(torch.relu(self.fc1(s))))
            return x * s

    class IR(nn.Module):
        def __init__(self, i, k, e, o, se, act, s, d):
            super().__init__()
            L = []
            if e != i:
                L.append(cna(i, e, 1, act=act))
            L.append(cna(e, e, k, 1 if d > 1 else s, g=e, d=d, act=act))
            if se:
                L.append(SE(e))
            L.append(cna(e, o, 1, act=None))
            self.block = nn.Sequential(*L)
            self.res = s == 1 and i == o

        def forward(self, x):
            y = self.block(x)
            return x + y if self.res else y

    cfg = [(16, 3, 16, 16, 0, "re", 1, 1), (16, 3, 64, 24, 0, "re", 2, 1), (24, 3, 72, 24, 0, "re", 1, 1),
           (24, 5, 72, 40, 1, "re", 2, 1), (40, 5, 120, 40, 1, "re", 1, 1), (40, 5, 120, 40, 1, "re", 1, 1),
           (40, 3, 240, 80, 0, "hs", 2, 1), (80, 3, 200, 80, 0, "hs", 1, 1), (80, 3, 184, 80, 0, "hs", 1, 1),
           (80, 3, 184, 80, 0, "hs", 1, 1), (80, 3, 480, 112, 1, "hs", 1, 1), (112, 3, 672, 112, 1, "hs", 1, 1),
           (112, 5, 672, 160, 1, "hs", 2, 2), (160, 5, 960, 160, 1, "hs", 1, 2), (160, 5, 960, 160, 1, "hs", 1, 2)]

    class ASPP(nn.Module):
        def __init__(self, i=960, o=256, rates=(12, 24, 36)):
            super().__init__()
            m = [nn.Sequential(nn.Conv2d(i, o, 1, bias=False), nn.BatchNorm2d(o), nn.ReLU())]
            for r in rates:
                m.append(nn.Sequential(nn.Conv2d(i, o, 3, padding=r, dilation=r, bias=False), nn.BatchNorm2d(o), nn.ReLU()))
            m.append(nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Conv2d(i, o, 1, bias=False), nn.BatchNorm2d(o), nn.ReLU()))
            self.convs = nn.ModuleList(m)
            self.project = nn.Sequential(nn.Conv2d(5 * o, o, 1, bias=False), nn.BatchNorm2d(o), nn.ReLU(), nn.Dropout(0.5))

        def forward(self, x):
            r = [c(x) for c in self.convs[:-1]]
            p = self.convs[-1](x)
            r.append(torch.nn.functional.interpolate(p, size=x.shape[-2:], mode="bilinear", align_corners=False))
            return self.project(torch.cat(r, 1))

    class Net(nn.Module):
        def __init__(self):
            super().__init__()
            self.backbone = nn.Sequential(cna(3, 16, 3, 2), *[IR(*c) for c in cfg], cna(160, 960, 1))
            self.classifier = nn.Sequential(ASPP(), nn.Conv2d(256, 256, 3, padding=1, bias=False), nn.BatchNorm2d(256), nn.ReLU(),
                                            nn.Conv2d(256, 21, 1))

        def forward(self, x):
            y = self.classifier(self.backbone(x))
            return torch.nn.functional.interpolate(y, size=x.shape[-2:], mode="bilinear", align_corners=False)

    return Net()


def seg_model(say=lambda m, *a: None):
    """(torch, Netz, Gerät) – lädt beim ersten Mal die Gewichte (42 MB)."""
    if _SEG:
        return _SEG[0]
    import importlib
    try:
        importlib.import_module("torch")
    except ImportError:
        say("Einmalig: installiere PyTorch (ca. 140 MB) …")
        if not pip_install(["torch", "numpy"]):
            raise UserError("PyTorch ließ sich nicht installieren – Effekte gehen ohne nicht")
        _user_site_refresh()
    import torch
    os.makedirs(MODELS, exist_ok=True)
    ck = os.path.join(MODELS, "deeplabv3_mbv3l-fc3c493d.pth")
    if not os.path.isfile(ck) or os.path.getsize(ck) < 1000000:
        say("Einmalig: lade die Personen-Erkennung (ca. 42 MB) …")
        download(SEG_URL, ck)
    net = _seg_build(torch)
    sd = torch.load(ck, map_location="cpu", weights_only=True)
    net.load_state_dict({k: v for k, v in sd.items() if not k.startswith("aux_classifier")})
    net.eval()
    dev = "cpu"
    try:
        if torch.backends.mps.is_available():
            dev = "mps"
    except Exception:
        pass
    net.to(dev)
    _SEG.append((torch, net, dev))
    return _SEG[0]


def seg_person(rgb, short=384):
    """rgb uint8 H×W×3 → Personen-Wahrscheinlichkeit float32 H'×W' (kleiner gerechnet, kurze Seite `short`)."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image
    torch, net, dev = seg_model()
    H, W = rgb.shape[:2]
    k = short / float(min(H, W))
    w, h = max(32, int(round(W * k))), max(32, int(round(H * k)))
    x = np.asarray(Image.fromarray(rgb).resize((w, h), Image.BILINEAR), np.float32) / 255.0
    x = (x - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)
    t = torch.from_numpy(np.ascontiguousarray(x.transpose(2, 0, 1)))[None].to(dev)
    with SEG_LOCK, torch.no_grad():
        o = net(t)
        p = torch.softmax(o, 1)[0, 15]
    return p.float().cpu().numpy()


FX_SEG_SHORT = 512          # v2.42: Netz bei kurzer Seite 512 statt 384 (Finger/Hände), Kanten auf ~640 px
FX_GUIDE_PX = 640
FX_TH = (0.42, 0.22)        # weiche Schwelle: ab 0,42 sichtbar, ab 0,64 ganz


def fx_mask(rgb, prev=None):
    """Maske eines Bilds: Netz → hochrechnen → an die Bildkanten ziehen (Guided Filter, Farbe statt nur Helligkeit) → weiche Schwelle.
    prev = Maske des Bilds davor (gegen Flackern 25 % mitnehmen)."""
    np = lazy_import("numpy", ["numpy"])
    H, W = rgb.shape[:2]
    p = seg_person(rgb, FX_SEG_SHORT)
    small = min(1.0, FX_GUIDE_PX / float(max(H, W)))
    w, h = max(16, int(W * small)), max(16, int(H * small))
    img = _fx_resize(rgb.astype(np.float32) / 255.0, w, h)
    pp = _fx_resize(p, w, h)
    r = max(2, int(w / 110))
    q = sum(_fx_guided(img[..., c], pp, r, 1e-3) for c in range(3)) / 3.0   # je Farbkanal geführt, dann gemittelt
    q = np.clip((q - FX_TH[0]) / FX_TH[1], 0, 1)
    m = _fx_resize(q, W, H) if (w, h) != (W, H) else q
    if prev is not None:
        m = 0.75 * m + 0.25 * prev
    return m.astype(np.float32)


# v2.48 – Bericht 22.12. 19:57: „der erkennt die immer noch nicht gut genug“ + 3 Bilder aus dem eigenen Clip. DeepLab kennt nur
# grobe Klötze (Schrittweite 16): Finger, Brille, Haare, Kragen weg. Jetzt „Robust Video Matting“ (Lin u. a. 2021, MobileNetV3,
# 15 MB ONNX, GPL-3.0 – die App lädt es selbst): gibt echte Deckkraft je Pixel und merkt sich die Bilder davor (halb so viel Flackern).
# Zwei Maßstäbe, der gröbere hell gezogen, davon das Maximum – einzeln fehlte die dunkle Hose vor heller Wand oder das Shirt vor
# der Wand. Läuft über onnxruntime (kommt mit faster-whisper), ohne PyTorch. Geht das nicht, bleibt DeepLab als Rückfall.
RVM_URL = "https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx"
RVM_MIN = 14000000
RVM_LONG = (338, 506)       # lange Seite, auf der das Netz die Person sucht (danach verfeinert es in voller Größe)
_RVM = []


def rvm_model(say=lambda m, *a: None):
    """onnxruntime-Sitzung oder None (dann DeepLab)."""
    if _RVM:
        return _RVM[0]
    ses = None
    try:
        ort = lazy_import("onnxruntime", ["onnxruntime"])
        os.makedirs(MODELS, exist_ok=True)
        ck = os.path.join(MODELS, "rvm_mobilenetv3_fp32.onnx")
        if not os.path.isfile(ck) or os.path.getsize(ck) < RVM_MIN:
            say("Einmalig: lade die Personen-Erkennung (15 MB) …")
            if os.path.exists(ck):
                os.remove(ck)
            download(RVM_URL, ck)
        ses = ort.InferenceSession(ck, providers=["CPUExecutionProvider"])
    except Exception as e:  # noqa
        logline("Feine Personen-Erkennung geht nicht (%s) – nehme die alte" % str(e)[:160])
        return None                                      # nicht merken: beim nächsten Mal nochmal versuchen
    _RVM.append(ses)
    return ses


class Matte:
    """Personen-Maske Bild für Bild: m = Matte(); m(rgb) → H×W float32 0..1. Merkt sich die Bilder davor."""

    def __init__(self, say=lambda m, *a: None):
        self.ses = rvm_model(say)
        if self.ses is None:
            seg_model(say)
        self.reset()

    def reset(self):
        self.rec, self.prev, self.g, self.th = None, None, None, None

    def _run(self, k, x, ds):
        np = lazy_import("numpy", ["numpy"])
        r = self.rec[k]
        o = self.ses.run(None, {"src": x, "r1i": r[0], "r2i": r[1], "r3i": r[2], "r4i": r[3], "downsample_ratio": np.array([ds], np.float32)})
        self.rec[k] = o[2:]
        return o[1][0, 0]

    def __call__(self, rgb):
        np = lazy_import("numpy", ["numpy"])
        self.cut = False
        if self.ses is None:
            self.prev = fx_mask(rgb, self.prev)
            return self.prev
        H, W = rgb.shape[:2]
        x = rgb.astype(np.float32) / 255.0
        th = _fx_luma(x[::24, ::24])                      # harter Schnitt → Gedächtnis leeren, sonst hängt die alte Gestalt nach
        if self.th is not None and (th.shape != self.th.shape or float(np.abs(th - self.th).mean()) > 0.1):
            self.reset()
        self.cut = self.th is None
        self.th = th
        med = max(0.02, float(np.median(_fx_luma(x[::4, ::4]))))
        g = min(1.0, max(0.45, float(np.log(0.42) / np.log(min(0.9, med)))))    # dunkles Bild → aufhellen, helles bleibt
        self.g = g if self.g is None else 0.9 * self.g + 0.1 * g
        n = 1
        if self.rec is None:                             # erstes Bild: dreimal zeigen, damit das Gedächtnis eingeschwungen ist
            self.rec, n = [[np.zeros((1, 1, 1, 1), np.float32)] * 4 for _ in RVM_LONG], 3
        a = np.ascontiguousarray(x.transpose(2, 0, 1))[None]
        b = a if self.g > 0.98 else a ** np.float32(self.g)
        for _ in range(n):
            m = np.maximum(self._run(0, a, min(1.0, RVM_LONG[0] / float(max(H, W)))), self._run(1, b, min(1.0, RVM_LONG[1] / float(max(H, W)))))
        return np.clip((m - 0.06) / 0.86, 0, 1).astype(np.float32)
