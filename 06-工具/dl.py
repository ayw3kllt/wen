"""按 aweme_id 下载视频到 dl/ 目录。"""
import json, os, sys, urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36")
HEAD = {"User-Agent": UA, "Referer": "https://www.douyin.com/"}


def get(url, path):
    req = urllib.request.Request(url, headers=HEAD)
    with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
        while True:
            c = r.read(1 << 20)
            if not c:
                break
            f.write(c)


def main(js, ids):
    data = {x["aweme_id"]: x for x in json.load(open(js, encoding="utf-8"))}
    os.makedirs("dl", exist_ok=True)
    for aid in ids.split(","):
        aid = aid.strip()
        it = data.get(aid)
        if not it or not it.get("play_url"):
            print("SKIP", aid, "no url")
            continue
        out = f"dl/{aid}.mp4"
        if os.path.exists(out) and os.path.getsize(out) > 100000:
            print("EXIST", out)
            continue
        try:
            get(it["play_url"], out)
            print("OK", out, f"{os.path.getsize(out)/1e6:.1f}MB")
        except Exception as e:
            print("FAIL", aid, e)


main(sys.argv[1], sys.argv[2])
