#!/usr/bin/env python3
"""Gerador de carrossel da RJ VANT para o Instagram (@rj.vant). Versão 2: estilo editorial "Rio em Dados".

Uso:
    python3 gerar.py ../pautas/2026-12-17-tema.json [mais pautas...]
    python3 gerar.py --icloud ../pautas/...json   (também copia para o iCloud Drive, para abrir no celular)
    python3 gerar.py --icloud --hoje ../pautas/...json   (e põe na pasta HOJE, que o atalho do iPhone usa)
    python3 gerar.py --nuvem ../pautas/...json   (na nuvem: põe o post do dia em ../hoje, que vai para o GitHub)

Cria em ../saidas/<nome-da-pauta>/: slide-01.png..., previa.jpg, legenda.txt, musica.txt,
creditos.txt e fontes.txt.

Marcação no texto: *amarelo* (gancho, número, palavra que tem que parar o dedo),
[[ciano]] (cor da marca), **negrito**.

Fotos (campo "foto"):
    {"url": "https://...", "credito": "Foto: X · CC BY 2.0 · Flickr"}   (use buscar_fotos.py)
    {"commons": "File:Nome.jpg"}                                       (Wikimedia, confere licença)
    {"arquivo": "assets/drone-spray.png", "credito": ""}               (arquivo local)
    "posicao": "center 30%" ajusta o enquadramento.

Tipos de slide: capa, foto, dado, barras, texto, comparacao, cta.
"""
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ASSETS = AQUI / "assets"
SAIDAS = AQUI.parent / "saidas"
CACHE_FOTOS = AQUI / "cache-fotos"
ICLOUD = Path.home() / "Library/Mobile Documents/com~apple~CloudDocs/RJ VANT Instagram"
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
URL_HOJE = "https://raw.githubusercontent.com/RJVANT-repo/rjvant-instagram/main/hoje/"
UA = "rjvant-carrossel/1.0 (gerador interno de posts)"
W, H = 1080, 1350

FUNDO = "#07111F"
AMARELO = "#FFD23F"   # cor de atenção: gancho e números
CIANO = "#22C7F0"     # cor da marca
VERMELHO = "#FF5A4E"  # só para alerta

LICENCAS_OK = ("cc0", "public domain", "pd", "cc by", "cc-by")
LICENCAS_NAO = ("nc", "nd", "non-commercial", "noncommercial", "noderivs", "fair use")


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


def fmt(txt):
    t = html.escape(str(txt))
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\*(.+?)\*", r'<span class="am">\1</span>', t)
    t = re.sub(r"\[\[(.+?)\]\]", r'<span class="ci">\1</span>', t)
    return t.replace("\n", "<br>")


def asset(nome):
    return (ASSETS / nome).as_uri()


def tamanho_titulo(texto, base):
    """Diminui o título conforme o comprimento, para nunca estourar."""
    n = len(re.sub(r"[*\[\]]", "", texto))
    for limite, fator in ((22, 1.0), (34, .88), (48, .76), (64, .66), (999, .58)):
        if n <= limite:
            return int(base * fator)


# ---------------- fotos ----------------

def baixar(url):
    CACHE_FOTOS.mkdir(exist_ok=True)
    ext = Path(urllib.parse.urlparse(url).path).suffix.lower() or ".jpg"
    destino = CACHE_FOTOS / (hashlib.sha1(url.encode()).hexdigest()[:16] + ext)
    if not destino.exists():
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        import time
        for tentativa in range(6):
            try:
                destino.write_bytes(urllib.request.urlopen(req, timeout=60).read())
                break
            except urllib.error.HTTPError as e:
                if e.code != 429 or tentativa == 5:
                    raise
                time.sleep(20 * (tentativa + 1))  # Commons limita pedidos: espera e tenta de novo
    return destino


def foto_commons(nome):
    nome = nome if nome.startswith("File:") else "File:" + nome
    q = urllib.parse.urlencode({"action": "query", "titles": nome, "prop": "imageinfo", "format": "json",
                                "iiprop": "url|extmetadata", "iiurlwidth": "1920"})
    req = urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + q, headers={"User-Agent": UA})
    import time
    meta_cache = CACHE_FOTOS / "meta-commons.json"
    try:
        guardado = json.loads(meta_cache.read_text())
    except Exception:
        guardado = {}
    if nome in guardado:
        return Path(guardado[nome][0]), guardado[nome][1]
    for tentativa in range(8):
        try:
            dados = json.load(urllib.request.urlopen(req, timeout=30))
            break
        except urllib.error.HTTPError as e:
            if e.code != 429 or tentativa == 7:
                raise
            time.sleep(20 * (tentativa + 1))
    pagina = next(iter(dados["query"]["pages"].values()))
    if "imageinfo" not in pagina:
        raise SystemExit(f"Foto não encontrada na Commons: {nome}")
    info = pagina["imageinfo"][0]
    meta = info.get("extmetadata", {})
    lic = re.sub("<[^>]+>", "", meta.get("LicenseShortName", {}).get("value", "")).strip()
    autor = re.sub(r"\s+", " ", re.sub("<[^>]+>", "", meta.get("Artist", {}).get("value", ""))).strip()[:50]
    l = lic.lower()
    if not any(k in l for k in LICENCAS_OK) or any(k in l.replace("by-sa", "") for k in LICENCAS_NAO):
        raise SystemExit(f"Licença não serve para uso comercial: {nome} ({lic})")
    caminho, credito = baixar(info["thumburl"]), f"Foto: {autor or 'autor na Commons'} · {lic} · Wikimedia Commons"
    guardado[nome] = [str(caminho), credito]
    CACHE_FOTOS.mkdir(exist_ok=True)
    meta_cache.write_text(json.dumps(guardado))
    return caminho, credito


def resolver_foto(f, creditos):
    if not f:
        return None
    if f.get("commons"):
        caminho, credito = foto_commons(f["commons"])
    elif f.get("url"):
        caminho, credito = baixar(f["url"]), f.get("credito", "")
        if not credito:
            raise SystemExit(f"Foto sem crédito: {f['url']}")
    else:
        caminho = Path(f["arquivo"]).expanduser()
        if not caminho.is_absolute():
            caminho = (AQUI / caminho).resolve()
        credito = f.get("credito", "")
    if credito and credito not in creditos:
        creditos.append(credito)
    return {"uri": caminho.as_uri(), "credito": credito, "pos": f.get("posicao", "center")}


def img(foto, cls="", estilo=""):
    if not foto:
        return ""
    cred = f'<span class="cred">{html.escape(foto["credito"])}</span>' if foto["credito"] else ""
    return (f'<div class="ph {cls}" style="{estilo}"><img src="{foto["uri"]}" '
            f'style="object-position:{foto["pos"]}">{cred}</div>')


def drone(nome, cls="drone"):
    arq = {"spray": "drone-spray.png", "lateral": "drone-lateral.png"}.get(nome)
    return f'<img class="{cls}" src="{asset(arq)}">' if arq else ""


# ---------------- peças comuns ----------------

def progresso(i, total):
    return '<div class="prog">' + "".join(
        f'<i class="{"on" if k == i else ("ok" if k < i else "")}"></i>' for k in range(1, total + 1)) + "</div>"


def serie(p):
    return f'<div class="serie"><span></span>{fmt(p.get("serie", "Rio em Dados"))}</div>'


def chips(itens):
    if not itens:
        return ""
    return '<ul class="chips">' + "".join(f"<li>{fmt(t)}</li>" for t in itens) + "</ul>"


def fonte(s):
    return f'<p class="fonte">Fonte: {fmt(s["fonte"])}</p>' if s.get("fonte") else ""


# ---------------- tipos de slide ----------------

def slide_capa(s, i, total, foto, p):
    t = tamanho_titulo(s["titulo"], 150)
    visual = img(foto, "capa-ph") if foto else drone(s.get("drone", "lateral"), "drone capa-drone")
    return f'''
<section class="capa">
  {visual}
  <div class="veu"></div>
  {progresso(i, total)}
  <div class="capa-txt">
    {serie(p)}
    <h1 style="font-size:{t}px">{fmt(s["titulo"])}</h1>
    {f'<p class="sub">{fmt(s["sub"])}</p>' if s.get("sub") else ""}
  </div>
  <div class="arrasta">{fmt(s.get("botao", "Arrasta"))} <b>&rarr;</b></div>
</section>'''


def slide_foto(s, i, total, foto, p):
    t = tamanho_titulo(s["titulo"], 104)
    return f'''
<section class="sfoto">
  {img(foto, "topo-ph")}
  <div class="veu2"></div>
  {progresso(i, total)}
  <div class="baixo">
    {f'<div class="kick">{fmt(s["kicker"])}</div>' if s.get("kicker") else ""}
    <h2 style="font-size:{t}px">{fmt(s["titulo"])}</h2>
    {f'<p class="corpo">{fmt(s["texto"])}</p>' if s.get("texto") else ""}
    {chips(s.get("chips"))}
    {fonte(s)}
  </div>
</section>'''


def slide_dado(s, i, total, foto, p):
    num = re.sub(r"[*\[\]]", "", str(s["numero"]))
    tam = max(150, min(330, int(1500 / max(len(num), 3))))
    fundo = img(foto, "fundo-ph") if foto else ""
    return f'''
<section class="dado {"com-foto" if foto else ""}">
  {fundo}
  {progresso(i, total)}
  {f'<div class="kick">{fmt(s["kicker"])}</div>' if s.get("kicker") else ""}
  {f'<h2 class="pre">{fmt(s["titulo"])}</h2>' if s.get("titulo") else ""}
  <div class="big" style="font-size:{tam}px">{fmt(s["numero"])}</div>
  <p class="big-leg">{fmt(s.get("legenda", ""))}</p>
  {f'<p class="corpo">{fmt(s["texto"])}</p>' if s.get("texto") else ""}
  {fonte(s)}
</section>'''


def slide_barras(s, i, total, foto, p):
    itens = s["itens"]
    maior = max(float(x["valor"]) for x in itens)
    linhas = ""
    for x in itens:
        larg = max(6, float(x["valor"]) / maior * 100)
        cls = "dest" if x.get("destaque") else ""
        val = x.get("rotulo_valor", f'{x["valor"]:g}'.replace(".", ",") + s.get("unidade", ""))
        det = f"<small>{fmt(x['detalhe'])}</small>" if x.get("detalhe") else ""
        linhas += (f'<div class="barra {cls}"><div class="rot">{fmt(x["rotulo"])}{det}</div>'
                   f'<div class="trilho"><div class="enche" style="width:{larg * .78:.1f}%"></div>'
                   f'<span class="val">{fmt(val)}</span></div></div>')
    t = tamanho_titulo(s["titulo"], 96)
    return f'''
<section class="barras">
  {progresso(i, total)}
  {f'<div class="kick">{fmt(s["kicker"])}</div>' if s.get("kicker") else ""}
  <h2 style="font-size:{t}px">{fmt(s["titulo"])}</h2>
  <div class="grafico">{linhas}</div>
  {f'<p class="corpo nota">{fmt(s["texto"])}</p>' if s.get("texto") else ""}
  {fonte(s)}
</section>'''


def slide_texto(s, i, total, foto, p):
    t = tamanho_titulo(s["titulo"], 110)
    return f'''
<section class="texto">
  {progresso(i, total)}
  {f'<div class="kick">{fmt(s["kicker"])}</div>' if s.get("kicker") else ""}
  <h2 style="font-size:{t}px">{fmt(s["titulo"])}</h2>
  {f'<p class="corpo">{fmt(s["texto"])}</p>' if s.get("texto") else ""}
  {chips(s.get("chips"))}
  {img(foto, "meio-ph") if foto else drone(s.get("drone", ""), "drone fill")}
  {fonte(s)}
</section>'''


def slide_comparacao(s, i, total, fotos, p):
    fa, fb = fotos

    def lado(l, f, cls):
        itens = "".join(f"<li>{fmt(t)}</li>" for t in l.get("itens", []))
        return (f'<div class="lado {cls}">{img(f, "lado-ph")}<div class="lado-txt"><span class="etq">'
                f'{fmt(l["rotulo"])}</span><ul>{itens}</ul></div></div>')
    t = tamanho_titulo(s["titulo"], 96)
    return f'''
<section class="comparacao">
  {progresso(i, total)}
  <h2 style="font-size:{t}px">{fmt(s["titulo"])}</h2>
  <div class="lados">{lado(s["a"], fa, "a")}{lado(s["b"], fb, "b")}</div>
</section>'''


def slide_cta(s, i, total, foto, p):
    t = tamanho_titulo(s["titulo"], 120)
    acoes = "".join(f'<div class="acao"><b>{fmt(a[0])}</b><span>{fmt(a[1])}</span></div>'
                    for a in s.get("acoes", []))
    assinatura = s.get("assinatura", "Todo dia um dado sobre o Rio, prédios e drones")
    return f'''
<section class="cta">
  {img(foto, "fundo-ph") if foto else ""}
  {progresso(i, total)}
  <h2 style="font-size:{t}px">{fmt(s["titulo"])}</h2>
  {f'<p class="sub">{fmt(s["sub"])}</p>' if s.get("sub") else ""}
  <div class="acoes">{acoes}</div>
  <div class="assina"><img src="{asset("logo-dark.png")}"><span>{fmt(assinatura)}</span></div>
</section>'''


TIPOS = {"capa": slide_capa, "foto": slide_foto, "dado": slide_dado, "barras": slide_barras,
         "texto": slide_texto, "comparacao": slide_comparacao, "cta": slide_cta}


def css():
    return f'''
@font-face {{ font-family: "SC"; src: url("{asset("SairaCondensed-800.woff2")}") format("woff2"); font-weight: 800; }}
@font-face {{ font-family: "SC"; src: url("{asset("SairaCondensed-700.woff2")}") format("woff2"); font-weight: 700; }}
@font-face {{ font-family: "Plex"; src: url("{asset("plex-latin.woff2")}") format("woff2"); font-weight: 100 700; }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: {FUNDO}; }}
section {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; color: #fff; padding: 92px 80px 70px;
  font-family: "Plex", Arial, sans-serif; font-weight: 500; background: {FUNDO};
  display: flex; flex-direction: column; }}
section > * {{ flex: none; position: relative; z-index: 2; }}
.am {{ color: {AMARELO}; }}
.ci {{ color: {CIANO}; }}
b {{ font-weight: 700; }}
h1, h2 {{ font-family: "SC"; font-weight: 800; line-height: .92; letter-spacing: -.01em; }}
.sub {{ font-size: 38px; line-height: 1.3; margin-top: 24px; color: rgba(255,255,255,.86); max-width: 900px; }}
.corpo {{ font-size: 39px; line-height: 1.38; margin-top: 30px; color: rgba(255,255,255,.86); max-width: 920px; }}
.corpo b {{ color: #fff; }}
.kick {{ font-family: "Plex"; font-weight: 700; font-size: 26px; letter-spacing: .16em; text-transform: uppercase;
  color: {CIANO}; margin-bottom: 18px; }}
.fonte {{ margin-top: auto; padding-top: 24px; font-size: 21px; color: rgba(255,255,255,.5); }}

.prog {{ position: absolute !important; left: 80px; right: 80px; top: 44px; display: flex; gap: 8px; z-index: 5 !important; }}
.prog i {{ flex: 1; height: 5px; border-radius: 3px; background: rgba(255,255,255,.22); }}
.prog i.ok {{ background: rgba(255,255,255,.6); }}
.prog i.on {{ background: {AMARELO}; }}

.ph {{ overflow: hidden; }}
.ph img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
.ph .cred {{ position: absolute; right: 14px; bottom: 12px; font-size: 16px; color: rgba(255,255,255,.85);
  background: rgba(0,0,0,.45); padding: 4px 10px; border-radius: 6px; max-width: 94%; z-index: 3; }}

.capa {{ justify-content: flex-end; padding-bottom: 150px; }}
.capa .capa-ph {{ position: absolute !important; left: 0; top: 0; width: 100%; height: 860px; z-index: 0 !important; }}
.capa .capa-ph .cred {{ top: 70px; bottom: auto; }}
.capa .veu {{ position: absolute !important; inset: 0; z-index: 1 !important;
  background: linear-gradient(180deg, rgba(7,17,31,.55) 0%, rgba(7,17,31,0) 16%, rgba(7,17,31,0) 36%,
    rgba(7,17,31,.78) 54%, {FUNDO} 64%); }}
.capa-drone {{ position: absolute !important; z-index: 0 !important; width: 980px; left: 50px; top: 150px; }}
.serie {{ display: inline-flex; align-items: center; gap: 14px; font-weight: 700; font-size: 28px; letter-spacing: .14em;
  text-transform: uppercase; color: {AMARELO}; margin-bottom: 26px; }}
.serie span {{ width: 16px; height: 16px; border-radius: 50%; background: {AMARELO}; box-shadow: 0 0 18px {AMARELO}; }}
.capa h1 {{ max-width: 940px; text-shadow: 0 4px 30px rgba(0,0,0,.35); }}
.arrasta {{ position: absolute !important; right: 80px; bottom: 64px; font-weight: 700; font-size: 30px; color: {FUNDO};
  background: {AMARELO}; padding: 14px 30px; border-radius: 40px; }}

.sfoto {{ justify-content: flex-end; }}
.sfoto .topo-ph {{ position: absolute !important; left: 0; top: 0; width: 100%; height: 780px; z-index: 0 !important; }}
.sfoto .topo-ph .cred {{ top: 70px; bottom: auto; }}
.sfoto .veu2 {{ position: absolute !important; inset: 0; z-index: 1 !important;
  background: linear-gradient(180deg, rgba(7,17,31,.5) 0%, rgba(7,17,31,0) 14%, rgba(7,17,31,0) 40%, {FUNDO} 58%); }}
.sfoto .baixo {{ display: flex; flex-direction: column; }}
.sfoto .fonte {{ margin-top: 20px; }}

.dado {{ justify-content: center; }}
.dado .pre {{ font-size: 72px; color: rgba(255,255,255,.92); max-width: 900px; }}
.dado .big {{ font-family: "SC"; font-weight: 800; line-height: .86; color: {AMARELO}; margin-top: 30px; letter-spacing: -.02em; }}
.dado .big-leg {{ font-family: "SC"; font-weight: 700; font-size: 58px; line-height: 1; margin-top: 12px; }}
.dado .fonte {{ position: absolute !important; left: 80px; right: 80px; bottom: 60px; }}
.dado.com-foto .fundo-ph {{ position: absolute !important; inset: 0; z-index: 0 !important; opacity: .55; }}
.dado.com-foto::after {{ content: ""; position: absolute; inset: 0; z-index: 1;
  background: linear-gradient(90deg, rgba(7,17,31,.96) 30%, rgba(7,17,31,.55) 75%, rgba(7,17,31,.25) 100%); }}

.barras h2 {{ max-width: 920px; }}
.grafico {{ margin-top: 40px; display: flex; flex-direction: column; justify-content: space-evenly; flex: 1 1 0 !important; min-height: 0; }}
.barra {{ display: grid; grid-template-columns: 300px 1fr; align-items: center; gap: 22px; }}
.barra .rot {{ font-size: 33px; font-weight: 700; line-height: 1.12; }}
.barra .rot small {{ display: block; font-size: 24px; font-weight: 500; color: rgba(255,255,255,.55); margin-top: 4px; }}
.trilho {{ position: relative; height: 92px; display: flex; align-items: center; }}
.enche {{ height: 100%; border-radius: 6px; background: rgba(255,255,255,.22); }}
.barra.dest .enche {{ background: {AMARELO}; }}
.val {{ font-family: "SC"; font-weight: 800; font-size: 54px; margin-left: 14px; white-space: nowrap; }}
.barra.dest .val {{ color: {AMARELO}; }}
.nota {{ font-size: 32px; }}

.texto {{ padding-top: 130px; }}
.texto h2 {{ max-width: 920px; }}
.chips {{ list-style: none; margin-top: 36px; display: flex; flex-direction: column; gap: 18px; }}
.chips li {{ font-size: 37px; font-weight: 700; padding-left: 46px; position: relative; line-height: 1.25; }}
.chips li::before {{ content: ""; position: absolute; left: 0; top: 14px; width: 22px; height: 22px; border-radius: 4px;
  background: {AMARELO}; }}
.texto .meio-ph {{ position: relative; margin-top: 40px; flex: 1 1 0 !important; min-height: 0; border-radius: 18px; }}
.drone.fill {{ flex: 1 1 0 !important; min-height: 0; width: 100%; object-fit: contain; margin-top: 30px; }}

.comparacao {{ padding-top: 130px; }}
.lados {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 44px; flex: 1 1 0 !important; min-height: 0; }}
.lado {{ position: relative; border-radius: 20px; overflow: hidden; background: #0E1C31; }}
.lado-ph {{ position: absolute; inset: 0; }}
.lado-ph .cred {{ top: 12px; bottom: auto; right: 10px; font-size: 13px; }}
.lado-txt {{ position: absolute; left: 0; right: 0; bottom: 0; padding: 120px 26px 26px; z-index: 2;
  background: linear-gradient(180deg, rgba(7,17,31,0), rgba(7,17,31,.92) 45%); }}
.etq {{ display: inline-block; font-family: "SC"; font-weight: 800; font-size: 46px; padding: 2px 16px; border-radius: 8px;
  background: rgba(255,255,255,.16); }}
.lado.b .etq {{ background: {AMARELO}; color: {FUNDO}; }}
.lado ul {{ list-style: none; margin-top: 16px; }}
.lado li {{ font-size: 30px; font-weight: 700; line-height: 1.25; padding: 6px 0; }}

.cta {{ justify-content: center; }}
.cta .fundo-ph {{ position: absolute !important; inset: 0; z-index: 0 !important; opacity: .35; }}
.cta::after {{ content: ""; position: absolute; inset: 0; z-index: 1; background: linear-gradient(180deg, rgba(7,17,31,.5), rgba(7,17,31,.92) 60%); }}
.cta h2 {{ max-width: 920px; }}
.acoes {{ margin-top: 50px; display: flex; flex-direction: column; gap: 18px; }}
.acao {{ display: flex; align-items: center; gap: 22px; padding: 22px 26px; border-radius: 16px; background: rgba(255,255,255,.07);
  border: 2px solid rgba(255,255,255,.12); }}
.acao b {{ font-family: "SC"; font-size: 46px; color: {AMARELO}; min-width: 170px; }}
.acao span {{ font-size: 31px; font-weight: 600; line-height: 1.25; }}
.assina {{ position: absolute !important; left: 80px; right: 80px; bottom: 60px; display: flex; align-items: center; gap: 26px;
  padding-top: 26px; border-top: 2px solid rgba(255,255,255,.12); }}
.assina img {{ height: 54px; }}
.assina span {{ font-size: 24px; color: rgba(255,255,255,.7); line-height: 1.3; }}
'''


def renderizar(html_doc, destino, tmp):
    arq = Path(tmp) / (destino.stem + ".html")
    arq.write_text(html_doc, encoding="utf-8")
    subprocess.run(
        [*chrome_cmd(tmp), "--force-device-scale-factor=2", f"--window-size={W},{H}", "--virtual-time-budget=5000",
         f"--screenshot={destino}", arq.as_uri()],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )


def fazer_previa(pasta, n):
    """Folha com todos os slides (previa.jpg; previa.png se não houver ffmpeg)."""
    cols = 5 if n > 6 else n
    linhas = -(-n // cols)
    if Path(FFMPEG).exists():
        subprocess.run(
            [FFMPEG, "-y", "-loglevel", "error", "-framerate", "1", "-i", str(pasta / "slide-%02d.png"),
             "-vf", f"scale=432:540,pad=444:552:6:6:color=white,tile={cols}x{linhas}:color=white",
             "-frames:v", "1", "-q:v", "3", str(pasta / "previa.jpg")],
            check=True,
        )
        return
    cels = "".join(f'<img src="{(pasta / f"slide-{i:02d}.png").as_uri()}">' for i in range(1, n + 1))
    doc = (f"<html><style>body{{margin:0;background:#fff;display:grid;grid-template-columns:repeat({cols},432px);"
           f"gap:12px;padding:6px}}img{{width:432px;height:540px}}</style><body>{cels}</body></html>")
    with tempfile.TemporaryDirectory() as tmp:
        h = Path(tmp) / "p.html"
        h.write_text(doc, encoding="utf-8")
        subprocess.run([*chrome_cmd(tmp), f"--window-size={cols * 444 + 12},{linhas * 552 + 12}",
                        "--virtual-time-budget=4000", f"--screenshot={pasta / 'previa.png'}", h.as_uri()],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def gerar(pauta_path, icloud=False, hoje=False):
    pauta_path = Path(pauta_path).resolve()
    p = json.loads(pauta_path.read_text(encoding="utf-8"))
    slides = p["slides"]
    if not 3 <= len(slides) <= 10:
        raise SystemExit("O carrossel precisa ter de 3 a 10 slides.")
    pasta = SAIDAS / pauta_path.stem
    if pasta.exists():
        shutil.rmtree(pasta)
    pasta.mkdir(parents=True)
    estilo = css()
    creditos = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, s in enumerate(slides, 1):
            if s["tipo"] == "comparacao":
                foto = (resolver_foto(s["a"].get("foto"), creditos), resolver_foto(s["b"].get("foto"), creditos))
            else:
                foto = resolver_foto(s.get("foto"), creditos)
            corpo = TIPOS[s["tipo"]](s, i, len(slides), foto, p)
            doc = (f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><style>{estilo}</style>'
                   f'<body>{corpo}</body></html>')
            renderizar(doc, pasta / f"slide-{i:02d}.png", tmp)
    fazer_previa(pasta, len(slides))

    tags = " ".join("#" + h.lstrip("#") for h in p.get("hashtags", []))
    (pasta / "legenda.txt").write_text(p["legenda"].strip() + "\n\n" + tags + "\n", encoding="utf-8")
    m = p.get("musica", {})
    (pasta / "musica.txt").write_text(
        f"Clima: {m.get('clima', '')}\nSugestões para buscar no Instagram: {', '.join(m.get('busca', []))}\n",
        encoding="utf-8",
    )
    if creditos:
        (pasta / "creditos.txt").write_text("\n".join(creditos) + "\n", encoding="utf-8")
    if p.get("fontes"):
        (pasta / "fontes.txt").write_text("\n".join(p["fontes"]) + "\n", encoding="utf-8")
    shutil.copy(pauta_path, pasta / "pauta.json")
    if icloud and ICLOUD.parent.exists():
        dest = ICLOUD / pasta.name
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(pasta, dest, ignore=shutil.ignore_patterns("pauta.json"))
    if hoje == "nuvem":
        preparar_hoje(pasta, AQUI.parent / "hoje")
    elif hoje and ICLOUD.parent.exists():
        preparar_hoje(pasta)
    print(f"Pronto: {pasta}")
    return pasta


def para_jpg(png, jpg):
    """PNG em 2x -> JPG 1080x1350 nitido (Lanczos, qualidade 95, cor sem subamostragem)."""
    try:
        from PIL import Image
        Image.open(png).convert("RGB").resize((W, H), Image.LANCZOS).save(
            jpg, quality=95, subsampling=0, optimize=True)
        return
    except ImportError:
        pass
    if Path(FFMPEG).exists():
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(png), "-vf", f"scale={W}:{H}:flags=lanczos",
                        "-pix_fmt", "yuvj444p", "-q:v", "1", str(jpg)], check=True)
    elif shutil.which("sips"):
        subprocess.run(["sips", "-z", str(H), str(W), "-s", "format", "jpeg", "-s", "formatOptions", "95",
                        str(png), "--out", str(jpg)], check=True, capture_output=True)
    else:
        shutil.copy(png, jpg.with_suffix(".png"))


def preparar_hoje(pasta, destino=None):
    """Pasta fixa HOJE com os slides em JPG, a legenda e a lista de arquivos,
    para o atalho do iPhone pegar sem precisar saber o nome do post.
    No Mac: iCloud Drive/RJ VANT Instagram/HOJE. Na nuvem: ../hoje (vai para o GitHub)."""
    hoje = Path(destino) if destino else ICLOUD / "HOJE"
    if hoje.exists():
        shutil.rmtree(hoje)
    hoje.mkdir(parents=True)
    for png in sorted(pasta.glob("slide-*.png")):
        para_jpg(png, hoje / (png.stem + ".jpg"))
    for nome in ("legenda.txt", "musica.txt"):
        shutil.copy(pasta / nome, hoje / nome)
    (hoje / "post.txt").write_text(pasta.name + "\n", encoding="utf-8")
    imagens = sorted(p.name for p in hoje.glob("slide-*.*"))
    # Endereços completos: o atalho do iPhone baixa um por um, nesta ordem.
    (hoje / "slides.txt").write_text("\n".join(URL_HOJE + n for n in imagens), encoding="utf-8")
    return hoje


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        raise SystemExit(__doc__)
    for arq in args:
        gerar(arq, icloud="--icloud" in sys.argv,
              hoje="nuvem" if "--nuvem" in sys.argv else "--hoje" in sys.argv)
