from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "dashboard" / "app.py")


def test_page_renders():
    page = AppTest.from_file(APP, default_timeout=30).run()
    assert not page.exception
    assert page.subheader[0].value in ("Oui, un peu.", "Non, pas de façon fiable.")
