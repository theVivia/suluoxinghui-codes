"""
UEG / 流浪地球 UI 可视化制作工作台本地服务。
纯 Python 标准库 + Pillow，运行即开浏览器：
    python server.py --port 8765
"""

from __future__ import annotations
import argparse
import io
import json
import mimetypes
import re
import shutil
import sys
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Dict, Any, List
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from generator.themes import THEMES
from generator.motion_lang import BOOT_MODES, EASING_CURVES, DEFAULT_MOTION, format_motion_dsl
from generator.texture_gen import render_machine_texture
from generator.java_codegen import (
    generate_machine_ui_spec_java,
    generate_machine_screen_java,
    generate_ueg_motion_java,
    generate_ueg_machine_screen_java,
    generate_ueg_primitives_java,
    generate_ueg_theme_java,
)
from generator.build_all import build_all, export_single
from generator.presets import write_all_presets, create_from_archetype
from generator.linter import lint_blueprint

WEB_DIR = ROOT / "web"
BLUEPRINTS_DIR = ROOT / "blueprints"
OUTPUT_DIR = ROOT / "output"

VALID_ID_RE = re.compile(r"^[a-z0-9_]{2,48}$")

ARCHETYPES: List[Dict[str, str]] = [
    {"id": "e1_single", "label": "E1 单路加工机 (Mk.I 1进1出 + 能量柱)", "theme": "e1_industrial"},
    {"id": "e2_dual", "label": "E2 双路并行机 (Mk.II 2进2出 + 能量柱)", "theme": "e2_electric"},
    {"id": "e3_triple", "label": "E3 三通道矩阵机 (Mk.III 3进3出垂直流)", "theme": "e3_nuclear"},
    {"id": "e4_penta", "label": "E4 五通道聚变阵列 (Mk.IV 5进5出垂直流)", "theme": "e4_fusion"},
    {"id": "e5_hepta", "label": "E5 七通道湮灭矩阵 (Mk.V 7进7出垂直流)", "theme": "e6_annihilation"},
    {"id": "e2_alloy", "label": "E1 三路合金炉 (3进1出汇流 + 能量柱)", "theme": "e1_industrial"},
    {"id": "e5_alloy", "label": "E5 七路终局合金炉 (7进1出蜂窝矩阵)", "theme": "e6_annihilation"},
    {"id": "e2_generator", "label": "E1 燃料发电机 (燃料槽 + 波形 + 能量柱)", "theme": "e1_industrial"},
    {"id": "e2_steam", "label": "E2 蒸汽发电机 (流体槽 + 汽轮机 + 能量柱)", "theme": "e2_electric"},
    {"id": "e2_aero", "label": "E1 无槽遥测发电机 (风力/气动波形)", "theme": "e1_industrial"},
    {"id": "blank", "label": "空白终端画布 (仅底框 + 玩家背包)", "theme": "e2_electric"},
]


def load_all_blueprints() -> list[Dict[str, Any]]:
    if not BLUEPRINTS_DIR.exists() or not any(BLUEPRINTS_DIR.glob("*.json")):
        write_all_presets(BLUEPRINTS_DIR, overwrite=False)
    items = []
    for p in sorted(BLUEPRINTS_DIR.glob("*.json")):
        try:
            items.append(json.loads(p.read_text(encoding="utf-8")))
        except Exception as exc:
            print(f"[WARN] Failed to load {p.name}: {exc}")
    items.sort(key=lambda b: (b.get("meta", {}).get("theme", "z"), b.get("meta", {}).get("serial", ""), b.get("meta", {}).get("id", "")))
    return items


def _plan_mod_sync(include_machines: bool = True, include_textures: bool = True) -> List[Dict[str, str]]:
    """计算从 output/ 同步到模组 src/ 的文件映射表（不触碰 Block/Screen 现有手写类）。"""
    plan: List[Dict[str, str]] = []
    out_tex_root = OUTPUT_DIR / "assets" / "annihilation" / "textures" / "gui"
    src_tex_root = REPO_ROOT / "src" / "main" / "resources" / "assets" / "annihilation" / "textures" / "gui"

    if include_textures and out_tex_root.exists():
        for src_file in sorted(out_tex_root.rglob("*.png")):
            rel = src_file.relative_to(out_tex_root)
            plan.append({"src": str(src_file), "dst": str(src_tex_root / rel), "rel": f"textures/gui/{rel.as_posix()}"})

    out_java_root = OUTPUT_DIR / "java" / "com" / "annihilation" / "client" / "ui"
    src_java_root = REPO_ROOT / "src" / "main" / "java" / "com" / "annihilation" / "client" / "ui"

    if out_java_root.exists():
        for src_file in sorted(out_java_root.glob("*.java")):
            plan.append({"src": str(src_file), "dst": str(src_java_root / src_file.name), "rel": f"client/ui/{src_file.name}"})
        if include_machines and (out_java_root / "machines").exists():
            for src_file in sorted((out_java_root / "machines").glob("*.java")):
                plan.append({"src": str(src_file), "dst": str(src_java_root / "machines" / src_file.name), "rel": f"client/ui/machines/{src_file.name}"})
    return plan


class WorkbenchHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        if args and len(args) >= 2 and str(args[1]).startswith(("4", "5")):
            super().log_message(format, *args)

    def _send_json(self, payload: Any, status: int = HTTPStatus.OK) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _send_bytes(
        self,
        data: bytes,
        content_type: str,
        status: int = HTTPStatus.OK,
        extra_headers: Dict[str, str] | None = None,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def _read_json_body(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/config":
            self._send_json({
                "themes": THEMES,
                "boot_modes": BOOT_MODES,
                "easing_curves": EASING_CURVES,
                "default_motion": DEFAULT_MOTION,
                "archetypes": ARCHETYPES,
                "blueprints": load_all_blueprints(),
                "output_dir": str(OUTPUT_DIR),
                "repo_root": str(REPO_ROOT),
            })
            return

        if path == "/api/health":
            self._send_json({"ok": True})
            return

        rel = "index.html" if path in ("/", "") else path.lstrip("/")
        file_path = (WEB_DIR / rel).resolve()
        if not str(file_path).startswith(str(WEB_DIR.resolve())) or not file_path.is_file():
            self._send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)
            return

        ctype, _ = mimetypes.guess_type(str(file_path))
        self._send_bytes(file_path.read_bytes(), ctype or "application/octet-stream")

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        try:
            body = self._read_json_body()
        except Exception as exc:
            self._send_json({"error": f"Invalid JSON body: {exc}"}, HTTPStatus.BAD_REQUEST)
            return

        try:
            if path == "/api/preview-texture":
                img = render_machine_texture(body, canvas_256=False)
                buf = io.BytesIO()
                img.save(buf, format="PNG")
                self._send_bytes(buf.getvalue(), "image/png")
                return

            if path == "/api/download-texture":
                mid = str(body.get("meta", {}).get("id", "machine")).strip()
                if not VALID_ID_RE.match(mid):
                    mid = "machine"
                img = render_machine_texture(body, canvas_256=True)
                buf = io.BytesIO()
                img.save(buf, format="PNG")
                self._send_bytes(
                    buf.getvalue(),
                    "image/png",
                    extra_headers={"Content-Disposition": f'attachment; filename="{mid}.png"'},
                )
                return

            if path == "/api/codegen":
                mid = body.get("meta", {}).get("id", "custom_machine")
                theme_id = body.get("meta", {}).get("theme", "e1_industrial")
                self._send_json({
                    "motion_dsl": format_motion_dsl(mid, theme_id, body.get("motion", {})),
                    "spec_java": generate_machine_ui_spec_java(body),
                    "screen_java": generate_machine_screen_java(body),
                    "runtime_motion_java": generate_ueg_motion_java(),
                    "runtime_screen_java": generate_ueg_machine_screen_java(),
                    "runtime_primitives_java": generate_ueg_primitives_java(),
                    "runtime_theme_java": generate_ueg_theme_java(),
                    "lint": lint_blueprint(body),
                })
                return

            if path == "/api/lint":
                self._send_json({"issues": lint_blueprint(body)})
                return

            if path == "/api/create-from-archetype":
                mid = str(body.get("id", "")).strip().lower()
                if not VALID_ID_RE.match(mid):
                    self._send_json({"error": "机器 ID 须为 2~48 位小写字母、数字或下划线"}, HTTPStatus.BAD_REQUEST)
                    return
                target = BLUEPRINTS_DIR / f"{mid}.json"
                if target.exists():
                    self._send_json({"error": f"机器蓝图 '{mid}' 已存在"}, HTTPStatus.CONFLICT)
                    return
                bp = create_from_archetype(
                    archetype=str(body.get("archetype", "e1_single")),
                    machine_id=mid,
                    name_zh=str(body.get("name_zh", mid)).strip() or mid,
                    code=str(body.get("code", "")).strip() or None,
                    theme_id=str(body.get("theme", "")).strip() or None,
                    width=int(body.get("width", 210)),
                    height=int(body.get("height", 184)),
                )
                BLUEPRINTS_DIR.mkdir(parents=True, exist_ok=True)
                target.write_text(json.dumps(bp, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                self._send_json({"ok": True, "blueprint": bp, "blueprints": load_all_blueprints()})
                return

            if path == "/api/save":
                mid = str(body.get("meta", {}).get("id", "")).strip()
                if not VALID_ID_RE.match(mid):
                    self._send_json({"error": "机器 ID 须为 2~48 位小写字母、数字或下划线"}, HTTPStatus.BAD_REQUEST)
                    return
                BLUEPRINTS_DIR.mkdir(parents=True, exist_ok=True)
                target = BLUEPRINTS_DIR / f"{mid}.json"
                target.write_text(json.dumps(body, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                self._send_json({"ok": True, "path": str(target), "id": mid, "lint": lint_blueprint(body)})
                return

            if path == "/api/delete":
                mid = str(body.get("id", "")).strip()
                if not VALID_ID_RE.match(mid):
                    self._send_json({"error": "无效的机器 ID"}, HTTPStatus.BAD_REQUEST)
                    return
                target = BLUEPRINTS_DIR / f"{mid}.json"
                if not target.is_file():
                    self._send_json({"error": f"蓝图 '{mid}' 不存在"}, HTTPStatus.NOT_FOUND)
                    return
                target.unlink()
                self._send_json({"ok": True, "deleted": mid, "blueprints": load_all_blueprints()})
                return

            if path == "/api/export-one":
                mid = str(body.get("meta", {}).get("id", "")).strip()
                if not VALID_ID_RE.match(mid):
                    self._send_json({"error": "无效的机器 ID"}, HTTPStatus.BAD_REQUEST)
                    return
                BLUEPRINTS_DIR.mkdir(parents=True, exist_ok=True)
                (BLUEPRINTS_DIR / f"{mid}.json").write_text(
                    json.dumps(body, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
                )
                result = export_single(body, OUTPUT_DIR)
                self._send_json({"ok": True, "result": result})
                return

            if path == "/api/export-all":
                summary = build_all(BLUEPRINTS_DIR, OUTPUT_DIR)
                self._send_json({"ok": True, "summary": summary})
                return

            if path == "/api/sync-to-mod":
                dry_run = bool(body.get("dry_run", True))
                include_machines = bool(body.get("include_machines", True))
                include_textures = bool(body.get("include_textures", True))
                if not dry_run:
                    # Ensure output/ is fresh before syncing
                    build_all(BLUEPRINTS_DIR, OUTPUT_DIR)
                plan = _plan_mod_sync(include_machines=include_machines, include_textures=include_textures)
                copied = 0
                if not dry_run:
                    for item in plan:
                        dst = Path(item["dst"])
                        dst.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(item["src"], dst)
                        copied += 1
                self._send_json({
                    "ok": True,
                    "dry_run": dry_run,
                    "count": len(plan),
                    "copied": copied,
                    "files": [item["rel"] for item in plan],
                })
                return

            if path == "/api/reset-presets":
                paths = write_all_presets(BLUEPRINTS_DIR, overwrite=True)
                self._send_json({"ok": True, "count": len(paths), "blueprints": load_all_blueprints()})
                return

            self._send_json({"error": "Unknown API endpoint"}, HTTPStatus.NOT_FOUND)
        except Exception as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.INTERNAL_SERVER_ERROR)


def main() -> None:
    parser = argparse.ArgumentParser(description="UEG Wandering Earth UI Workbench Server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()

    url = f"http://{args.host}:{args.port}"
    server = ThreadingHTTPServer((args.host, args.port), WorkbenchHandler)
    print(f"[UEG-WORKBENCH] Running at {url}")
    print(f"[UEG-WORKBENCH] Blueprints : {BLUEPRINTS_DIR}")
    print(f"[UEG-WORKBENCH] Output Dir : {OUTPUT_DIR}")
    print("[UEG-WORKBENCH] Press Ctrl+C to stop.")

    if not args.no_browser:
        webbrowser.open(url)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[UEG-WORKBENCH] Stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
