# Oxylabs Web API Dify

[![Oxylabs promo code](https://raw.githubusercontent.com/oxylabs/product-integrations/refs/heads/master/banners/163-dify-web-api.png)](https://oxylabs.io/products/web-api?utm_source=github&utm_medium=referral&utm_content=dify-oxylabs-web-api&utm_campaign=banner&groupid=877)

<p align="left">
  <a href="https://oxylabs.io/?utm_source=github&utm_medium=referral&utm_content=dify-oxylabs-web-api&utm_campaign=banner&groupid=877"><img src="https://img.shields.io/badge/%F0%9F%9A%80_Get_Started-FF6B35?style=for-the-badge" alt="Get started"></a>
  <a href="https://developers.oxylabs.io/products/web-api?utm_source=github&utm_medium=referral&utm_content=dify-oxylabs-web-api&utm_campaign=banner&groupid=877"><img src="https://img.shields.io/badge/%F0%9F%93%9A_Documentation-4A90E2?style=for-the-badge" alt="Documentation"></a>
  <a href="https://dashboard.oxylabs.io/?utm_source=github&utm_medium=referral&utm_content=dify-oxylabs-web-api&utm_campaign=banner&groupid=877"><img src="https://img.shields.io/badge/%F0%9F%93%8A_Dashboard-2EA44F?style=for-the-badge" alt="Dashboard"></a>
  <a href="https://discord.gg/Pds3gBmKMH"><img src="https://img.shields.io/badge/%F0%9F%92%AC_Discord-5865F2?style=for-the-badge" alt="Discord"></a>
  <a href="https://www.youtube.com/@oxylabs"><img src="https://img.shields.io/badge/%E2%96%B6%EF%B8%8F_YouTube-FF0000?style=for-the-badge" alt="YouTube"></a>
</p>

Search the web and read any page from your Dify agents and workflows with the [Oxylabs Web API](https://oxylabs.io/products/web-api?utm_source=github&utm_medium=referral&utm_content=dify-oxylabs-web-api&groupid=877). Pages are fetched through Oxylabs' anti-bot layer, so JavaScript-heavy and bot-protected sites come back as clean Markdown instead of a block page.

Source code: https://github.com/oxylabs/dify-oxylabs-web-api

## Tools

| Tool | What it does |
|---|---|
| **Web Search** | Searches the live web and returns ranked results: title, URL and a short description of each. |
| **Scrape Page** | Fetches a page as Markdown. Can render JavaScript, fetch from a chosen country and as a desktop or mobile browser. |

## Setup

1. Get a Web API key in the [Oxylabs dashboard](https://dashboard.oxylabs.io/?utm_source=github&utm_medium=referral&utm_content=dify-oxylabs-web-api&groupid=877).
2. In Dify, install **Oxylabs Web API** from the Marketplace.
3. Open the plugin under **Tools**, authorize it, and paste the key into **Web API key**. Dify checks the key when you save it, and rejects an invalid key with a message.

### Credentials and connection

The plugin needs one credential, the Web API key. Dify stores it encrypted. The plugin connects to a single host, `https://webapi.oxylabs.io`, over HTTPS, so a self-hosted Dify needs outbound access to that host.

## Usage

**In an Agent app**, add both tools under **Tools** and ask a question. The agent searches first, then reads the pages worth reading:

> What changed in the latest Dify release? Search the web, read the release notes and cite the URL.

**In a Workflow or Chatflow**, add **Web Search** or **Scrape Page** as a Tool node, or give them to an Agent node. Each tool returns:

- `text`: the results as plain text (Web Search) or the page as Markdown (Scrape Page), ready for an LLM node.
- `json`: the same data, structured:
  - Web Search: `{query, results: [{position, title, url, description}]}`
  - Scrape Page: `{url, status_code, request_id, markdown, truncated, total_characters}`

### Parameters

**Web Search**

- `query`: what to search for (required).
- `max_results`: 1-20, 5 by default.
- `location`: a two-letter country code such as `US` or `DE`; results, prices and availability are then the ones someone there would see.

**Scrape Page**

- `url`: an absolute `http(s)` URL (required).
- `render_js`: runs the page's JavaScript first. Use it when a page comes back empty; it is slower.
- `location`: a two-letter country code to fetch the page from.
- `device`: `desktop` (default) or `mobile`.
- `max_characters`: cuts the Markdown at this length so it fits the model's context; 40000 by default, `0` for the whole page.

Most pages return within seconds. When a page takes longer than a minute, the plugin queues it and waits for the result, up to 4 minutes in total.

## Errors

Errors stop the tool with a message instead of returning empty results:

- **401**: the key was rejected. Check it in the plugin's settings.
- **429 QUOTA_EXCEEDED**: the plan's quota is used up. Top it up in the dashboard.
- **Did not finish in time**: the page took more than 4 minutes. Try again, or without `render_js`.

Failed requests are not retried automatically, and error messages never include the key.

## Privacy

Queries, URLs and your key are sent only to the Oxylabs Web API. See [PRIVACY.md](PRIVACY.md) and the [Oxylabs privacy policy](https://oxylabs.io/legal/privacy).

## Support

Email serps_ai_integrations@oxylabs.io, or open an issue at https://github.com/oxylabs/dify-oxylabs-web-api/issues.

## License

MIT
