"""Identity build test: repacking the unmodified disc produces a byte-identical .bin."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "tools"))
import build


class IdentityBuild(unittest.TestCase):
    def test_xml_paths_must_be_relative(self):
        build.verify_xml_relative(build.DISC_ORIG_XML)
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp, "bad.xml")
            bad.write_text(
                '<iso_project><track type="data">'
                '<directory_tree source="H:/abs/path"/>'
                '</track></iso_project>',
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                build.verify_xml_relative(bad)

    def test_repack_matches_original_sha1(self):
        build.WORK_DIR.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=build.WORK_DIR, prefix="id_test_") as tmp:
            out_bin = Path(tmp, "identity.bin")
            out_cue = Path(tmp, "identity.cue")
            rebuilt_bin, rebuilt_cue, got_sha1 = build.build(
                out_bin=out_bin,
                out_cue=out_cue,
                identity=True,
                quiet=True,
            )
            self.assertEqual(rebuilt_bin.stat().st_size, build.ROM_BIN.stat().st_size)
            self.assertEqual(got_sha1, build.expected_sha1())
            cue_text = rebuilt_cue.read_text(encoding="utf-8")
            self.assertIn(out_bin.name, cue_text)
            self.assertIn("MODE2/2352", cue_text)


if __name__ == "__main__":
    unittest.main()
