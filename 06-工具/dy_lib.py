"""抖音抓取公共库：Playwright 驱动系统 Edge，拦截 web 接口响应。"""
import asyncio, json, os
from playwright.async_api import async_playwright

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36")

HIT = []  # [(url, body)]


async def new_ctx(headless=True):
    p = await async_playwright().start()
    browser = await p.chromium.launch(
        executable_path=EDGE, headless=headless,
        args=["--no-sandbox", "--disable-gpu",
              "--disable-blink-features=AutomationControlled"],
    )
    ctx = await browser.new_context(user_agent=UA,
                                    viewport={"width": 1280, "height": 900})
    return p, browser, ctx


def attach(page, matchers):
    """matchers: 列表，URL 含任一关键字就抓取"""
    async def on_resp(resp):
        try:
            u = resp.url
            if any(m in u for m in matchers) and resp.status == 200:
                body = await resp.text()
                if body.strip().startswith("{"):
                    HIT.append((u, body))
        except Exception:
            pass
    page.on("response", on_resp)


def dig(o, key, out):
    if isinstance(o, dict):
        if key in o:
            out.append(o[key])
        for v in o.values():
            dig(v, key, out)
    elif isinstance(o, list):
        for v in o:
            dig(v, key, out)
