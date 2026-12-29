"""Tests for texconv. They use generated images, not game assets.

Run from the repository root:  python3 -m unittest tools/texconv/test_texconv.py
"""

import os
import shutil
import sys
import tempfile
import unittest

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import texconv  # noqa: E402


def save(path, color, size=(8, 8), mode="RGBA"):
    Image.new(mode, size, color).save(path)


class TexconvTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.src = os.path.join(self.tmp, "src")
        self.out = os.path.join(self.tmp, "out")
        os.makedirs(self.src)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def _pixel(self, material, name):
        with Image.open(os.path.join(self.out, material, name)) as image:
            return image.getpixel((0, 0))

    def run_tool(self, **kwargs):
        return texconv.convert(self.src, self.out, **kwargs)

    def test_full_set_by_name_writes_all_roles(self):
        save(os.path.join(self.src, "rock.png"), (200, 100, 50, 255))
        save(os.path.join(self.src, "rock_n.png"), (128, 128, 255, 255), mode="RGBA")
        save(os.path.join(self.src, "rock_g.png"), (255, 255, 255, 255), mode="RGBA")
        save(os.path.join(self.src, "rock_dk.png"), (60, 60, 60, 255), mode="RGBA")
        save(os.path.join(self.src, "rock_gl.png"), (10, 20, 30, 255), mode="RGBA")
        report = self.run_tool()
        self.assertEqual(report.errors, 0, report.lines)
        folder = os.path.join(self.out, "rock")
        for name in ("albedo.png", "normal.png", "orm.png", "emissive.png", "material.toml"):
            self.assertTrue(os.path.isfile(os.path.join(folder, name)), name)
        self.assertFalse(os.path.exists(os.path.join(folder, "detail.png")))
        self.assertFalse(os.path.exists(os.path.join(folder, "decal.png")))

    def test_albedo_keeps_colour_and_alpha(self):
        save(os.path.join(self.src, "wood.png"), (10, 20, 30, 128))
        self.run_tool()
        with Image.open(os.path.join(self.out, "wood", "albedo.png")) as image:
            pixel = image.getpixel((0, 0))
        self.assertEqual(pixel, (10, 20, 30, 128))

    def test_roughness_is_inverted_gloss(self):
        save(os.path.join(self.src, "metal.png"), (100, 100, 100, 255))
        save(os.path.join(self.src, "metal_g.png"), (255, 255, 255, 255))
        self.run_tool()
        orm = self._pixel("metal", "orm.png")
        self.assertEqual(orm[1], 0)  # full gloss -> roughness 0
        self.assertEqual(orm[2], 0)  # metallic default 0

    def test_defaults_when_maps_missing(self):
        save(os.path.join(self.src, "plain.png"), (1, 2, 3, 255))
        self.run_tool()
        orm = self._pixel("plain", "orm.png")
        self.assertEqual(orm[0], 255)  # AO default 1.0
        self.assertEqual(orm[1], round(texconv.DEFAULT_ROUGHNESS * 255))
        with open(os.path.join(self.out, "plain", "material.toml"), encoding="utf-8") as handle:
            manifest = handle.read()
        self.assertIn('roughness default 0.8', manifest)

    def test_role_suffix_file_is_not_a_material(self):
        save(os.path.join(self.src, "stone.png"), (5, 5, 5, 255))
        save(os.path.join(self.src, "rock_n.png"), (128, 128, 255, 255))
        report = self.run_tool()
        # rock_n is a role file with no base: a warning, not an error, and no folder.
        self.assertEqual(report.errors, 0)
        self.assertTrue(os.path.isdir(os.path.join(self.out, "stone")))
        self.assertTrue(any(line.startswith("warning: rock_n:") for line in report.lines), report.lines)
        self.assertFalse(os.path.exists(os.path.join(self.out, "rock_n")))

    def test_directory_with_no_materials_is_an_error(self):
        save(os.path.join(self.src, "rock_n.png"), (128, 128, 255, 255))
        report = self.run_tool()
        self.assertEqual(report.errors, 1)

    def test_dry_run_writes_nothing(self):
        save(os.path.join(self.src, "rock.png"), (1, 1, 1, 255))
        report = self.run_tool(dry_run=True)
        self.assertFalse(os.path.exists(self.out))
        self.assertTrue(any(line.startswith("info: rock:") and "albedo <- copy RGBA" in line for line in report.lines))

    def test_max_size_downscales_all_roles(self):
        save(os.path.join(self.src, "big.png"), (1, 1, 1, 255), size=(64, 32))
        save(os.path.join(self.src, "big_n.png"), (128, 128, 255, 255), size=(64, 32))
        self.run_tool(max_size=16)
        for name in ("albedo.png", "normal.png"):
            with Image.open(os.path.join(self.out, "big", name)) as image:
                self.assertEqual(image.size, (16, 8), name)

    def test_mapping_file_chooses_files(self):
        save(os.path.join(self.src, "stone.png"), (5, 5, 5, 255))
        save(os.path.join(self.src, "stone_bump_old.tga"), (0, 0, 255, 255))
        save(os.path.join(self.src, "stone_shine.png"), (255, 255, 255, 255))
        map_path = os.path.join(self.tmp, "map.txt")
        with open(map_path, "w", encoding="utf-8") as handle:
            handle.write("# comment\nstone = normal:stone_bump_old.tga gloss:stone_shine.png\n")
        report = self.run_tool(map_path=map_path)
        self.assertEqual(report.errors, 0, report.lines)
        self.assertTrue(os.path.isfile(os.path.join(self.out, "stone", "normal.png")))
        orm = self._pixel("stone", "orm.png")
        self.assertEqual(orm[1], 0)

    def test_mapping_with_missing_file_is_reported(self):
        save(os.path.join(self.src, "stone.png"), (5, 5, 5, 255))
        map_path = os.path.join(self.tmp, "map.txt")
        with open(map_path, "w", encoding="utf-8") as handle:
            handle.write("stone = normal:nowhere.tga\n")
        report = self.run_tool(map_path=map_path)
        self.assertEqual(report.errors, 1)
        self.assertIn("names missing file", " ".join(report.lines))

    def test_bad_map_line_raises(self):
        map_path = os.path.join(self.tmp, "map.txt")
        with open(map_path, "w", encoding="utf-8") as handle:
            handle.write("stone normal:x\n")
        with self.assertRaises(ValueError):
            texconv.read_map(map_path)

    def test_unreadable_base_is_an_error_not_a_crash(self):
        with open(os.path.join(self.src, "broken.tga"), "wb") as handle:
            handle.write(b"not an image")
        report = self.run_tool()
        self.assertEqual(report.errors, 1)
        self.assertIn("cannot read base", " ".join(report.lines))

    def test_manifest_lists_sources_and_written_files(self):
        save(os.path.join(self.src, "rock.png"), (1, 1, 1, 255))
        save(os.path.join(self.src, "rock_dt.png"), (9, 9, 9, 255), mode="RGBA")
        self.run_tool()
        with open(os.path.join(self.out, "rock", "material.toml"), encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn('tool_version = "1"', text)
        self.assertIn('base = "rock.png"', text)
        self.assertIn('detail = "rock_dt.png"', text)
        self.assertIn('"detail.png"', text)


if __name__ == "__main__":
    unittest.main()
