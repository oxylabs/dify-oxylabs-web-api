from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.common import bounded_int, country_code
from tools.oxylabs_client import MAX_SEARCH_RESULTS, search_web


class SearchTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        query = str(tool_parameters.get("query") or "").strip()
        if not query:
            raise ValueError("query is required.")
        limit = bounded_int(tool_parameters.get("max_results"), "max_results", 5, 1, MAX_SEARCH_RESULTS)
        location = country_code(tool_parameters.get("location"))

        hits = search_web(self.runtime.credentials["api_key"], query, limit, location)

        if hits:
            text = "\n\n".join(f"{hit['position']}. {hit['title']}\n{hit['url']}\n{hit['description']}" for hit in hits)
        else:
            text = f"No results for {query!r}."
        yield self.create_text_message(text)
        yield self.create_json_message({"query": query, "results": hits})
