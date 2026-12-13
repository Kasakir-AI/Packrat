import logging
from urllib.parse import quote, quote_plus

import pytest

from packrat import redact


@pytest.fixture(autouse=True)
def clean():
    redact.forget_all()
    yield
    redact.forget_all()


def test_masks_a_password_as_it_appears_in_a_request_url():
    password = "hunter2!@ /+&="
    redact.register(password)
    # requests puts the path and query in its error text, e.g. ConnectionError on a URL-login site
    err = ("HTTPSConnectionPool(host='example.net', port=443): Max retries exceeded with url: "
           f"/index.php?page=dapi&login=bob&password={quote(password, safe='')} (Caused by ...)")
    out = redact.redact(err)
    assert quote(password, safe="") not in out and "password=***" in out


@pytest.mark.parametrize("spelling", [str, lambda s: quote(s, safe=""), quote, quote_plus])
def test_every_spelling_is_masked(spelling):
    secret = "p@ss word/42"
    redact.register(secret)
    assert redact.redact(f"x {spelling(secret)} y") == "x *** y"


def test_the_log_formatter_masks_an_encoded_secret_in_an_exception():
    redact.register("s3cret&key")
    rec = logging.LogRecord("packrat", logging.WARNING, __file__, 1, "%s: login failed: %s",
                            ("Gelbooru", "url: /api?api_key=s3cret%26key"), None)
    assert "s3cret" not in redact.RedactingFormatter("%(message)s").format(rec)


def test_short_values_are_still_ignored():
    redact.register("abc")
    assert redact.redact("abc %61bc") == "abc %61bc"
