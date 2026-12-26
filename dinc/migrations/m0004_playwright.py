"""Load web pages in a real browser (Playwright) instead of downloading the HTML."""

# Open WebUI keeps these in its own database, so the docker-compose.yml entries
# only reach installs made from now on and existing ones have to be edited here.
ENGINE_KEY = "web.loader.engine"
WS_URL_KEY = "web.loader.playwright_ws_url"
WS_URL = "ws://playwright:3000"

# What the loader looks like when nobody has touched it. Anything else (firecrawl,
# tavily, exa, ...) is a deliberate choice, so it is left alone.
UNTOUCHED_ENGINES = ("", "safe_web")


def openwebui(ctx):
    current = ctx.openwebui.get(ENGINE_KEY, WS_URL_KEY)

    engine = current.get(ENGINE_KEY) or ""
    if engine in UNTOUCHED_ENGINES:
        ctx.openwebui.set({ENGINE_KEY: "playwright"})
        ctx.log("Set Open WebUI's web page loader to Playwright.")
    else:
        ctx.log(f"Left the web page loader on {engine!r}, which you picked yourself.")

    if not current.get(WS_URL_KEY):
        ctx.openwebui.set({WS_URL_KEY: WS_URL})
        ctx.log(f"Pointed Playwright at {WS_URL}, the playwright container.")
