"""Tests for texconv (layout v2). They use generated images, not game assets.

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

ALWAYS = ("albedo.png", "roughness.png", "metallic.png", "ao.png", "material.toml")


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

    def run_tool(self, **kwargs):
        return texconv.convert(self.src, self.out, **kwargs)

    def pixel(self, material, name):
        with Image.open(os.path.join(self.out, material, name)) as image:
            return image.getpixel((0, 0))

    def manifest(self, material):
        with open(os.path.join(self.out, material, "material.toml"), encoding="utf-8") as handle:
            return handle.read()

    def test_full_set_writes_every_role_as_its_own_file(self):
        save(os.path.join(self.src, "rock.png"), (200, 100, 50, 255))
        save(os.path.join(self.src, "rock_n.png"), (128, 128, 255, 255))
        save(os.path.join(self.src, "rock_g.png"), (255, 255, 255, 255))
        save(os.path.join(self.src, "rock_dk.png"), (60, 60, 60, 255))
        save(os.path.join(self.src, "rock_gl.png"), (10, 20, 30, 255))
        report = self.run_tool()
        self.assertEqual(report.errors, 0, report.lines)
        folder = os.path.join(self.out, "rock")
        for name in ALWAYS + ("normal.png", "emissive.png"):
            self.assertTrue(os.path.isfile(os.path.join(folder, name)), name)
        self.assertFalse(os.path.exists(os.path.join(folder, "orm.png")))
        self.assertFalse(os.path.exists(os.path.join(folder, "opacity.png")))
        self.assertFalse(os.path.exists(os.path.join(folder, "height.png")))

    def test_albedo_is_rgb_and_opacity_is_separate(self):
        save(os.path.join(self.src, "glass.png"), (10, 20, 30, 128))
        self.run_tool()
        self.assertEqual(self.pixel("glass", "albedo.png"), (10, 20, 30))
        self.assertEqual(self.pixel("glass", "opacity.png"), 128)

    def test_no_opacity_file_for_opaque_base(self):
        save(os.path.join(self.src, "wall.png"), (10, 20, 30, 255))
        self.run_tool()
        self.assertFalse(os.path.exists(os.path.join(self.out, "wall", "opacity.png")))

    def test_roughness_is_inverted_gloss(self):
        save(os.path.join(self.src, "metal.png"), (100, 100, 100, 255))
        save(os.path.join(self.src, "metal_g.png"), (255, 255, 255, 255))
        self.run_tool()
        self.assertEqual(self.pixel("metal", "roughness.png"), 0)  # full gloss -> roughness 0
        self.assertEqual(self.pixel("metal", "metallic.png"), 0)

    def test_defaults_when_maps_missing(self):
        save(os.path.join(self.src, "plain.png"), (1, 2, 3, 255))
        self.run_tool()
        self.assertEqual(self.pixel("plain", "ao.png"), 255)  # AO default 1.0
        self.assertEqual(self.pixel("plain", "roughness.png"), round(texconv.DEFAULT_ROUGHNESS * 255))
        self.assertEqual(self.pixel("plain", "metallic.png"), 0)
        self.assertIn('roughness = "default 0.8"', self.manifest("plain"))

    def test_role_suffix_file_is_not_a_material(self):
        save(os.path.join(self.src, "stone.png"), (5, 5, 5, 255))
        save(os.path.join(self.src, "rock_n.png"), (128, 128, 255, 255))
        report = self.run_tool()
        self.assertEqual(report.errors, 0)
        self.assertTrue(os.path.isdir(os.path.join(self.out, "stone")))
        self.assertTrue(any(line.startswith("warning: rock_n:") for line in report.lines), report.lines)
        self.assertFalse(os.path.exists(os.path.join(self.out, "rock_n")))

    def test_directory_with_no_materials_is_an_error(self):
        save(os.path.join(self.src, "rock_n.png"), (128, 128, 255, 255))
        self.assertEqual(self.run_tool().errors, 1)

    def test_dry_run_writes_nothing(self):
        save(os.path.join(self.src, "rock.png"), (1, 1, 1, 255))
        report = self.run_tool(dry_run=True)
        self.assertFalse(os.path.exists(self.out))
        self.assertTrue(any(line.startswith("info: rock:") and "albedo <- RGB of base" in line
                            for line in report.lines))

    def test_max_size_downscales_every_role(self):
        save(os.path.join(self.src, "big.png"), (1, 1, 1, 255), size=(64, 32))
        save(os.path.join(self.src, "big_n.png"), (128, 128, 255, 255), size=(64, 32))
        self.run_tool(max_size=16)
        for name in ("albedo.png", "normal.png", "roughness.png", "ao.png"):
            with Image.open(os.path.join(self.out, "big", name)) as image:
                self.assertEqual(image.size, (16, 8), name)

    def test_mapping_file_chooses_files_and_map_only_roles(self):
        save(os.path.join(self.src, "stone.png"), (5, 5, 5, 255))
        save(os.path.join(self.src, "stone_bump_old.tga"), (0, 0, 255, 255))
        save(os.path.join(self.src, "stone_shine.png"), (255, 255, 255, 255))
        save(os.path.join(self.src, "stone_height.png"), (90, 90, 90, 255))
        map_path = os.path.join(self.tmp, "map.txt")
        with open(map_path, "w", encoding="utf-8") as handle:
            handle.write("# comment\n"
                         "stone = normal:stone_bump_old.tga gloss:stone_shine.png height:stone_height.png\n")
        report = self.run_tool(map_path=map_path)
        self.assertEqual(report.errors, 0, report.lines)
        self.assertTrue(os.path.isfile(os.path.join(self.out, "stone", "normal.png")))
        self.assertEqual(self.pixel("stone", "roughness.png"), 0)
        self.assertEqual(self.pixel("stone", "height.png"), 90)

    def test_map_only_role_is_not_created_without_mapping(self):
        save(os.path.join(self.src, "stone.png"), (5, 5, 5, 255))
        save(os.path.join(self.src, "stone_height.png"), (90, 90, 90, 255))  # no suffix for height
        self.run_tool()
        self.assertFalse(os.path.exists(os.path.join(self.out, "stone", "height.png")))

    def test_mapping_with_missing_file_is_reported(self):
        save(os.path.join(self.src, "stone.png"), (5, 5, 5, 255))
        map_path = os.path.join(self.tmp, "map.txt")
        with open(map_path, "w", encoding="utf-8") as handle:
            handle.write("stone = normal:nowhere.tga\n")
        report = self.run_tool(map_path=map_path)
        self.assertEqual(report.errors, 1)
        self.assertIn("names missing file", " ".join(report.lines))

    def test_mapping_with_unknown_role_is_rejected(self):
        map_path = os.path.join(self.tmp, "map.txt")
        with open(map_path, "w", encoding="utf-8") as handle:
            handle.write("stone = sparkle:stone.png\n")
        with self.assertRaises(ValueError):
            texconv.read_map(map_path)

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

    def test_manifest_records_version_sources_and_files(self):
        save(os.path.join(self.src, "rock.png"), (1, 1, 1, 255))
        save(os.path.join(self.src, "rock_dt.png"), (9, 9, 9, 255))
        self.run_tool()
        text = self.manifest("rock")
        self.assertIn('tool_version = "2"', text)
        self.assertIn('base = "rock.png"', text)
        self.assertIn('detail = "rock_dt.png"', text)
        self.assertIn('"detail.png"', text)
        self.assertNotIn("orm.png", text)



    def test_base_from_mapping_gives_valid_toml(self):
        # Regression (audit F-4): a 'base:' entry in the mapping wrote the key twice.
        import tomllib
        save(os.path.join(self.src, "rock.png"), (200, 100, 50, 255))
        save(os.path.join(self.src, "other.png"), (90, 90, 90, 255))
        mapping = os.path.join(self.tmp, "map.txt")
        with open(mapping, "w", encoding="utf-8") as handle:
            handle.write("rock = base:other.png\n")
        texconv.convert(self.src, self.out, map_path=mapping)
        with open(os.path.join(self.out, "rock", "material.toml"), "rb") as handle:
            data = tomllib.load(handle)
        self.assertEqual(data["sources"]["base"], "other.png")


if __name__ == "__main__":
    unittest.main()
