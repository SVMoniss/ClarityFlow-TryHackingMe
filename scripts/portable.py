"""Bundle built Vite assets into a portable offline studio."""
import re
import sys
from pathlib import Path
root = Path(__file__).resolve().parents[1] / "frontend/dist"
html = (root / "index.html").read_text()
def inline_script(match):
    code = (root / match[1].lstrip("/")).read_text().replace("</script", "<\\/script")
    return "<script type='module'>" + code + "</script>"
html = re.sub(r'<script[^>]+src="([^"]+)"[^>]*></script>', inline_script, html)
html = re.sub(r'<link[^>]+href="([^"]+\.css)"[^>]*>', lambda m: "<style>"+(root/m[1].lstrip("/")).read_text()+"</style>",html)
html = re.sub(r'<link rel="icon"[^>]*>',"",html)
Path(sys.argv[1]).write_text(html)
