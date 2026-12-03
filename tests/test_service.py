import pytest

from shortener.service import ValidationError, normalize_url


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("https://example.com", "https://example.com"),
        ("example.com/page", "https://example.com/page"),
        ("  http://a.io  ", "http://a.io"),
    ],
)
def test_normalize_url(raw, expected):
    assert normalize_url(raw) == expected


@pytest.mark.parametrize("bad", ["", "not a url", "ftp://example.com", "javascript:alert(1)"])
def test_normalize_url_rejects(bad):
    with pytest.raises(ValidationError):
        normalize_url(bad)
