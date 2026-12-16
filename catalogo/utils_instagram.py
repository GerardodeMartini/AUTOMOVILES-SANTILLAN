import re
import os
import subprocess
import urllib.request
import io
from PIL import Image
from django.core.files.base import ContentFile
from datetime import datetime

# Rutas estándar de Google Chrome en Windows y Linux
CHROME_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    os.path.expanduser(r"~\AppData\Local\Google\Chrome\Application\chrome.exe"),
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
]

MESES_ES = {
    1: "ENERO", 2: "FEBRERO", 3: "MARZO", 4: "ABRIL", 5: "MAYO", 6: "JUNIO",
    7: "JULIO", 8: "AGOSTO", 9: "SEPTIEMBRE", 10: "OCTUBRE", 11: "NOVIEMBRE", 12: "DICIEMBRE"
}

def obtener_ruta_chrome():
    for p in CHROME_PATHS:
        if os.path.exists(p):
            return p
    return None

def extraer_shortcode_instagram(url):
    """Extrae el shortcode de una URL de Instagram (p.ej. /p/Dfar1RGJR3U/)."""
    match = re.search(r'instagram\.com/(?:p|reel)/([A-Za-z0-9_-]+)', url)
    if match:
        return match.group(1)
    return None

def extraer_datos_post_instagram(post_url):
    """
    Descarga y procesa un posteo de Instagram de forma desatendida.
    Devuelve un diccionario con los datos listos para el modelo EntregaInstagram.
    """
    shortcode = extraer_shortcode_instagram(post_url)
    if not shortcode:
        raise ValueError("El enlace proporcionado no es un posteo válido de Instagram.")

    embed_url = f"https://www.instagram.com/p/{shortcode}/embed/captioned/"
    chrome_path = obtener_ruta_chrome()
    html = ""

    if chrome_path:
        try:
            res = subprocess.run(
                [chrome_path, "--headless=new", "--disable-gpu", "--dump-dom", embed_url],
                capture_output=True,
                text=True,
                encoding='utf-8',
                timeout=25
            )
            html = res.stdout or ""
        except Exception as e:
            print(f"Aviso: error ejecutando headless chrome: {e}")

    # Fallback si Chrome no devolvió HTML
    if not html or len(html) < 2000:
        try:
            req = urllib.request.Request(embed_url, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            })
            with urllib.request.urlopen(req, timeout=12) as response:
                html = response.read().decode('utf-8', errors='ignore')
        except Exception as e:
            print(f"Aviso: fallback urllib también falló: {e}")

    # 1. Extraer imagen en alta resolución
    img_url = None
    img_match = re.search(r'class="EmbeddedMediaImage"[^>]*src="([^"]+)"', html)
    if img_match:
        img_url = img_match.group(1).replace('&amp;', '&')
    else:
        # Fallback a imágenes scontent / fbcdn
        imgs = re.findall(r'<img[^>]+src="([^"]+)"', html)
        for im in imgs:
            if ('scontent' in im or 'fbcdn' in im) and '150x150' not in im and '48x48' not in im:
                img_url = im.replace('&amp;', '&')
                break

    if not img_url:
        raise ValueError("No se pudo extraer la imagen del posteo. Verificá que el posteo sea público.")

    # 2. Descargar la imagen y convertir a WebP
    req_img = urllib.request.Request(img_url, headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    })
    with urllib.request.urlopen(req_img, timeout=15) as resp:
        img_bytes = resp.read()

    # Convertir con Pillow a WebP optimizado (máx 720x900 para tarjetas 4:5)
    img_pil = Image.open(io.BytesIO(img_bytes))
    if img_pil.mode in ('RGBA', 'LA') or (img_pil.mode == 'P' and 'transparency' in img_pil.info):
        img_pil = img_pil.convert('RGB')
    img_pil.thumbnail((720, 900), Image.Resampling.LANCZOS)

    output_io = io.BytesIO()
    img_pil.save(output_io, format='WEBP', quality=80, method=6)
    webp_content = ContentFile(output_io.getvalue(), name=f"{shortcode}.webp")

    # 3. Extraer texto y epígrafe
    caption_match = re.search(r'class="Caption"[^>]*>(.*?)</div>', html, re.DOTALL)
    caption_clean = ""
    if caption_match:
        raw = caption_match.group(1)
        caption_clean = re.sub(r'<[^>]+>', ' ', raw)
        caption_clean = ' '.join(caption_clean.split())
    
    if not caption_clean:
        caption_clean = "¡Nueva entrega en Automóviles Santillán! Felicitaciones y muchas gracias por confiar en nosotros."

    # 4. Extraer hashtags o aplicar predeterminados
    hashtags_list = re.findall(r'#\w+', caption_clean)
    if hashtags_list:
        hashtags = ' '.join(hashtags_list[:6])
    else:
        hashtags = "#AutomovilesSantillan #Entrega #NuevosIngresos #QuemúQuemú"

    # 5. Fecha formateada (día y mes en español)
    ahora = datetime.now()
    fecha_texto = f"{ahora.day} DE {MESES_ES.get(ahora.month, 'RECIENTE')}"

    # Limpiar prefijo automovilessantillan si está duplicado
    if caption_clean.lower().startswith('automovilessantillan'):
        caption_clean = caption_clean[len('automovilessantillan'):].strip()

    return {
        "shortcode": shortcode,
        "url_post": f"https://www.instagram.com/p/{shortcode}/",
        "imagen_file": webp_content,
        "caption": caption_clean,
        "hashtags": hashtags,
        "fecha_texto": fecha_texto
    }

