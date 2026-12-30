#!/usr/bin/env python3
"""
test_geonosis_validate.py — the gate must refuse what it says it refuses.

Runs the clean check and the pixel compare on planted fixtures. A fixture's
name says what must happen to it: admit_* passes, refuse_* is refused.

Needs lxml; the pixel tests also need cairosvg and Pillow.

Usage:
  python3 tools/tests/test_geonosis_validate.py
"""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXTURES = HERE / "fixtures"
sys.path.insert(0, str(HERE.parent))
import geonosis_validate as gv  # noqa: E402

# fixture -> every reason check_clean must give for it
REFUSED = {
    "refuse_second_metadata.svg": ["2 <metadata> where one is admitted",
                                   "<metadata> without class smithdna"],
    "refuse_second_smithdna.svg": ["2 <metadata> where one is admitted"],
    "refuse_class_other.svg": ["<metadata> without class smithdna"],
    "refuse_no_class.svg": ["<metadata> without class smithdna"],
    "refuse_other_namespace.svg": ["<metadata> outside the SVG namespace"],
    "refuse_not_json.svg": ["smithdna <metadata> is not JSON"],
    "refuse_nan.svg": ["smithdna <metadata> is not JSON"],
    "refuse_empty_block.svg": ["smithdna <metadata> is not JSON"],
    "refuse_element_in_block.svg": ["smithdna <metadata> holds more than text"],
    # both of these carry one good smithdna block, which must not shield the rest
    "refuse_script.svg": ["<script>"],
    "refuse_display_none.svg": ["display:none"],
}


class CleanCheck(unittest.TestCase):
    def test_admits_no_metadata_or_one_smithdna_block(self):
        for name in ("admit_no_metadata.svg", "admit_one_smithdna.svg"):
            with self.subTest(name):
                self.assertEqual(gv.check_clean(FIXTURES / name), (True, []))

    def test_refuses_each_planted_negative(self):
        for name, reasons in REFUSED.items():
            with self.subTest(name):
                self.assertEqual(gv.check_clean(FIXTURES / name), (False, reasons))

    def test_every_refuse_fixture_is_listed(self):
        self.assertEqual(sorted(REFUSED), sorted(p.name for p in FIXTURES.glob("refuse_*.svg")))


class PixelCompare(unittest.TestCase):
    def compare(self, a, b):
        ok, max_diff, _ = gv.pixel_identical(FIXTURES / a, FIXTURES / b)
        return ok, max_diff

    def test_red_and_blue_differ(self):
        self.assertEqual(self.compare("pixel_red.svg", "pixel_blue.svg"), (False, 255))

    def test_one_level_in_one_band_differs(self):
        self.assertEqual(self.compare("pixel_red.svg", "pixel_red_one_level_off.svg"), (False, 1))

    def test_one_letter_differs(self):
        self.assertFalse(self.compare("pixel_text.svg", "pixel_text_one_letter.svg")[0])

    def test_alpha_alone_differs(self):
        self.assertEqual(self.compare("pixel_black.svg", "pixel_clear.svg"), (False, 255))

    def test_a_smithdna_block_changes_no_pixel(self):
        self.assertEqual(self.compare("pixel_red.svg", "pixel_red_with_block.svg"), (True, 0))


if __name__ == "__main__":
    unittest.main()
