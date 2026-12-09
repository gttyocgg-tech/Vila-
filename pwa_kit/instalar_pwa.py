"""Instala o PWA na Vila: rode dentro da pasta da Vila (onde fica app/index.html).
Copia manifest, sw.js e icones para app/ e liga tudo no index.html. Pode rodar mais de uma vez."""
import shutil, sys
from pathlib import Path
aqui = Path(__file__).parent
app = Path("app")
if not (app / "index.html").exists():
    sys.exit("Rode dentro da pasta da Vila (nao achei app/index.html).")
shutil.copy(aqui / "manifest.webmanifest", app)
shutil.copy(aqui / "sw.js", app)
shutil.copytree(aqui / "icons", app / "icons", dirs_exist_ok=True)
p = app / "index.html"
h = p.read_text(encoding="utf-8")
if "manifest.webmanifest" not in h:
    cab = ('<link rel="manifest" href="manifest.webmanifest">\n'
           '<meta name="theme-color" content="#080614">\n'
           '<meta name="mobile-web-app-capable" content="yes">\n'
           '<meta name="apple-mobile-web-app-capable" content="yes">\n'
           '<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">\n'
           '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n')
    h = h.replace("</head>", cab + "</head>", 1)
    reg = ("<script>if('serviceWorker' in navigator){"
           "navigator.serviceWorker.register('sw.js').catch(()=>{});}</script>\n")
    h = h.replace("</body>", reg + "</body>", 1)
    p.write_text(h, encoding="utf-8")
print("PWA instalado em app/. Reinicie a Vila e abra no celular.")
