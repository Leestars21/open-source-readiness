"""Behavioral tests for the offline Markdown checks."""

from pathlib import Path
import tempfile
import unittest

from validate_skill import document_anchors, validate_markdown


class MarkdownValidationTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name).resolve()

    def write(self, relative_path, text=""):
        path = self.root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_valid_relative_links_anchors_and_images(self):
        self.write("docs/guide.md", "# Getting started\n\n## 使用方式\n\n<a id=\"manual\"></a>\n")
        self.write("assets/demo.svg", "<svg></svg>")
        self.write("README.md", "# Home\n\n[Start](docs/guide.md#getting-started)\n[Chinese](docs/guide.md#%E4%BD%BF%E7%94%A8%E6%96%B9%E5%BC%8F)\n[Anchor](docs/guide.md#manual)\n[Top](#home)\n![Demo](assets/demo.svg)\n[Docs](docs/)\n")
        errors, count = validate_markdown(self.root)
        self.assertEqual(errors, [])
        self.assertEqual(count, 6)

    def test_broken_targets_and_anchors_are_reported_at_source_lines(self):
        self.write("guide.md", "# Guide\n")
        self.write("README.md", "# Home\n\n[Missing](missing.md)\n[Bad anchor](guide.md#absent)\n![Missing image](missing.png)\n[Outside](../outside.md)\n")
        errors, count = validate_markdown(self.root)
        self.assertEqual(count, 4)
        self.assertEqual(len(errors), 4)
        self.assertTrue(errors[0].startswith("README.md:3:"))
        self.assertTrue(any("missing local document anchor" in error for error in errors))
        self.assertTrue(any("local image" in error for error in errors))

    def test_duplicate_headings_and_literal_suffix_collisions(self):
        self.write("guide.md", "# Start\n# Start\n# Start-1\n# Start\n")
        self.write("README.md", "[One](guide.md#start)\n[Two](guide.md#start-1)\n[Three](guide.md#start-1-1)\n[Four](guide.md#start-2)\n")
        errors, count = validate_markdown(self.root)
        self.assertEqual(errors, [])
        self.assertEqual(count, 4)

    def test_references_and_collapsed_references(self):
        self.write("guide.md", "# Guide\n")
        self.write("demo.svg", "<svg></svg>")
        self.write("README.md", "[Read][guide]\n[guide][]\n[guide]\n![Demo][image]\n[Missing][unknown]\n[REDACTED]\n\n[guide]: guide.md#guide \"Guide title\"\n[image]: demo.svg\n")
        errors, count = validate_markdown(self.root)
        self.assertEqual(count, 4)
        self.assertEqual(errors, ["README.md:5: undefined link reference"])

    def test_fenced_inline_and_commented_examples_are_ignored(self):
        self.write("README.md", "# Home\n\n```md\n[Missing](absent.md)\n<<<<<<< example\n```\n\n~~~md\n![Missing](absent.png)\n~~~\n\n`[Missing](absent.md)`\n<!-- [Missing](absent.md) -->\n[Real](#home)\n")
        errors, count = validate_markdown(self.root)
        self.assertEqual(errors, [])
        self.assertEqual(count, 1)

    def test_angles_parentheses_and_linked_image(self):
        self.write("a name.md", "# Title\n")
        self.write("guide(1).md", "# Guide\n")
        self.write("demo.svg", "<svg></svg>")
        self.write("README.md", "[Spaces](<a name.md#title> \"Title\")\n[Parentheses](guide(1).md#guide)\n[![Demo](demo.svg)](guide(1).md)\n")
        errors, count = validate_markdown(self.root)
        self.assertEqual(errors, [])
        self.assertEqual(count, 4)

    def test_setext_and_html_anchors(self):
        anchors = document_anchors("Heading\n=======\n\n## **A** `code` &amp; [link](https://example.org)\n\n## _Guide_ and snake_case [reference][docs]\n\n<a name='legacy'></a>\n<div id='custom'></div>\n")
        self.assertTrue({"heading", "a-code--link", "guide-and-snake_case-reference", "legacy", "custom"}.issubset(anchors))

    def test_real_conflict_markers_fail(self):
        self.write("README.md", "# Home\n<<<<<<< main\nText\n=======\nOther\n>>>>>>> branch\n")
        errors, count = validate_markdown(self.root)
        self.assertEqual(count, 0)
        self.assertEqual(len(errors), 2)
        self.assertTrue(all("unresolved merge conflict" in error for error in errors))

    def test_initial_horizontal_rule_does_not_hide_links(self):
        self.write("README.md", "---\n\n[Missing](missing.md)\n")
        errors, count = validate_markdown(self.root)
        self.assertEqual(count, 1)
        self.assertEqual(errors, ["README.md:3: missing or out-of-package local link"])


if __name__ == "__main__":
    unittest.main()
