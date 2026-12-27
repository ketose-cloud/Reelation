def run_ff(args, hoechstens=None):
    r = subprocess.run([FFMPEG, "-nostdin", "-y", "-hide_banner", "-loglevel", "error"] + args,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=hoechstens)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode("utf-8", "ignore")[-600:])


def slug(s):
    s = re.sub(r"[^a-zA-Z0-9äöüÄÖÜß]+", "-", s).strip("-").lower()
    return s[:30] or "reel"


# ---------------------------------------------------------------- Jobs
JOBS = {}


def job_wait(t=20.0):
    """Ein abgebrochener Job räumt noch auf (laufendes ffmpeg-Stück) – kurz warten, statt „läuft schon“ zu melden."""
    for j in list(JOBS.values()):                        # v2.56: die von selbst gestartete Erkennung macht sofort Platz (läuft still aus)
        if j.state == "running" and j.opts.get("frueh"):
            j.cancel, j.state = True, "cancelled"
    end = time.time() + t
    while time.time() < end and any(j.state == "running" and j.cancel for j in JOBS.values()):
        time.sleep(0.2)


class JobCancel(Exception):
    """v2.42 – Bericht 18.12. 23:09: „mittendrin abgebrochen, was geändert, neu gerendert – trotzdem kam das alte Video“.
    Zurück aus dem Bauen bricht jetzt wirklich ab: der nächste say() des Jobs wirft das hier."""


class Job:
    def __init__(self, opts):
        self.id = uuid.uuid4().hex[:8]
        self.opts = opts
        self.log = []
        self.progress = 0.0
        self.state = "running"
        self.file = None
        self.error = None
        self.result = None
        self.credits = []
        self.files = []
        self.cancel = False

    def say(self, msg, p=None):
        if self.cancel:
            raise JobCancel()
        self.log.append(msg)
        print("  " + msg)
        logline(msg)
        if p is not None:
            self.progress = p


def job_wache(job, still=150):
    """v2.86: Tut sich beim Bauen so lange nichts, steht im Bericht, an welcher Stelle im Programm es hängt (einmal je Job)."""
    faden, stand_, seit = threading.get_ident(), None, time.time()

    def lauf():
        nonlocal stand_, seit
        import traceback
        while job.state == "running":
            time.sleep(2)
            neu = (len(job.log), job.progress)
            if neu != stand_:
                stand_, seit = neu, time.time()
            elif time.time() - seit > still:
                f_ = sys._current_frames().get(faden)
                if f_ and job.state == "running":
                    logline("HÄNGT seit %d s nach „%s“:\n%s" % (still, job.log[-1] if job.log else "", "".join(traceback.format_stack(f_)[-8:])))
                return
    threading.Thread(target=lauf, daemon=True).start()


def run_job(job):
    o = {k: v for k, v in job.opts.items() if k not in ("selected", "captions", "lyrics")}
    if job.opts.get("captions"):
        o["captions"] = "%d Zeilen: %s" % (len(job.opts["captions"]), " / ".join(str(c.get("t")) for c in job.opts["captions"])[:300])
    selp = ["%s(%s,%.0fs,„%s“)" % (c.get("id"), src_key(c), float(c.get("dur") or 0), c.get("term", ""))
            for c in job.opts.get("selected") or []]
    logline(("=== NEU RENDERN === " if job.opts.get("_relook") else "=== NEUES VIDEO === ") + json.dumps(o, ensure_ascii=False) + (" | AUSWAHL: " + ", ".join(selp) if selp else " | AUTOMATISCH"))
    job_wache(job)
    try:
        relook(job) if job.opts.get("_relook") else build(job)
        job.state = "done"
        job.progress = 100
    except JobCancel:
        job.state, job.error = "cancelled", "Abgebrochen."
    except UserError as e:
        job.state, job.error = "error", str(e)
    except Exception as e:  # noqa
        import traceback
        logline(traceback.format_exc())
        job.state, job.error = "error", "Fehler: %s" % e
    print("  " + (job.error or "Fertig: %s" % job.file))
    logline("ERGEBNIS: " + (job.error or "Fertig: %s" % job.file))
