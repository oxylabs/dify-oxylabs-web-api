from dify_plugin import DifyPluginEnv, Plugin

# Scrapes that need rendering can take a few minutes (see tools/oxylabs_client.py).
plugin = Plugin(DifyPluginEnv(MAX_REQUEST_TIMEOUT=300))

if __name__ == "__main__":
    plugin.run()
