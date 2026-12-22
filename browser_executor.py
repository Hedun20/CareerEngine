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

def prepare_documents(page, allowed_origins, uploads, private_root):
    """Upload only explicitly selected files inside the private document root."""
    from pathlib import Path
    root = Path(private_root).resolve(strict=True)
    allowed = {origin(item) for item in allowed_origins}
    validated = []
    for selector, filename in uploads.items():
        path = Path(filename).resolve(strict=True)
        if not path.is_relative_to(root) or not path.is_file():
            raise PermissionError("Document outside private root")
        if path.suffix.lower() not in {".pdf", ".docx"}:
            raise ValueError("Unsupported document type")
        validated.append((selector, path))
    for selector, path in validated:
        if origin(page.url) not in allowed:
            raise PermissionError("Unexpected navigation")
        locator = page.locator(selector)
        if locator.count() != 1:
            raise ValueError("Upload mapping ambiguous")
        locator.set_input_files(str(path))
    return {"state":"prepared","submitted":False,"uploads":len(validated)}

def prepare_selects(page, allowed_origins, selections):
    allowed = {origin(item) for item in allowed_origins}
    for selector, value in selections.items():
        if origin(page.url) not in allowed:
            raise PermissionError("Unexpected navigation")
        locator = page.locator(selector)
        if locator.count() != 1:
            raise ValueError("Selection mapping ambiguous")
        locator.select_option(value=value)
    return {"state":"prepared","submitted":False}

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
