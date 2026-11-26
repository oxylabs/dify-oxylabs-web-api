# Privacy Policy

This plugin connects Dify to the Oxylabs Web API. It does not collect or store any personal data itself.

## Data the plugin handles

- **Web API key.** You enter it in the plugin's settings. Dify stores it encrypted as a tool credential. The plugin sends it only to the Oxylabs Web API, as the `Authorization` header, and never logs it or returns it in a tool result.
- **Search queries, URLs and options.** The queries you (or your agent) search for, the URLs you ask it to fetch, and options such as the country, device and whether to render JavaScript are sent to the Oxylabs Web API to carry out the request.
- **Results.** Search results and page content come back from the Oxylabs Web API and are passed to Dify as the tool's output. The plugin keeps no copy.

The plugin also sends an `x-oxylabs-sdk` header with its name and version and the Python version, so Oxylabs can count usage per integration. It contains no personal data.

## Third parties

All requests go to one service only: the Oxylabs Web API at `https://webapi.oxylabs.io`, operated by Oxylabs. Nothing is sent anywhere else. Oxylabs processes and stores request data under the [Oxylabs privacy policy](https://oxylabs.io/legal/privacy).

Dify itself (Dify Cloud or your own Dify instance) stores your credentials, workflows and tool outputs under its own policies.

## Contact

Questions about this plugin or its data handling: serps_ai_integrations@oxylabs.io
