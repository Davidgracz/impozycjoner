"""_safe_set_cropbox: tolerancja na błędy zaokrągleń MediaBox (CropBox not in MediaBox)."""
import pytest

fitz = pytest.importorskip('pymupdf')
import engine  # noqa: E402


class FakePage:
    """Odrzuca prostokąt dokładnie równy MediaBox, jak PyMuPDF przy błędzie zaokrąglenia."""
    def __init__(self, media):
        self.media = media
        self.calls = []

    def set_cropbox(self, rect):
        self.calls.append(fitz.Rect(rect))
        if rect.x0 < self.media.x0 + 1e-9 or rect.y0 < self.media.y0 + 1e-9:
            raise ValueError('CropBox not in MediaBox')


def test_retries_with_small_inset():
    media = fitz.Rect(0, 0, 283.5, 396.7)
    page = FakePage(media)
    engine._safe_set_cropbox(page, media)
    assert len(page.calls) == 2
    assert page.calls[1].x0 == pytest.approx(0.001)
    assert page.calls[1].y1 == pytest.approx(396.7 - 0.001)


def test_no_retry_when_accepted():
    page = FakePage(fitz.Rect(0, 0, 100, 100))
    engine._safe_set_cropbox(page, fitz.Rect(1, 1, 99, 99))
    assert len(page.calls) == 1
