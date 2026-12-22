"""Prepare explicitly mapped fields on an authorized site; never submit."""
from urllib.parse import urlsplit

def origin(url):
    p = urlsplit(url)
    if p.scheme != "https" or not p.hostname or p.username or p.password:
        raise ValueError("HTTPS origin required")
    return (p.scheme, p.hostname, p.port or 443)

def prepare_form(page, url, allowed_origins, fields):
    allowed = {origin(item) for item in allowed_origins}
    if origin(url) not in allowed:
        raise PermissionError("Site not authorized")
    page.goto(url, wait_until="domcontentloaded")
    if origin(page.url) not in allowed:
        raise PermissionError("Unexpected redirect")
    completed = []
    for selector, value in fields.items():
        if origin(page.url) not in allowed:
            raise PermissionError("Unexpected navigation")
        locator = page.locator(selector)
        if locator.count() != 1:
            raise ValueError("Field mapping ambiguous")
        locator.fill(value)
        completed.append(selector)
    return {"state":"prepared","fields":completed,"submitted":False}

def open_private_browser(profile_path):
    """Caller owns returned Playwright manager and context; close both."""
    from playwright.sync_api import sync_playwright
    manager = sync_playwright().start()
    try:
        context = manager.chromium.launch_persistent_context(profile_path, headless=False)
    except Exception:
        manager.stop()
        raise
    return manager, context
