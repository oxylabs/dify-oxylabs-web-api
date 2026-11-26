"""Calls the real Web API. Runs only when OXYLABS_WEB_API_KEY is set."""

import os

import pytest

from provider.oxylabs_web_api import OxylabsWebApiProvider
from tools import oxylabs_client as client
from tools.oxylabs_client import OxylabsApiError, scrape_page, search_web

KEY = os.environ.get("OXYLABS_WEB_API_KEY", "")
pytestmark = pytest.mark.skipif(not KEY, reason="OXYLABS_WEB_API_KEY not set")


def test_key_validation():
    OxylabsWebApiProvider()._validate_credentials({"api_key": KEY})
    with pytest.raises(OxylabsApiError) as caught:
        client.check_api_key("not-a-real-key")
    assert caught.value.status == 401


def test_search():
    hits = search_web(KEY, "oxylabs web scraping", 3)
    assert hits and all(hit["url"].startswith("http") for hit in hits)


def test_scrape():
    page = scrape_page(KEY, "https://example.com")
    assert "documentation" in page["markdown"] and page["status_code"] == 200


def test_slow_scrape_is_queued_and_polled(monkeypatch):
    # A 1-second sync timeout forces the queue-and-poll path.
    monkeypatch.setattr(client, "SYNC_SCRAPE_TIMEOUT_SECONDS", 1.0)
    page = scrape_page(KEY, "https://quotes.toscrape.com/js/", render_js=True)
    assert "Einstein" in page["markdown"] and page["request_id"]
