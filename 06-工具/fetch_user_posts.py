"""抓取抖音用户主页作品列表（滚动加载，最多 N 屏）。"""
import asyncio, json, sys
from dy_lib import new_ctx, attach, HIT


async def main(sec_uid, out, scrolls=8):
    p, browser, ctx = await new_ctx()
    page = await ctx.new_page()
    attach(page, ["aweme/post"])
    url = f"https://www.douyin.com/user/{sec_uid}"
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=45000)
    except Exception as e:
        print("goto warn:", e)
    await page.wait_for_timeout(5000)

    for i in range(scrolls):
        await page.evaluate("window.scrollBy(0, window.innerHeight*0.9)")
        await page.wait_for_timeout(2200)
        print(f"scroll {i+1}, captured bodies: {len(HIT)}")

    items = {}
    for _, b in HIT:
        try:
            d = json.loads(b)
        except Exception:
            continue
        for a in (d.get("aweme_list") or []):
            aid = a.get("aweme_id")
            if not aid:
                continue
            st = a.get("statistics", {}) or {}
            items[aid] = {
                "aweme_id": aid,
                "desc": (a.get("desc") or "").replace("\n", " "),
                "duration": (a.get("video") or {}).get("duration"),
                "digg": st.get("digg_count"),
                "comment": st.get("comment_count"),
                "share": st.get("share_count"),
                "collect": st.get("collect_count"),
                "create_time": a.get("create_time"),
                "play_url": ((a.get("video") or {}).get("play_addr") or {}).get("url_list", [None])[0],
            }

    lst = list(items.values())
    lst.sort(key=lambda x: -(x.get("digg") or 0))
    with open(out, "w", encoding="utf-8") as f:
        json.dump(lst, f, ensure_ascii=False, indent=2)
    print(f"=== got {len(lst)} posts -> {out} ===")
    for x in lst[:15]:
        dur = (x["duration"] or 0) / 1000
        print(f'{x["aweme_id"]}  {dur:5.1f}s  赞{x["digg"]:>7}  转{x["share"]:>6} 藏{x["collect"]:>6}  {x["desc"][:40]}')

    await browser.close()
    await p.stop()


asyncio.run(main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 8))
