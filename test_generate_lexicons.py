import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

import generate_lexicons as generator


class LexiconTests(unittest.TestCase):
    def test_cleaning_normalizes_and_filters_by_language(self):
        source = ["Hello", "HELLO", "ab", "foo-bar", "café", "u\u0308ber", "über", "straße"]
        self.assertEqual(
            generator.clean_words(source, generator.LANGUAGES["en"][1]), ["hello"]
        )
        self.assertEqual(
            generator.clean_words(source, generator.LANGUAGES["de"][1]),
            ["hello", "über", "straße"],
        )

    def test_coverage_preserves_previous_repairs_and_size(self):
        base = ["aaa", "bbb", "ccc"]
        pool = base + ["axc", "byc"]
        result = generator.enforce_coverage(base, pool, set("abcxy"), set())
        self.assertEqual(len(result), len(base))
        self.assertEqual(len(set(result)), len(result))
        self.assertEqual(set("".join(result)), set("abcxy"))
        self.assertEqual(base, ["aaa", "bbb", "ccc"])
        self.assertEqual(
            result, generator.enforce_coverage(base, pool, set("abcxy"), set())
        )

    def test_rare_letters_appear_in_three_distinct_words(self):
        base = ["aaa", "aab", "abb", "bbb"]
        pool = base + ["abx", "axx", "bxx"]
        result = generator.enforce_coverage(base, pool, set("abx"), {"x"})
        self.assertEqual(sum("x" in word for word in result), 3)
        self.assertEqual(len(result), 4)

    def test_unavailable_coverage_and_short_pool_fail(self):
        with self.assertRaisesRegex(ValueError, "Cannot cover 'x'"):
            generator.enforce_coverage(["aaa"], ["aaa"], set("ax"), set())
        with self.assertRaisesRegex(ValueError, "only 1 are valid"):
            generator.generate_language("en", 2, ["aaa", "aaa", "ééé"])

    def test_german_generation_restores_sharp_s_coverage(self):
        source = [
            "abcdefghijklmnopqrstuvwxyzäöü" + suffix
            for suffix in ("aaa", "bbb", "ccc", "ddd", "eee", "fff")
        ]
        result = generator.generate_language("de", 6, source)
        self.assertEqual(len(result), 6)
        self.assertTrue(all(word in result for word in ("straße", "groß", "heißen")))

    def test_offline_cli_exports_consistent_data_and_can_rebuild_bundle(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source"
            source.mkdir()
            expected = {}
            for language, (name, alphabet, _) in generator.LANGUAGES.items():
                letters = "".join(sorted(alphabet))
                words = [letters + suffix for suffix in ("aaa", "bbb", "ccc")]
                expected[language] = words
                (source / f"{name}.json").write_text(json.dumps(words), encoding="utf-8")
            output = root / "output"
            arguments = [
                "--source-dir", str(source), "--output-dir", str(output),
                "--en-count", "3", "--de-count", "3",
            ]
            with contextlib.redirect_stdout(io.StringIO()):
                generator.main(arguments)
            bundle = (output / "lexicons.js").read_text(encoding="utf-8")
            payload = bundle.split("window.typingLexicons = ", 1)[1].removesuffix(";\n")
            self.assertEqual(json.loads(payload), expected)
            for language, (name, _, _) in generator.LANGUAGES.items():
                self.assertEqual(
                    json.loads((output / f"{name}.json").read_text(encoding="utf-8")),
                    expected[language],
                )
                self.assertEqual(
                    (output / f"{name}.txt").read_text(encoding="utf-8").splitlines(),
                    expected[language],
                )
            with contextlib.redirect_stdout(io.StringIO()):
                generator.main([
                    "--source-dir", str(output), "--output-dir", str(output),
                    "--en-count", "3", "--de-count", "3", "--format", "js",
                ])
            self.assertEqual((output / "lexicons.js").read_text(encoding="utf-8"), bundle)

    def test_cli_rejects_bad_source_before_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "lexicon_english.json").write_text('["valid", 123]', encoding="utf-8")
            output = root / "output"
            with contextlib.redirect_stderr(io.StringIO()) as stderr:
                with self.assertRaises(SystemExit) as error:
                    generator.main(["--source-dir", str(root), "--output-dir", str(output)])
            self.assertEqual(error.exception.code, 1)
            self.assertIn("expected a JSON array of strings", stderr.getvalue())
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
