#!/usr/bin/env python3
"""Busca fotos com licença livre para uso comercial (Openverse: Flickr, Wikimedia e outros).

Uso:
    python3 buscar_fotos.py "rio de janeiro aerial" [--vertical] [--n 12] [--commons]

Se o Openverse recusar (erro 429, comum na nuvem), busca sozinho no Wikimedia Commons.
--commons vai direto ao Commons.

Cria em cache-fotos/busca-<termo>/:
    folha.png        miniaturas numeradas, para escolher olhando
    opcoes.json      para cada número, o trecho pronto para colar na pauta:
                     {"url": ..., "credito": "Foto: autor · CC BY 2.0 · Flickr"}
Só entram licenças que permitem uso comercial e modificação (CC0, PDM, CC BY, CC BY-SA).
"""
import json
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
UA = "rjvant-carrossel/1.0 (gerador interno de posts)"
FONTE = {"flickr": "Flickr", "wikimedia": "Wikimedia Commons"}


def achar_chrome():
    """Chrome no Mac, ou Chromium/Chrome no Linux (nuvem)."""
    import glob, os
    for c in [os.environ.get("CHROME"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              shutil.which("google-chrome"), shutil.which("google-chrome-stable"), shutil.which("chromium"),
              shutil.which("chromium-browser"), *sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome")))]:
        if c and Path(c).exists():
            return c
    raise SystemExit("Chrome não encontrado. Na nuvem: pip install playwright && python -m playwright install --with-deps chromium")


def chrome_cmd(tmp):
    import os
    extra = ["--no-sandbox"] if sys.platform != "darwin" or os.geteuid() == 0 else []
    return [achar_chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
            *extra, "--allow-file-access-from-files", f"--user-data-dir={Path(tmp) / 'perfil'}"]


def credito(r):
    lic = r["license"].upper()
    lic = "Domínio público" if lic in ("CC0", "PDM") else f"CC {lic} {r.get('license_version') or ''}".strip()
    autor = (r.get("creator") or "autor desconhecido").strip()[:50]
    return f"Foto: {autor} · {lic} · {FONTE.get(r.get('source'), r.get('source', ''))}"


def folha(pasta, k):
    """Folha de miniaturas numeradas, desenhada pelo Chrome."""
    import tempfile
    cels = "".join(
        f'<div><img src="{(pasta / f"{i:02d}.jpg").as_uri()}"><b>{i}</b></div>' for i in range(1, k + 1)
    )
    linhas = -(-k // 4)
    doc = (f'<html><style>body{{margin:0;display:grid;grid-template-columns:repeat(4,300px);gap:4px;background:#fff}}'
           f'div{{position:relative;width:300px;height:300px}}img{{width:100%;height:100%;object-fit:cover}}'
           f'b{{position:absolute;left:8px;top:8px;background:#000c;color:#fff;font:700 34px sans-serif;padding:2px 12px}}'
           f'</style><body>{cels}</body></html>')
    with tempfile.TemporaryDirectory() as tmp:
        h = Path(tmp) / "f.html"
        h.write_text(doc, encoding="utf-8")
        subprocess.run([*chrome_cmd(tmp), f"--window-size=1212,{linhas * 304}",
                        "--virtual-time-budget=4000", f"--screenshot={pasta / 'folha.png'}", h.as_uri()],
                       check=True, capture_output=True)


def baixar_json(url, tentativas=3):
    import time
    for t in range(tentativas):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            return json.load(urllib.request.urlopen(req, timeout=30))
        except urllib.error.HTTPError as e:
            if e.code != 429 or t == tentativas - 1:
                raise
            time.sleep(20 * (t + 1))


def candidatos_openverse(termo, vertical, n):
    q = {"q": termo, "license_type": "commercial,modification", "page_size": str(min(n * 2, 20)),
         "mature": "false"}
    if vertical:
        q["aspect_ratio"] = "tall"
    dados = baixar_json("https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(q), tentativas=2)
    for r in dados.get("results", []):
        if (r.get("width") or 0) < 900 and (r.get("height") or 0) < 900:
            continue
        yield {"thumb": r.get("thumbnail") or r["url"], "url": r["url"], "credito": credito(r),
               "titulo": r.get("title", ""), "pagina": r.get("foreign_landing_url", ""),
               "tamanho": f'{r.get("width")}x{r.get("height")}'}


def candidatos_commons(termo, vertical, n):
    """Plano B: busca direto no Wikimedia Commons, conferindo a licença de cada arquivo."""
    q = {"action": "query", "format": "json", "generator": "search", "gsrsearch": termo,
         "gsrnamespace": "6", "gsrlimit": "40", "prop": "imageinfo",
         "iiprop": "url|size|mime|extmetadata", "iiurlwidth": "2400"}
    dados = baixar_json("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(q))
    paginas = sorted(dados.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    for pg in paginas:
        ii = (pg.get("imageinfo") or [{}])[0]
        if ii.get("mime") not in ("image/jpeg", "image/png"):
            continue
        w, h = ii.get("width") or 0, ii.get("height") or 0
        if max(w, h) < 1800 or (vertical and h < w):
            continue
        meta = ii.get("extmetadata", {})
        lic = re.sub(r"<[^>]+>", "", meta.get("LicenseShortName", {}).get("value", "")).strip()
        l = lic.lower()
        if not any(x in l for x in ("cc0", "public domain", "cc by", "cc-by", "pd")) or \
                any(x in l for x in ("nc", "nd", "fair use")):
            continue
        autor = re.sub(r"<[^>]+>", "", meta.get("Artist", {}).get("value", "")).strip()[:50] or "autor desconhecido"
        lic = "Domínio público" if ("public domain" in l or l.startswith("pd") or "cc0" in l) else lic
        url = ii.get("thumburl", ii["url"]).split("?")[0]
        yield {"thumb": re.sub(r"/\d+px-", "/500px-", url), "url": url,
               "credito": f"Foto: {autor} · {lic} · Wikimedia Commons", "titulo": pg.get("title", ""),
               "pagina": ii.get("descriptionurl", ""), "tamanho": f"{w}x{h}"}


def buscar(termo, vertical=False, n=12, fonte=None):
    """fonte: None (Openverse, e Commons se o Openverse recusar), "commons" ou "openverse"."""
    pasta = AQUI / "cache-fotos" / ("busca-" + re.sub(r"[^a-z0-9]+", "-", termo.lower()).strip("-"))
    if pasta.exists():
        shutil.rmtree(pasta)
    pasta.mkdir(parents=True)
    # Commons primeiro (fotos grandes); Openverse (Flickr, 1024 px) so completa se faltar.
    lista = []
    if fonte != "openverse":
        try:
            lista = list(candidatos_commons(termo, vertical, n))
        except Exception as e:
            print(f"Commons falhou ({e}); tentando Openverse.")
    if len(lista) < n and fonte != "commons":
        try:
            lista += list(candidatos_openverse(termo, vertical, n))
        except Exception as e:
            print(f"Openverse falhou ({e}).")
    opcoes, k = {}, 0
    for c in lista:
        if k >= n:
            break
        try:
            req = urllib.request.Request(c["thumb"], headers={"User-Agent": UA})
            (pasta / f"{k + 1:02d}.jpg").write_bytes(urllib.request.urlopen(req, timeout=30).read())
        except Exception:
            continue
        k += 1
        opcoes[k] = {key: c[key] for key in ("url", "credito", "titulo", "pagina", "tamanho")}
    (pasta / "opcoes.json").write_text(json.dumps(opcoes, ensure_ascii=False, indent=1), encoding="utf-8")
    if k:
        folha(pasta, k)
    print(f"{k} opções em {pasta}")
    return pasta


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        raise SystemExit(__doc__)
    n = 12
    if "--n" in sys.argv:
        n = int(sys.argv[sys.argv.index("--n") + 1])
        args = [a for a in args if a != str(n)]
    for t in args:
        buscar(t, vertical="--vertical" in sys.argv, n=n,
               fonte="commons" if "--commons" in sys.argv else None)
