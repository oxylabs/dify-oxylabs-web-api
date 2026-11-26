from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from tools.oxylabs_client import OxylabsApiError, check_api_key


class OxylabsWebApiProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        api_key = str(credentials.get("api_key") or "").strip()
        if not api_key:
            raise ToolProviderCredentialValidationError("Enter your Oxylabs Web API key.")
        try:
            check_api_key(api_key)
        except OxylabsApiError as exc:
            raise ToolProviderCredentialValidationError(str(exc)) from None
