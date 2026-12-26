"""Local HTTP server for the raugen-color Next.js studio."""

from __future__ import annotations

import io
import json
import mimetypes
import tempfile
import threading
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from raugen_color.colors import HARMONIES, cmyk, contrast, from_cmyk, from_hsv, hsv, rgb, to_hex, wcag
from raugen_color.engine import Engine, palette_text, render_collage, render_gradient, render_palette
from raugen_color.model import TOOLS, StudioError

PRODUCT = "raugen-color"
DEFAULT_PORT = 8773
SAVED_PATH = Path.home() / ".config" / "raugen-color" / "palettes.json"


def web_directory() -> Path:
    packaged = Path(__file__).resolve().parent / "web"
    if (packaged / "index.html").is_file():
        return packaged
    built = Path(__file__).resolve().parents[1] / "studio" / "out"
    if (built / "index.html").is_file():
        return built
    raise StudioError("The studio UI is missing. Build it with npm run build --prefix studio.")


def _json(data) -> bytes:
    return json.dumps(data).encode("utf-8")


def _parse_multipart(handler: BaseHTTPRequestHandler) -> tuple[dict[str, str], list[tuple[str, bytes]]]:
    content_type = handler.headers.get("Content-Type", "")
    if "boundary=" not in content_type:
        raise StudioError("Expected a file upload.")
    boundary = content_type.split("boundary=", 1)[1].strip().encode("utf-8")
    length = int(handler.headers.get("Content-Length", "0"))
    if length <= 0 or length > 80_000_000:
        raise StudioError("The upload is empty or too large.")
    body = handler.rfile.read(length)
    fields: dict[str, str] = {}
    files: list[tuple[str, bytes]] = []
    for part in body.split(b"--" + boundary):
        if not part or part.startswith(b"--"):
            continue
        header, sep, data = part.partition(b"\r\n\r\n")
        if not sep:
            continue
        data = data.rstrip(b"\r\n")
        disposition = ""
        for line in header.decode("utf-8", "replace").split("\r\n"):
            if line.lower().startswith("content-disposition:"):
                disposition = line
        name = ""
        filename = ""
        for item in disposition.split(";"):
            item = item.strip()
            if item.startswith("name="):
                name = item.split("=", 1)[1].strip('"')
            elif item.startswith("filename="):
                filename = item.split("=", 1)[1].strip('"')
        if filename:
            files.append((Path(filename).name, data))
        elif name:
            fields[name] = data.decode("utf-8", "replace")
    return fields, files


def _png(image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


class StudioApp:
    def __init__(self, saved_path: str | Path | None = None) -> None:
        self.engine = Engine(saved_path=saved_path or SAVED_PATH)
        self.lock = threading.Lock()
        self.folder = Path(tempfile.mkdtemp(prefix="raugen-color-"))
        self.query = ""
        self.category = ""
        self.picked: str | None = None
        self.revision = 0

    def save_upload(self, name: str, data: bytes) -> Path:
        safe = Path(name).name or "photo.png"
        path = self.folder / safe
        stem, suffix = path.stem, path.suffix
        index = 1
        while path.exists():
            path = self.folder / f"{stem}-{index}{suffix}"
            index += 1
        path.write_bytes(data)
        return path

    def state(self) -> dict:
        palette = self.engine.palette
        categories, library = ([], [])
        if palette.tool_id in {"popular-colors", "popular-color-palettes", "popular-color-gradient"}:
            categories, library = self.engine.search_library(self.query, self.category)
        photo = self.engine.photo
        score = contrast(palette.colors[0], palette.colors[1]) if len(palette.colors) >= 2 else 0.0
        current = palette.colors[palette.focus]
        return {
            "tool": palette.tool_id,
            "tools": TOOLS,
            "colors": palette.colors,
            "focus": palette.focus,
            "base_hue": round(hsv(palette.colors[0])[0]),
            "mode": palette.mode,
            "angle": palette.angle,
            "stops": palette.positions(),
            "vision": {mode: self.engine.vision_preview(mode) for mode in ("Protan", "Deutan", "Tritan")},
            "radial": palette.radial,
            "amount": palette.amount,
            "position": palette.position,
            "css": palette.css(),
            "harmonies": list(HARMONIES),
            "photo": Path(self.engine.photo_path).name if self.engine.photo_path else None,
            "photo_size": list(photo.size) if photo is not None else None,
            "saved": self.engine.saved,
            "query": self.query,
            "category": self.category,
            "categories": categories,
            "library": library[:80],
            "picked": self.picked,
            "values": {
                "hex": current,
                "rgb": rgb(current),
                "hsv": [round(item, 1) for item in hsv(current)],
                "cmyk": [round(item, 1) for item in cmyk(current)],
            },
            "contrast": {"score": round(score, 2), **wcag(score)} if palette.tool_id == "color-contrast-checker" else None,
            "pantone": self.engine.nearest_pantone() if palette.convert else [],
            "revision": self.revision,
        }

    def open_files(self, files: list[tuple[str, bytes]]) -> dict:
        if not files:
            raise StudioError("Choose a photo to open.")
        path = self.save_upload(files[0][0], files[0][1])
        self.engine.load_photo(path)
        self.picked = None
        self.revision += 1
        return self.state()

    def action(self, payload: dict) -> dict:
        op = payload.get("op")
        engine = self.engine
        if op == "select_tool":
            engine.select_tool(str(payload.get("id") or ""))
            self.query = ""
            self.category = ""
        elif op == "focus":
            engine.focus(int(payload.get("index") or 0))
        elif op == "edit":
            engine.edit(int(payload.get("index") if payload.get("index") is not None else engine.palette.focus), str(payload.get("color") or ""))
        elif op == "replace_text":
            engine.replace_text(str(payload.get("text") or ""))
        elif op == "add":
            engine.add()
        elif op == "remove":
            engine.remove(payload.get("index"))
        elif op == "move":
            engine.move(int(payload.get("offset") or 0), payload.get("index"))
        elif op == "shuffle":
            engine.shuffle()
        elif op == "reset":
            engine.reset()
        elif op == "generate":
            engine.generate(payload.get("base"))
        elif op == "set_mode":
            engine.set_mode(str(payload.get("mode") or "Analogous"))
        elif op == "set_hue":
            engine.set_hue(float(payload.get("hue") or 0))
        elif op == "set_steps":
            engine.set_steps(int(payload.get("count") or 5))
        elif op == "set_amount":
            engine.set_amount(int(payload.get("value") or 5))
        elif op == "set_position":
            engine.set_position(str(payload.get("value") or "Bottom"))
        elif op == "set_stops":
            engine.set_stops(payload.get("positions"))
        elif op == "set_angle":
            engine.set_angle(int(payload.get("value", 115)))
        elif op == "set_radial":
            engine.set_radial(bool(payload.get("radial")))
        elif op == "apply_library":
            engine.apply_library_colors([str(item) for item in payload.get("colors") or []])
        elif op == "search":
            self.query = str(payload.get("query") or "")
            self.category = str(payload.get("category") or "")
        elif op == "sample":
            color = engine.sample(float(payload.get("x") or 0), float(payload.get("y") or 0))
            if color:
                self.picked = color
                engine.edit(engine.palette.focus, color)
        elif op == "extract":
            engine.extract_palette(int(payload.get("count") or engine.palette.amount))
        elif op == "save":
            engine.save_palette()
        elif op == "load_saved":
            engine.load_saved([str(item) for item in payload.get("colors") or []])
        elif op == "delete_saved":
            engine.delete_saved(int(payload.get("row") or 0))
        elif op == "set_rgb":
            engine.edit(engine.palette.focus, to_hex([float(payload.get("r") or 0), float(payload.get("g") or 0), float(payload.get("b") or 0)]))
        elif op == "set_hsv":
            engine.edit(engine.palette.focus, from_hsv(float(payload.get("h") or 0), float(payload.get("s") or 0), float(payload.get("v") or 0)))
        elif op == "set_cmyk":
            engine.edit(
                engine.palette.focus,
                from_cmyk([float(payload.get("c") or 0), float(payload.get("m") or 0), float(payload.get("y") or 0), float(payload.get("k") or 0)]),
            )
        else:
            raise StudioError("Unknown studio action.")
        self.revision += 1
        return self.state()

    def photo_png(self) -> bytes:
        if self.engine.photo is None:
            raise StudioError("Open a photo first.")
        return _png(self.engine.photo.convert("RGBA"))

    def preview_png(self) -> bytes:
        palette = self.engine.palette
        if palette.tool_id == "palette-collage-maker" and self.engine.photo is not None:
            image = render_collage(self.engine.photo, palette.colors, palette.position)
        elif palette.gradient:
            image = render_gradient(palette.colors, palette.angle, palette.radial, 960, 540, palette.stops)
        else:
            image = render_palette(palette.colors, 960, 540)
        return _png(image)

    def export_file(self, kind: str) -> tuple[Path, str]:
        if kind == "png":
            path = self.folder / "palette.png"
            self.engine.export_png(path)
            return path, "image/png"
        if kind == "csv":
            return self.engine.export_contrast(self.folder / "contrast.csv"), "text/csv; charset=utf-8"
        names = {"css": "CSS", "json": "JSON", "svg": "SVG", "tailwind": "Tailwind"}
        if kind not in names:
            raise StudioError("Unknown export.")
        suffix = ".css" if kind in {"css", "tailwind"} else f".{kind}"
        path = self.folder / f"palette{suffix}"
        path.write_text(palette_text(self.engine.colors, names[kind], self.engine.palette.css()), encoding="utf-8")
        mime = "image/svg+xml" if kind == "svg" else "text/plain; charset=utf-8"
        if kind == "json":
            mime = "application/json; charset=utf-8"
        return path, mime


def make_handler(app: StudioApp, port: int, web: Path):
    addresses = {f"127.0.0.1:{port}", f"localhost:{port}"}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            return

        def _host_ok(self) -> bool:
            hosts = self.headers.get_all("Host", [])
            return len(hosts) == 1 and hosts[0].lower() in addresses

        def _send(self, status: int, body: bytes, mime: str, filename: str | None = None) -> None:
            self.send_response(status)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            if filename:
                self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        def _error(self, status: int, message: str) -> None:
            self._send(status, _json({"error": message}), "application/json; charset=utf-8")

        def do_HEAD(self):
            self.do_GET()

        def do_GET(self):
            if not self._host_ok():
                return self._error(404, "Not found")
            parsed = urlparse(self.path)
            path = unquote(parsed.path)
            query = parse_qs(parsed.query)
            try:
                if path == "/api/app":
                    return self._send(200, _json({"product": PRODUCT, "port": port}), "application/json; charset=utf-8")
                if path == "/api/state":
                    with app.lock:
                        return self._send(200, _json(app.state()), "application/json; charset=utf-8")
                if path == "/api/photo":
                    with app.lock:
                        body = app.photo_png()
                    return self._send(200, body, "image/png")
                if path == "/api/preview":
                    with app.lock:
                        body = app.preview_png()
                    return self._send(200, body, "image/png")
                if path == "/api/export":
                    kind = (query.get("kind") or ["css"])[0]
                    with app.lock:
                        file_path, mime = app.export_file(kind)
                        body = file_path.read_bytes()
                    return self._send(200, body, mime, file_path.name)
                return self._static(path)
            except StudioError as exc:
                return self._error(400, str(exc))
            except Exception as exc:
                return self._error(500, str(exc))

        def do_POST(self):
            if not self._host_ok():
                return self._error(404, "Not found")
            path = unquote(urlparse(self.path).path)
            try:
                if path == "/api/open":
                    _fields, files = _parse_multipart(self)
                    with app.lock:
                        state = app.open_files(files)
                    return self._send(200, _json(state), "application/json; charset=utf-8")
                if path == "/api/action":
                    length = int(self.headers.get("Content-Length", "0"))
                    payload = json.loads(self.rfile.read(length) or b"{}")
                    with app.lock:
                        state = app.action(payload)
                    return self._send(200, _json(state), "application/json; charset=utf-8")
                return self._error(404, "Not found")
            except StudioError as exc:
                return self._error(400, str(exc))
            except Exception as exc:
                return self._error(500, str(exc))

        def _static(self, path: str) -> None:
            relative = "index.html" if path in {"", "/"} else path.lstrip("/")
            target = (web / relative).resolve()
            if not str(target).startswith(str(web.resolve())):
                return self._error(404, "Not found")
            if target.is_dir():
                target = target / "index.html"
            if not target.is_file():
                fallback = web / "index.html"
                if fallback.is_file() and not path.startswith("/api/"):
                    target = fallback
                else:
                    return self._error(404, "Not found")
            mime = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
            if target.suffix == ".js":
                mime = "text/javascript"
            self._send(200, target.read_bytes(), mime)

    return Handler


def serve(port: int = DEFAULT_PORT, saved_path: str | Path | None = None) -> ThreadingHTTPServer:
    web = web_directory().resolve()
    return ThreadingHTTPServer(("127.0.0.1", port), make_handler(StudioApp(saved_path), port, web))
