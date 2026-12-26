"""Prove that figures, pages and README show the current results, in two languages, from this computer only.

What it does: builds all documents again in memory and compares them with the committed files.
Who calls it: pytest, on every push.
What it returns: nothing; a failed assertion stops the CI.

    results.json -> build() == committed files?     README tables == results?     page: no address to load
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# The results and the cases for Node are JSON.
import json

# Finds addresses and links in text.
import re

# Node is an optional tool; its absence skips one test.
import shutil

# Runs Node as a separate program.
import subprocess

# Paths work the same on all systems.
from pathlib import Path

# The documentation builder, from the tools folder.
import build_docs

# pytest repeats a test for each language.
import pytest

# The dictionary knows which texts have no translation.
import words

# The repository is the folder above tests/.
ROOT = Path(__file__).resolve().parents[1]
# Both pages, English first.
PAGES = (ROOT / "docs" / "index.html", ROOT / "docs" / "pt" / "index.html")
# The program that Node runs: it asks the code of the page for every choice of the simulator.
SCRIPT = """
const fs = require("fs");
const source = fs.readFileSync("docs/site/simulator.js", "utf8");
const data = JSON.parse(fs.readFileSync("docs/site/world.json", "utf8"));
const { answer, words } = new Function(source + "; return { answer, words };")();
const out = [];
data.table.forEach((a, projection) => a.forEach((b, rule) => b.forEach((c, minimum) => c.forEach((_, day) => {
  const choice = { projection, rule, minimum, day };
  const result = answer(data, choice);
  if (!words(result, choice).startsWith(`${data.errors[minimum][day][0]} ha`)) throw new Error("wrong words");
  out.push(result.reported);
}))));
console.log(JSON.stringify(out));
"""


# Old figures beside new numbers are worse than no figures.
@pytest.mark.parametrize("code", words.LANGUAGES)
def test_the_committed_figures_and_pages_are_current(code: str) -> None:
    """Building the documents again changes nothing, and every text has a translation."""
    # Everything inside the block uses this language.
    with words.language(code):
        # Every generated file of this language.
        files = build_docs.build()
    # One file at a time gives a short message.
    for path, text in files.items():
        # The message names the first old file.
        assert path.read_text(encoding="utf-8") == text, f"{path.name} is old: run python tasks.py docs"
    # A half-translated page would confuse more than an English one.
    assert words.missing == []


# A figure without a user is a figure that nobody checks.
def test_there_is_no_figure_without_a_source() -> None:
    """Both folders hold only figures that the builder draws."""
    # English and Portuguese figures.
    for folder in (ROOT / "docs" / "img", ROOT / "docs" / "img" / "pt"):
        # Names on the disk equal the names in the text file.
        assert {path.stem for path in folder.glob("*.svg")} == set(build_docs.TEXTS["figures"])


# The README files are written by hand, so their numbers can become old.
@pytest.mark.parametrize(("code", "name"), [("en-GB", "README.md"), ("pt-BR", "README.pt-BR.md")])
def test_every_results_table_in_the_readme_is_current(code: str, name: str) -> None:
    """The rows of each README are the rows that the results give."""
    # The committed results.
    results = json.loads((ROOT / "docs" / "results.json").read_text(encoding="utf-8"))
    # The README as the reader sees it.
    readme = (ROOT / name).read_text(encoding="utf-8")
    # Rows are translated in the same way as on the page.
    with words.language(code):
        # All rows of all tables, in the form of Markdown.
        rows = [
            # Cells are joined as in the README.
            "| " + " | ".join(words.say(cell) for cell in row) + " |"
            # Every table of the page.
            for _, _, table in build_docs.tables(results)
            # Every row of this table.
            for row in table
        ]
    # A changed number makes its row disappear from the README.
    assert [row for row in rows if row not in readme] == []


# Tables are generated, but the opening paragraph is prose, and prose becomes old in silence.
@pytest.mark.parametrize(("code", "name"), [("en-GB", "README.md"), ("pt-BR", "README.pt-BR.md")])
def test_the_headline_numbers_of_the_readme_are_current(code: str, name: str) -> None:
    """The numbers in the first paragraphs are the measured ones."""
    # The committed results.
    results = json.loads((ROOT / "docs" / "results.json").read_text(encoding="utf-8"))
    # The minimum size with the most convincing total.
    best = build_docs.nearest(results)
    # The largest mistake, in percent.
    more = 100 * (results["choices"]["added_ha"] / results["choices"]["reference_ha"] - 1)
    # The distance of the convincing total, and the two errors behind it.
    values = [f"+{more:.1f}%", f"{abs(best['reported'] - results['truth_ha']):.1f} ha"]
    # Missed ground comes first in the sentence.
    values += [f"{best['missed']} ha", f"{best['false']} ha", f"{best['minimum']:g} ha"]
    # Only the text before the first command is the headline.
    headline = (ROOT / name).read_text(encoding="utf-8").split("```")[0]
    # Numbers follow the language of the document.
    with words.language(code):
        # An old number is named in the message.
        assert [value for value in values if words.say(value) not in headline] == []


# A page that needs the internet does not open on a plane, and tells others who reads it.
@pytest.mark.parametrize("path", PAGES, ids=("english", "portuguese"))
def test_the_page_loads_nothing_from_outside(path: Path) -> None:
    """The page has links to read, but nothing to load."""
    # The finished page.
    html = path.read_text(encoding="utf-8")
    # Images, scripts, styles and fonts can all load files.
    assert not re.findall(r"""(?:src=|@import|url\()\s*["']?(?:https?:)?//""", html)
    # A link element could load a style or a font.
    assert "<link" not in html


# Screen readers choose their voice by this attribute.
def test_each_page_names_its_language_and_links_to_the_other() -> None:
    """English is the default, and the switch works in both directions."""
    # Both finished pages.
    english, portuguese = (path.read_text(encoding="utf-8") for path in PAGES)
    # The English page leads to the folder below.
    assert '<html lang="en-GB">' in english and 'href="pt/"' in english
    # The Portuguese page leads back.
    assert '<html lang="pt-BR">' in portuguese and 'href="../"' in portuguese


# A document with a dead link looks abandoned.
def test_links_between_documents_lead_to_files() -> None:
    """Every relative link in a Markdown file has a target."""
    # All documents of the repository.
    documents = [*ROOT.glob("*.md"), *(ROOT / "data").glob("*.md"), *(ROOT / "docs").rglob("*.md")]
    # One document at a time.
    for document in documents:
        # Links that do not start with an address or a mark on the same page.
        for link in re.findall(r"\]\((?!https?:|#)([^)#]+)", document.read_text(encoding="utf-8")):
            # The message names the document and the link.
            assert (document.parent / link).exists(), f"{document.name}: {link}"


# A reader of one language must not get fewer facts than a reader of the other.
def test_every_document_exists_in_both_languages() -> None:
    """Each English document has a Portuguese one with the same name."""
    # The folder of the documents.
    docs = ROOT / "docs"
    # The Portuguese documents have their own folder with the same names.
    portuguese = {path.relative_to(docs / "pt-BR") for path in (docs / "pt-BR").rglob("*.md")}
    # English documents are all others.
    english = {path.relative_to(docs) for path in docs.rglob("*.md") if "pt-BR" not in path.parts}
    # The two sets must be equal.
    assert english == portuguese


# Python gives the expected answers, and the code of the page must give the same.
@pytest.mark.skipif(shutil.which("node") is None, reason="Node is an optional tool")
def test_the_page_code_gives_the_numbers_of_python() -> None:
    """All choices of the simulator give the sums of the Python table."""
    # The data of the page.
    data = json.loads((ROOT / "docs" / "site" / "world.json").read_text(encoding="utf-8"))
    # The sum over the municipalities for every choice, in the order of the table.
    expected = [sum(day) for projection in data["table"] for rule in projection for size in rule for day in size]
    # The program runs in the repository, without the network.
    done = subprocess.run(["node", "-e", SCRIPT], cwd=ROOT, capture_output=True, text=True, check=True, timeout=60)
    # Every choice must be equal.
    assert json.loads(done.stdout) == expected
