from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.common import bounded_int, country_code
from tools.oxylabs_client import OxylabsApiError, scrape_page

DEFAULT_MAX_CHARACTERS = 40000
_DEVICES = {"desktop", "mobile"}


class ScrapeTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        url = str(tool_parameters.get("url") or "").strip()
        if not url.startswith(("http://", "https://")):
            raise ValueError(f"url must be an absolute http(s) URL, not {url!r}.")
        device = tool_parameters.get("device") or None
        if device is not None and device not in _DEVICES:
            raise ValueError(f"device must be desktop or mobile, not {device!r}.")
        # 0 means no limit.
        max_characters = bounded_int(
            tool_parameters.get("max_characters"), "max_characters", DEFAULT_MAX_CHARACTERS, 0, 10_000_000
        )

        try:
            page = scrape_page(
                self.runtime.credentials["api_key"],
                url,
                render_js=bool(tool_parameters.get("render_js")),
                location=country_code(tool_parameters.get("location")),
                device=device,
            )
        except OxylabsApiError as exc:
            # The API's 400 says only "url: Invalid value"; show which URL it got.
            if exc.status == 400:
                raise OxylabsApiError(f"{exc} The URL sent was {url!r}.", 400, exc.request_id) from None
            raise

        markdown = page["markdown"]
        truncated = 0 < max_characters < len(markdown)
        text = markdown[:max_characters] if truncated else markdown
        if truncated:
            text += f"\n\n[Cut at {max_characters} of {len(markdown)} characters.]"
        elif not markdown.strip():
            text = (
                f"{url} returned no readable content. If the page renders in the browser, "
                "try again with render_js set to true."
            )
        yield self.create_text_message(text)
        yield self.create_json_message(
            {
                "url": url,
                "status_code": page["status_code"],
                "request_id": page["request_id"],
                "markdown": markdown[:max_characters] if truncated else markdown,
                "truncated": truncated,
                "total_characters": len(markdown),
            }
        )
