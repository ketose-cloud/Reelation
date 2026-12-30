#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reelation (früher „Reel-Generator“)
-----------------------------------
Holt zu deinen Suchbegriffen echte, freie Clips von Pixabay (und optional Pexels),
schneidet sie zusammen, legt einen Look drüber (VHS, Traum, Film, Nacht …)
und speichert ein fertiges MP4. Deinen Song legst du danach drunter.

Start (im Terminal):   python3 reelgen.py          (als Mac-App installieren: python3 reelgen.py --install)
Dann öffnet sich der Browser. Beenden: im Terminal Ctrl+C drücken.
Videos landen in:      ~/ReelGenerator/videos
"""
import bisect, collections, copy, io, itertools, math, os, sys, json, hashlib, base64, random, shutil, subprocess, tempfile, threading, time, ssl, re, uuid, webbrowser, zlib, types, struct, unicodedata, html, ast, platform
import urllib.request, urllib.parse, urllib.error
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from concurrent.futures import ThreadPoolExecutor

PORT = 8765
HOME = os.path.join(os.path.expanduser("~"), "ReelGenerator")
CLIPS = os.path.join(HOME, "clips")
OUT = os.path.join(HOME, "videos")
EXPORT_DEFAULT = os.path.expanduser("~/Library/Mobile Documents/com~apple~CloudDocs/clip transfer")


def export_dir():
    d = (load_json(CFG, {}).get("export_dir") if os.path.exists(CFG) else "") or EXPORT_DEFAULT
    try:
        os.makedirs(d, exist_ok=True)
        return d
    except OSError:
        return OUT


def copy_sources(src_video, dst_name):
    """Quellenliste bleibt im Arbeitsordner ~/ReelGenerator/videos, passend zum exportierten Video benannt."""
    q = src_video[:-4] + "_quellen.txt"
    dst = os.path.join(OUT, dst_name[:-4] + "_quellen.txt")
    if os.path.isfile(q) and os.path.abspath(q) != os.path.abspath(dst):
        shutil.copyfile(q, dst)
TMP = os.path.join(HOME, "tmp")
CFG = os.path.join(HOME, "config.json")
USED = os.path.join(HOME, "used.json")
SONGS = os.path.join(HOME, "songs")
# Eindeutiger Programm-Name statt Browser-Kennung (Wikimedia & Co. verlangen das, sonst HTTP 429/403).
# Wer mag, trägt in config.json unter "contact" eine Kontaktadresse ein – sie wird dann angehängt.
UA_BASE = "ReelGenerator/%s (lokales Video-Tool; Python-urllib/%d.%d)"
FFMPEG = None
SSLCTX = None

VERSION = "3.10"
