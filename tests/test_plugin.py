import json

import httpx
import pytest
import respx
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from provider.oxylabs_web_api import OxylabsWebApiProvider
from tools import oxylabs_client as client
from tools.oxylabs_client import OxylabsApiError, scrape_page, search_web
from tools.scrape import ScrapeTool
from tools.search import SearchTool

KEY = "secret-test-key-123"
BASE = client.API_BASE_URL


def page(markdown="# Title\n\nBody", request_id="r1", code=200):
    return {
        "metadata": {"request_id": request_id},
        "results": [{"markdown": markdown, "metadata": {"statuses": {"http_request": {"code": code}}}}],
    }


def run(tool_cls, **params):
    messages = list(tool_cls.from_credentials({"api_key": KEY}, user_id="").invoke(params))
    text = next(m.message.text for m in messages if m.type.value == "text")
    data = next(m.message.json_object for m in messages if m.type.value == "json")
    return text, data


@respx.mock
def test_search_sends_key_and_sdk_header_and_maps_results():
    route = respx.post(f"{BASE}/v1/search").respond(
        200,
        json={
            "results": [{"title": "Dify", "url": "https://dify.ai", "outline": ["a", "b"], "metadata": {"position": 1}}]
        },
    )
    text, data = run(SearchTool, query="dify", max_results=50, location="us")
    request = route.calls.last.request
    assert request.headers["Authorization"] == f"Bearer {KEY}"
    assert request.headers["x-oxylabs-sdk"].startswith(f"oxylabs-web-api-dify/{client.VERSION} (dify; python ")
    assert json.loads(request.content) == {"query": "dify", "max_results": 20, "location": "US"}
    assert data["results"] == [{"position": 1, "title": "Dify", "url": "https://dify.ai", "description": "a … b"}]
    assert "https://dify.ai" in text


@respx.mock
def test_401_is_not_retried_and_never_echoes_the_key():
    route = respx.post(f"{BASE}/v1/search").respond(401)
    with pytest.raises(OxylabsApiError) as caught:
        search_web(KEY, "q", 5)
    assert route.call_count == 1
    assert caught.value.status == 401
    assert KEY not in str(caught.value)


@respx.mock
def test_quota_exceeded_is_not_retried():
    route = respx.post(f"{BASE}/v1/scrape").respond(429, json={"title": "QUOTA_EXCEEDED"})
    with pytest.raises(OxylabsApiError, match="QUOTA_EXCEEDED"):
        scrape_page(KEY, "https://example.com")
    assert route.call_count == 1
    assert not respx.calls.last.request.url.path.startswith("/v1/async")


@respx.mock
def test_connection_error_hides_request_details():
    respx.post(f"{BASE}/v1/search").mock(side_effect=httpx.ConnectError(f"failed with Bearer {KEY}"))
    with pytest.raises(OxylabsApiError) as caught:
        search_web(KEY, "q", 5)
    assert KEY not in str(caught.value)
    assert "ConnectError" in str(caught.value)


@respx.mock
def test_scrape_timeout_is_queued_and_polled(monkeypatch):
    monkeypatch.setattr(client.time, "sleep", lambda _: None)
    sync = respx.post(f"{BASE}/v1/scrape").respond(504, json={"title": "REQUEST_FAILED_SCRAPE_TIMEOUT"})
    queued = respx.post(f"{BASE}/v1/async/scrape").respond(202, json={"metadata": {"request_id": "abc"}})
    polls = respx.get(f"{BASE}/v1/async/scrape/abc").mock(
        side_effect=[httpx.Response(200, json={"state": "pending"}), httpx.Response(200, json=page(request_id="abc"))]
    )
    result = scrape_page(KEY, "https://example.com", render_js=True)
    assert sync.call_count == 1 and queued.call_count == 1 and polls.call_count == 2
    assert json.loads(queued.calls.last.request.content) == {
        "url": "https://example.com",
        "output": ["markdown"],
        "run_js": True,
    }
    assert result == {"markdown": "# Title\n\nBody", "status_code": 200, "request_id": "abc"}


@respx.mock
def test_queued_scrape_gives_up_at_the_deadline(monkeypatch):
    monkeypatch.setattr(client.time, "sleep", lambda _: None)
    respx.post(f"{BASE}/v1/scrape").respond(504)
    respx.post(f"{BASE}/v1/async/scrape").respond(202, json={"metadata": {"request_id": "abc"}})
    with pytest.raises(OxylabsApiError, match="in time") as caught:
        scrape_page(KEY, "https://example.com", deadline_seconds=0.5)
    assert caught.value.request_id == "abc"


@respx.mock
def test_scrape_tool_truncates_and_reports_it():
    respx.post(f"{BASE}/v1/scrape").respond(200, json=page(markdown="x" * 100))
    text, data = run(ScrapeTool, url="https://example.com", max_characters=10, device="mobile", location="de")
    request = respx.calls.last.request
    assert json.loads(request.content) == {
        "url": "https://example.com",
        "output": ["markdown"],
        "location": "DE",
        "device": "mobile",
    }
    assert text.startswith("x" * 10) and "Cut at 10 of 100" in text
    assert data["markdown"] == "x" * 10 and data["truncated"] is True and data["total_characters"] == 100


@respx.mock
def test_scrape_tool_hints_render_js_for_empty_pages():
    respx.post(f"{BASE}/v1/scrape").respond(200, json=page(markdown=""))
    text, data = run(ScrapeTool, url="https://example.com")
    assert "render_js" in text
    assert data["markdown"] == "" and data["truncated"] is False


@pytest.mark.parametrize(
    ("tool", "params", "message"),
    [
        (ScrapeTool, {"url": "example.com"}, "absolute"),
        (ScrapeTool, {"url": "https://example.com", "device": "tablet"}, "device"),
        (SearchTool, {"query": " "}, "query"),
        (SearchTool, {"query": "q", "location": "USA"}, "two-letter"),
    ],
)
def test_bad_parameters_fail_before_any_request(tool, params, message):
    with respx.mock(assert_all_called=False) as mock, pytest.raises(ValueError, match=message):
        run(tool, **params)
    assert not mock.calls


@respx.mock
def test_credentials_are_validated_with_a_free_options_call():
    route = respx.options(f"{BASE}/v1/scrape").respond(200, json={"url": "..."})
    OxylabsWebApiProvider()._validate_credentials({"api_key": KEY})
    assert route.calls.last.request.headers["Authorization"] == f"Bearer {KEY}"


@respx.mock
def test_invalid_credentials_are_rejected_without_the_key():
    respx.options(f"{BASE}/v1/scrape").respond(401)
    with pytest.raises(ToolProviderCredentialValidationError) as caught:
        OxylabsWebApiProvider()._validate_credentials({"api_key": KEY})
    assert "401" in str(caught.value) and KEY not in str(caught.value)


def test_missing_credentials_are_rejected():
    with pytest.raises(ToolProviderCredentialValidationError):
        OxylabsWebApiProvider()._validate_credentials({"api_key": " "})


@respx.mock
def test_invalid_url_error_names_the_url_sent():
    respx.post(f"{BASE}/v1/scrape").respond(
        400, json={"title": "INVALID_BODY_PROPERTY", "errors": [{"pointer": "#/url", "detail": "Invalid value."}]}
    )
    with pytest.raises(OxylabsApiError, match=r"url: Invalid value\. The URL sent was 'https://example'\."):
        run(ScrapeTool, url="https://example")
