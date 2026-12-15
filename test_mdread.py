import importlib.machinery
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parent
loader = importlib.machinery.SourceFileLoader("mdread", str(HERE / "mdread"))
spec = importlib.util.spec_from_loader("mdread", loader)
mdread = importlib.util.module_from_spec(spec)
loader.exec_module(mdread)

SAMPLE = "# One\n\ntext\n\n## Two\n\n```python\nprint(1)\n```\n"


def test_csv_to_md():
    out = mdread.csv_to_md('a,b\n"x,1",p|q\nshort\n')
    assert out == (
        "| a | b |\n| --- | --- |\n"
        "| x,1 | p\\|q |\n"
        "| short |  |\n"
    )
    assert mdread.csv_to_md("") == ""
    assert mdread.csv_to_md("a\tb\n1\t2\n", "\t").startswith("| a | b |")


@pytest.mark.parametrize("nl", ["\n", "\r\n", "\r"])
def test_csv_multiline_cell(nl):
    out = mdread.csv_to_md(f'a,b\r\n1,"line 1{nl}line 2"\r\n')
    assert "| 1 | line 1 line 2 |" in out


async def test_csv_renders_table():
    from textual.widgets._markdown import MarkdownTable

    app = mdread.MdRead(mdread.csv_to_md("a,b\n1,2\n"), None)
    async with app.run_test() as pilot:
        await pilot.pause()
        assert app.query(MarkdownTable)


@pytest.mark.asyncio
async def test_toc_toggle():
    app = mdread.MdRead(SAMPLE, None)
    async with app.run_test() as pilot:
        v = app.viewer
        assert v.show_table_of_contents
        await pilot.press("t")
        assert not v.show_table_of_contents
        await pilot.press("t")
        assert v.show_table_of_contents
