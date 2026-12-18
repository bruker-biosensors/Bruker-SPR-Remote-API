import re
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from pypdf import PdfReader, PdfWriter

from build_docfx_pdf import (
    MARKER_PREFIX,
    OUTPUT_DIR,
    PDF_PATH,
    HeadingMarker,
    instrument_html,
    rewrite_pdf_outline,
)


class _OutlineHeadingCounter(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.count = 0

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag not in {f"h{level}" for level in range(1, 7)}:
            return
        is_section_heading = tag == "h4" and any(
            name.lower() == "class" and value is not None and "section" in value.split()
            for name, value in attrs
        )
        if not is_section_heading:
            self.count += 1


class BuildDocfxPdfTests(unittest.TestCase):
    def test_instruments_heading_text_and_levels_without_changing_visible_markup(self):
        html = "<html><head></head><body><h2 id='existing'>Foo <strong>&amp; Bar</strong></h2></body></html>"

        instrumented, markers = instrument_html(html, 7, "test-run")

        self.assertIn("<h2 id='existing' class=\"docfx-pdf-outline-heading\">", instrumented)
        self.assertIn("Foo <strong>&amp; Bar</strong>", instrumented)
        self.assertIn("docfx-pdf-outline-marker", instrumented)
        self.assertIn("position:absolute!important", instrumented)
        self.assertEqual(markers, [
            HeadingMarker(
                uri=f"{MARKER_PREFIX}test-run/7",
                order=7,
                level=2,
                title="Foo & Bar",
            )
        ])

    def test_excludes_only_h4_section_headings_and_preserves_heading_order(self):
        html = (
            "<html><head></head><body>"
            "<h1>Parent</h1>"
            '<h4 class="section">Quoted exclusion</h4>'
            '<h4 class="intro section detail">Multi-class exclusion</h4>'
            "<h4 class=section data-kind=generated>Unquoted exclusion</h4>"
            '<h4 class="subsection">Subsection</h4>'
            '<h4 class="sectional">Sectional</h4>'
            '<h4 data-class="section">Data class</h4>'
            '<h3 class="section">Other heading level</h3>'
            "<h4>Plain heading</h4>"
            "</body></html>"
        )

        instrumented, markers = instrument_html(html, 0, "filter-test")

        self.assertEqual(
            [marker.title for marker in markers],
            ["Parent", "Subsection", "Sectional", "Data class", "Other heading level", "Plain heading"],
        )
        self.assertEqual([marker.order for marker in markers], list(range(6)))
        self.assertIn('<h4 class="section">Quoted exclusion</h4>', instrumented)
        self.assertIn('<h4 class="intro section detail">Multi-class exclusion</h4>', instrumented)
        self.assertIn("<h4 class=section data-kind=generated>Unquoted exclusion</h4>", instrumented)
        self.assertEqual(instrumented.count('class="docfx-pdf-outline-marker"'), 6)

    def test_rewrites_pdf_outline_in_page_order_with_levels_destinations_and_links_preserved(self):
        marker_specs = [
            ("Start", 1, 0, 700),
            ("Nested heading", 3, 0, 680),
            ("Repeat", 2, 0, 650),
            ("Repeat", 2, 0, 630),
            ("Deep heading", 4, 1, 700),
            ("Next section", 1, 1, 650),
        ]
        markers = {
            f"{MARKER_PREFIX}run/{order}": HeadingMarker(
                uri=f"{MARKER_PREFIX}run/{order}",
                order=order,
                level=level,
                title=title,
            )
            for order, (title, level, _page, _top) in enumerate(marker_specs)
        }

        with tempfile.TemporaryDirectory() as temporary_directory:
            pdf_path = Path(temporary_directory) / "outline.pdf"
            writer = PdfWriter()
            writer.add_blank_page(width=612, height=792)
            writer.add_blank_page(width=612, height=792)
            for order, (_title, _level, page_number, top) in enumerate(marker_specs):
                writer.add_uri(page_number, f"{MARKER_PREFIX}run/{order}", [20, top - 10, 300, top])
            writer.add_uri(0, "https://example.com/keep", [20, 40, 100, 60])
            with pdf_path.open("wb") as pdf_file:
                writer.write(pdf_file)

            result = rewrite_pdf_outline(pdf_path, markers)
            reader = PdfReader(str(pdf_path))
            flattened = self._flatten_outline(reader.outline)

            self.assertEqual(
                [(item.title, level) for item, level in flattened],
                [
                    ("Start", 0),
                    ("Nested heading", 1),
                    ("Repeat", 1),
                    ("Repeat", 1),
                    ("Deep heading", 2),
                    ("Next section", 0),
                ],
            )
            self.assertEqual(reader.get_destination_page_number(flattened[0][0]), 0)
            self.assertEqual(float(flattened[0][0].left), 20)
            self.assertEqual(float(flattened[0][0].top), 700)
            self.assertEqual([(heading.page_number, heading.top) for heading in result], [
                (0, 700), (0, 680), (0, 650), (0, 630), (1, 700), (1, 650)
            ])

            annotations = [
                annotation_ref.get_object()
                for page in reader.pages
                for annotation_ref in (page.get("/Annots") or [])
            ]
            remaining_uris = [
                str(annotation["/A"]["/URI"])
                for annotation in annotations
                if annotation.get("/A") and annotation["/A"].get("/URI")
            ]
            self.assertEqual(remaining_uris, ["https://example.com/keep"])

    def test_generated_pdf_has_all_heading_bookmarks_without_printed_toc_pages(self):
        if not PDF_PATH.exists():
            self.skipTest("DocFX PDF has not been generated")

        reader = PdfReader(str(PDF_PATH))
        flattened = self._flatten_outline(reader.outline)
        html_heading_count = 0
        for html_path in OUTPUT_DIR.rglob("*.html"):
            heading_counter = _OutlineHeadingCounter()
            heading_counter.feed(html_path.read_text(encoding="utf-8"))
            html_heading_count += heading_counter.count
        marker_uris = [
            str(action.get("/URI"))
            for page in reader.pages
            for annotation_ref in (page.get("/Annots") or [])
            for annotation in [annotation_ref.get_object()]
            for action in [annotation.get("/A")]
            if action and action.get("/URI") and str(action.get("/URI")).startswith(MARKER_PREFIX)
        ]
        toc_pages = [
            page_number
            for page_number, page in enumerate(reader.pages, start=1)
            if re.search(
                r"(?im)^\s*(?:table of contents|contents|inhaltsverzeichnis)\s*$",
                page.extract_text() or "",
            )
        ]

        self.assertEqual(len(flattened), html_heading_count)
        self.assertTrue(
            all(
                0 <= reader.get_destination_page_number(item) < len(reader.pages)
                for item, _level in flattened
            )
        )
        self.assertEqual(marker_uris, [])
        self.assertEqual(toc_pages, [])

    @staticmethod
    def _flatten_outline(outline, level=0):
        flattened = []
        for item in outline:
            if isinstance(item, list):
                flattened.extend(BuildDocfxPdfTests._flatten_outline(item, level + 1))
            else:
                flattened.append((item, level))
        return flattened


if __name__ == "__main__":
    unittest.main()