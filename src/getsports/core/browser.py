from playwright.sync_api import sync_playwright

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"


def fetch_html_browser(url: str, wait_selector: str | None = None, timeout_ms: int = 45000) -> str:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(user_agent=UA)
        page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)

        if wait_selector:
            page.wait_for_selector(wait_selector, timeout=timeout_ms)

        # dá um respiro pra carregar cards/imagens/etc
        page.wait_for_timeout(1200)

        html = page.content()
        browser.close()
        return html
