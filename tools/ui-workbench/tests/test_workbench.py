"""Automated test suite for UEG / Wandering Earth UI Workbench."""

from __future__ import annotations
import json
import subprocess
import sys
import time
import unittest
import urllib.request
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from generator.linter import lint_blueprint
from generator.presets import build_all_presets, create_from_archetype
from generator.texture_gen import render_machine_texture, render_live_preview, generate_shared_atlas
from generator.java_codegen import (
    generate_ueg_machine_screen_java,
    generate_ueg_motion_java,
    generate_ueg_primitives_java,
    generate_ueg_theme_java,
    generate_machine_screen_java,
    generate_machine_ui_spec_java,
)


class BlueprintAndLinterTests(unittest.TestCase):
    def test_all_39_presets_have_zero_lint_errors(self) -> None:
        bp_dir = ROOT / "blueprints"
        files = sorted(bp_dir.glob("*.json"))
        self.assertGreaterEqual(len(files), 39, f"Expected >= 39 blueprints, got {len(files)}")
        for f in files:
            bp = json.loads(f.read_text(encoding="utf-8"))
            issues = lint_blueprint(bp)
            errors = [i for i in issues if i["level"] == "error"]
            self.assertEqual(errors, [], f"Blueprint {f.name} has lint errors: {errors}")

    def test_linter_catches_duplicate_slot_index_and_overlap(self) -> None:
        bp = create_from_archetype("blank", "test_lint_bad", "测试")
        bp["widgets"].append({"id": "s1", "type": "slot", "x": 30, "y": 40, "w": 18, "h": 18, "slot_index": 0, "role": "input"})
        bp["widgets"].append({"id": "s2", "type": "slot", "x": 35, "y": 42, "w": 18, "h": 18, "slot_index": 0, "role": "output"})
        codes = {i["code"] for i in lint_blueprint(bp)}
        self.assertIn("DUPLICATE_SLOT_INDEX", codes)
        self.assertIn("SLOT_OVERLAP", codes)


class TextureAndJavaCodegenTests(unittest.TestCase):
    def test_textures_and_live_previews_render_cleanly(self) -> None:
        atlas = generate_shared_atlas()
        self.assertEqual(atlas.size, (256, 256))
        self.assertEqual(atlas.mode, "RGBA")

        for bp in build_all_presets():
            tex256 = render_machine_texture(bp, canvas_256=True)
            self.assertEqual(tex256.size, (256, 256))
            live = render_live_preview(bp)
            self.assertEqual(live.size, (bp["meta"]["width"], bp["meta"]["height"]))

    def test_generated_java_has_no_scissor_and_balanced_braces(self) -> None:
        runtime_sources = {
            "UegTheme.java": generate_ueg_theme_java(),
            "UegMotion.java": generate_ueg_motion_java(),
            "UegPrimitives.java": generate_ueg_primitives_java(),
            "UegMachineScreen.java": generate_ueg_machine_screen_java(),
        }
        for name, src in runtime_sources.items():
            self.assertNotIn("enableScissor", src, f"{name} must not use enableScissor")
            self.assertNotIn("disableScissor", src, f"{name} must not use disableScissor")
            self.assertEqual(src.count("{"), src.count("}"), f"Unbalanced braces in {name}")

        self.assertIn("drawUegTooltip", runtime_sources["UegPrimitives.java"])
        self.assertIn("vertical_flow", runtime_sources["UegPrimitives.java"])
        self.assertIn("drawSlotBrackets", runtime_sources["UegPrimitives.java"])
        self.assertIn("renderUegTooltips", runtime_sources["UegMachineScreen.java"])
        self.assertIn("getCursorStack().isEmpty()", runtime_sources["UegMachineScreen.java"])
        self.assertIn("renderBootOverlay", runtime_sources["UegMachineScreen.java"])
        self.assertIn("laneProgress(int lane)", runtime_sources["UegMachineScreen.java"])
        self.assertIn("burnRatio() > 0.0f || powerRate() > 0", runtime_sources["UegMachineScreen.java"])
        for token in ("{progress_pct}", "{progress_2_pct}", "{energy_pct}", "{energy_now}", "{energy_max}", "{fluid_mb}", "{burn_pct}", "{power_rate}", "{altitude_y}"):
            self.assertIn(token, runtime_sources["UegMachineScreen.java"])

        for bp in build_all_presets():
            spec = generate_machine_ui_spec_java(bp)
            screen = generate_machine_screen_java(bp)
            self.assertEqual(spec.count("{"), spec.count("}"))
            self.assertEqual(screen.count("{"), screen.count("}"))
            self.assertIn("extends UegMachineScreen.TelemetrySource", screen)
            self.assertIn("renderUegTooltips", screen)
            self.assertNotIn("J/t", screen)
            self.assertNotIn("J/T", screen)
            if bp["meta"]["id"] == "wind_generator":
                self.assertIn("AERO TURBINE", screen)
            if bp["meta"]["id"] == "crusher_mk5":
                self.assertIn("data.laneProgress(6)", screen)
            if bp["meta"]["id"] == "centrifuge":
                self.assertIn("SLOT_OUT_1_X", spec)
            if bp["meta"]["id"] == "fuel_assembler":
                self.assertIn("SLOT_IN_1_X", spec)


class WorkbenchHttpApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.port = 18769
        cls.base = f"http://127.0.0.1:{cls.port}"
        cls.proc = subprocess.Popen(
            [sys.executable, str(ROOT / "server.py"), "--port", str(cls.port), "--no-browser"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        # Wait until /api/health responds
        for _ in range(30):
            try:
                with urllib.request.urlopen(f"{cls.base}/api/health", timeout=1) as r:
                    if r.status == 200:
                        return
            except Exception:
                time.sleep(0.2)
        raise RuntimeError("Workbench server failed to start")

    @classmethod
    def tearDownClass(cls) -> None:
        cls.proc.terminate()
        cls.proc.wait(timeout=5)

    def _post_json(self, path: str, payload: dict) -> dict:
        req = urllib.request.Request(
            f"{self.base}{path}",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read().decode("utf-8"))

    def test_endpoints_end_to_end(self) -> None:
        with urllib.request.urlopen(f"{self.base}/") as r:
            html = r.read().decode("utf-8")
            self.assertIn("流浪地球 UI 制作工作台", html)
            self.assertIn("modalNewMachine", html)
            self.assertIn("modalExport", html)

        with urllib.request.urlopen(f"{self.base}/api/config") as r:
            cfg = json.loads(r.read().decode("utf-8"))
        self.assertGreaterEqual(len(cfg["blueprints"]), 39)
        self.assertGreaterEqual(len(cfg["archetypes"]), 10)

        bp = cfg["blueprints"][0]
        # Preview texture & 256x256 download
        for endpoint in ("/api/preview-texture", "/api/download-texture"):
            req = urllib.request.Request(
                f"{self.base}{endpoint}",
                data=json.dumps(bp).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=10) as r:
                png = r.read()
                self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")

        # Codegen + Lint
        code = self._post_json("/api/codegen", bp)
        for key in ("motion_dsl", "spec_java", "screen_java", "runtime_motion_java", "runtime_screen_java", "runtime_primitives_java", "runtime_theme_java", "lint"):
            self.assertIn(key, code)
        self.assertNotIn("enableScissor", code["runtime_screen_java"])

        # Dry-run Mod sync preview
        sync = self._post_json("/api/sync-to-mod", {"dry_run": True, "include_machines": True, "include_textures": True})
        self.assertTrue(sync["ok"])
        self.assertTrue(sync["dry_run"])
        self.assertGreater(sync["count"], 20)

        # Create + Delete lifecycle
        tmp_id = "unit_test_tmp_machine"
        created = self._post_json("/api/create-from-archetype", {
            "id": tmp_id,
            "name_zh": "测试离心机",
            "code": "TEST-01",
            "archetype": "e2_dual",
            "theme": "e3_nuclear",
            "width": 210,
            "height": 184,
        })
        self.assertTrue(created["ok"])
        self.assertEqual(created["blueprint"]["meta"]["id"], tmp_id)
        deleted = self._post_json("/api/delete", {"id": tmp_id})
        self.assertTrue(deleted["ok"])
        self.assertFalse((ROOT / "blueprints" / f"{tmp_id}.json").exists())


if __name__ == "__main__":
    unittest.main()
