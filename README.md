# Oxylabs Web API Dify

[![Oxylabs promo code](https://raw.githubusercontent.com/oxylabs/product-integrations/refs/heads/master/banners/163-dify-web-api.png)](https://oxylabs.io/products/web-api?utm_source=github&utm_medium=referral&utm_content=dify-oxylabs-web-api&utm_campaign=banner&groupid=877)

<p align="left">
  <a href="https://oxylabs.io/?utm_source=github&utm_medium=referral&utm_content=dify-oxylabs-web-api&utm_campaign=banner&groupid=877"><img src="https://img.shields.io/badge/%F0%9F%9A%80_Get_Started-FF6B35?style=for-the-badge" alt="Get started"></a>
  <a href="https://developers.oxylabs.io/products/web-api?utm_source=github&utm_medium=referral&utm_content=dify-oxylabs-web-api&utm_campaign=banner&groupid=877"><img src="https://img.shields.io/badge/%F0%9F%93%9A_Documentation-4A90E2?style=for-the-badge" alt="Documentation"></a>
  <a href="https://dashboard.oxylabs.io/?utm_source=github&utm_medium=referral&utm_content=dify-oxylabs-web-api&utm_campaign=banner&groupid=877"><img src="https://img.shields.io/badge/%F0%9F%93%8A_Dashboard-2EA44F?style=for-the-badge" alt="Dashboard"></a>
  <a href="https://discord.gg/Pds3gBmKMH"><img src="https://img.shields.io/badge/%F0%9F%92%AC_Discord-5865F2?style=for-the-badge" alt="Discord"></a>
  <a href="https://www.youtube.com/@oxylabs"><img src="https://img.shields.io/badge/%E2%96%B6%EF%B8%8F_YouTube-FF0000?style=for-the-badge" alt="YouTube"></a>
</p>

Search the web and read any page from your Dify agents and workflows with the [Oxylabs Web API](https://oxylabs.io/products/web-api?utm_source=github&utm_medium=referral&utm_content=dify-oxylabs-web-api&groupid=877). CAPTCHA handling, JavaScript rendering and browser parameter configuration are included, so JavaScript-heavy and complex sites come back as clean Markdown.

Source code: https://github.com/oxylabs/dify-oxylabs-web-api

- [What does this Dify plugin do?](#what-does-this-dify-plugin-do)
- [Tools](#tools)
- [Setup](#setup)
  - [Credentials and connection](#credentials-and-connection)
- [Usage](#usage)
  - [Parameters](#parameters)
- [Errors](#errors)
- [Practical use cases](#practical-use-cases)
- [Why choose Oxylabs?](#why-choose-oxylabs)
- [FAQ](#faq)
- [Learn more](#learn-more)
- [Privacy](#privacy)
- [Support and contacts](#support-and-contacts)
- [License](#license)

## What does this Dify plugin do?

[Dify](https://dify.ai) builds LLM apps — agents, chatflows and workflows — out of nodes and tools.
On its own, a Dify app only knows what is in its prompt and knowledge base; it cannot look something
up on the live web. This plugin gives it two tools that can: one that searches the web and returns
ranked results, and one that loads a single URL and returns its content as Markdown an LLM can read.

Both run on the Oxylabs Web API, so the request leaves from a residential proxy in the country you
pick and comes back parsed. Pages that plain HTTP clients can't load reliably, or that build themselves
with JavaScript, still return usable content.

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

## Practical use cases

| Use case | How the tools are used |
| --- | --- |
| Research agents with citations | **Web Search** finds sources, **Scrape Page** reads them, and the agent answers with the URLs it used |
| RAG on live pages | A workflow scrapes a list of URLs on a schedule and writes the Markdown into a Dify knowledge base |
| Competitor and price monitoring | **Scrape Page** with a `location` returns the prices and availability shown in that market |
| Localized market research | **Web Search** with a country code shows what users there actually see, not your server's view |
| Lead enrichment | A workflow searches for a company, then scrapes its site for the details the CRM is missing |
| News and brand monitoring | A scheduled chatflow searches a brand name and summarizes what is new |

## Why choose Oxylabs?

- **Improves web access reliability:** CAPTCHA handling, JavaScript rendering and browser
  parameter configuration included, so pages come back as content.
- **Built-in proxy management:** a 177M+ rotating proxy pool across 195 countries, with no IPs for
  you to rotate or retire.
- **LLM-ready output:** Markdown by default, so pages drop straight into a prompt or a knowledge
  base without an HTML parser in between.
- **Pay for results, not attempts:** you are charged for successfully delivered results — see
  [pricing](https://oxylabs.io/products/web-api/scrape/pricing?utm_source=github&utm_medium=referral&utm_content=dify-oxylabs-web-api&groupid=877).
- **One key, many frameworks:** the same Web API key works in Dify, MCP clients, LangChain, the
  Vercel AI SDK and plain HTTP.
- **Support around the clock:** 24/7 support, trusted by 15,000+ clients globally.

To evaluate our products before purchasing, you may request a free trial by submitting an inquiry.
Free trials are subject to approval and involve no upfront commitment.

## FAQ

### What does the plugin add that Dify doesn't have?

Live web access with proxy rotation, CAPTCHA handling and JavaScript rendering. Dify's own nodes
can call a URL, but they request it directly from your Dify instance, with no proxy, no country
targeting and no rendering, so complex and JavaScript-heavy pages come back empty or incomplete.

### Does it work on self-hosted Dify?

Yes. The plugin talks to one host, `https://webapi.oxylabs.io`, so a self-hosted instance only needs
outbound HTTPS access to that address.

### Where is my API key stored?

In Dify, encrypted, as a plugin credential. It is sent only to the Oxylabs Web API and never appears
in tool output or error messages.

### Can I get search results for a specific country?

Yes. Set `location` to a two-letter country code such as `US` or `DE`, and the search or page fetch
is made from that country.

### A page comes back empty — what should I change?

Turn on `render_js` for that call. The page is then loaded in a browser before it is converted to
Markdown. It is slower and uses more credits, so leave it off when a page does not need it.

### How do I keep long pages inside the model's context?

Use `max_characters`. The default of 40,000 characters suits most models; set `0` to get the whole
page, and the result tells you when it was truncated.

### Is web scraping legal?

Scraping publicly available data is generally allowed, but the answer depends on your jurisdiction,
the type of data you collect and how you use it. Respect each site's terms, avoid personal data and
get legal advice for your specific project.

## Learn more

- [Oxylabs Web API documentation](https://developers.oxylabs.io/products/web-api?utm_source=github&utm_medium=referral&utm_content=dify-oxylabs-web-api&groupid=877) — all endpoints, parameters and request samples.
- [Web API pricing](https://oxylabs.io/products/web-api/scrape/pricing?utm_source=github&utm_medium=referral&utm_content=dify-oxylabs-web-api&groupid=877)
- [All Oxylabs integrations](https://oxylabs.io/resources/integrations?utm_source=github&utm_medium=referral&utm_content=dify-oxylabs-web-api&groupid=877)

Other AI framework integrations: [Oxylabs MCP server](https://github.com/oxylabs/oxylabs-mcp), [Web API MCP server](https://github.com/oxylabs/web-api-mcp), [Oxylabs for LangChain](https://github.com/oxylabs/langchain-oxylabs), [Oxylabs tools for the Vercel AI SDK](https://github.com/oxylabs/oxylabs-ai-sdk), [Oxylabs Web API for OpenClaw](https://github.com/oxylabs/openclaw-oxylabs-web-api), [Oxylabs Web API for Hermes Agent](https://github.com/oxylabs/hermes-oxylabs-web-api), [Oxylabs Agent Skills](https://github.com/oxylabs/agent-skills)

## Privacy

Queries, URLs and your key are sent only to the Oxylabs Web API. See [PRIVACY.md](PRIVACY.md) and the [Oxylabs privacy policy](https://oxylabs.io/legal/privacy).

## Support and contacts

- **Plugin issues:** [open an issue](https://github.com/oxylabs/dify-oxylabs-web-api/issues) or email [serps_ai_integrations@oxylabs.io](mailto:serps_ai_integrations@oxylabs.io)
- **Product support:** [support@oxylabs.io](mailto:support@oxylabs.io), or live chat on the [Oxylabs Dashboard](https://dashboard.oxylabs.io/?utm_source=github&utm_medium=referral&utm_content=dify-oxylabs-web-api&groupid=877)
- **Community:** join us on [Discord](https://discord.gg/Pds3gBmKMH), watch on [YouTube](https://www.youtube.com/@oxylabs) and follow Oxylabs on [GitHub](https://github.com/oxylabs)

For enterprise inquiries, contact your dedicated account manager.

## License

MIT
