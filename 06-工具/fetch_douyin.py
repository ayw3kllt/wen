"""抓取抖音单个视频详情 + 无水印播放地址（Playwright 驱动系统 Edge）。"""
import sys, json, asyncio, re
from playwright.async_api import async_playwright

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

async def main(vid):
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            executable_path=EDGE,
            headless=True,
            args=["--no-sandbox", "--disable-gpu", "--disable-blink-features=AutomationControlled"],
        )
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 800},
        )
        page = await ctx.new_page()

        captured = {}

        async def on_resp(resp):
            try:
                if "aweme/detail" in resp.url or "aweme/v1/web/aweme/detail" in resp.url:
                    if resp.status == 200:
                        body = await resp.text()
                        captured["detail"] = body
            except Exception:
                pass

        page.on("response", on_resp)

        url = f"https://www.douyin.com/video/{vid}"
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=45000)
        except Exception as e:
            print("goto warn:", e)

        # 等待 detail 响应出现
        for _ in range(15):
            if "detail" in captured:
                break
            await page.wait_for_timeout(1000)

        await browser.close()

        if "detail" not in captured:
            print("FAIL: 未捕获到 aweme/detail 响应")
            return

        d = json.loads(captured["detail"])
        aweme = None
        # 多种可能的路径
        for path in [
            lambda: d.get("aweme_detail"),
            lambda: d.get("data", {}).get("aweme_detail"),
            lambda: d.get("data", {}).get("detail"),
        ]:
            try:
                aweme = path()
                if aweme:
                    break
            except Exception:
                continue

        if not aweme:
            # 递归找
            def find(o):
                if isinstance(o, dict):
                    if "aweme_id" in o and "video" in o and "desc" in o:
                        return o
                    for v in o.values():
                        r = find(v)
                        if r:
                            return r
                elif isinstance(o, list):
                    for v in o:
                        r = find(v)
                        if r:
                            return r
            aweme = find(d)

        if not aweme:
            print("FAIL: 无法从响应中定位 aweme 对象")
            with open("_raw_detail.json", "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False, indent=2)
            print("原始响应已存 _raw_detail.json")
            return

        # 提取信息
        video = aweme.get("video", {})
        play_addr = video.get("play_addr", {})
        url_list = play_addr.get("url_list", [])
        play_url = url_list[0] if url_list else None

        # 优先取无水印源
        uri = play_addr.get("uri", "")
        # 替换 playwm -> play (去水印)
        if play_url:
            play_url = play_url.replace("playwm", "play").replace("_wm", "")

        author = aweme.get("author", {})
        stats = aweme.get("statistics", {})
        music = aweme.get("music", {})

        info = {
            "aweme_id": aweme.get("aweme_id"),
            "desc": aweme.get("desc"),
            "create_time": aweme.get("create_time"),
            "duration": video.get("duration"),
            "width": video.get("width"),
            "height": video.get("height"),
            "play_url": play_url,
            "uri": uri,
            "author": {
                "nickname": author.get("nickname"),
                "uid": author.get("uid"),
                "sec_uid": author.get("sec_uid"),
                "follower_count": author.get("follower_count"),
            },
            "stats": {
                "digg_count": stats.get("digg_count"),
                "comment_count": stats.get("comment_count"),
                "share_count": stats.get("share_count"),
                "collect_count": stats.get("collect_count"),
            },
            "music_title": music.get("title"),
        }
        with open("aweme_detail.json", "w", encoding="utf-8") as f:
            json.dump(info, f, ensure_ascii=False, indent=2)

        print("=== 抓取成功 ===")
        for k in ["aweme_id", "desc", "duration", "width", "height"]:
            print(f"{k}: {info[k]}")
        print(f"作者: {info['author']['nickname']} (粉 {info['author']['follower_count']})")
        print(f"赞 {info['stats']['digg_count']} 评 {info['stats']['comment_count']} 转 {info['stats']['share_count']} 藏 {info['stats']['collect_count']}")
        print(f"播放地址: {play_url}")

asyncio.run(main(sys.argv[1]))
