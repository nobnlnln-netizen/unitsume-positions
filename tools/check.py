# 送られてきたポジションの確かめ（PD08c: 数の範囲は見ない。読めないファイルだけはじく）
#   python check.py <file.json|folder> ...   → 1 件ずつ OK / NG と理由。NG が 1 つでもあれば終了コード 1
#   GitHub Actions で Pull Request ごとに流す想定。最後に見て決めるのは作者（画像と数字）
import json, os, sys

IMG_MAX = 200 * 1024   # 手の画像 1 枚 200 KB まで（PD08c）

def check(path):
    errs = []
    try:
        d = json.load(open(path, encoding="utf-8"))
    except Exception as e:
        return [f"読めない JSON: {e}"]
    if d.get("format") != "unitsume-pos": errs.append("format が unitsume-pos でない")
    if d.get("ver") != 1: errs.append(f"ver {d.get('ver')} は読めない（1 だけ）")
    if not d.get("guid") and not d.get("body"): errs.append("guid も body も無い（どのアバターか分からない）")
    if d.get("license") != "CC0-1.0": errs.append("license が CC0-1.0 でない（同意が無い）")
    nails = d.get("nails")
    if not isinstance(nails, list) or not nails: errs.append("nails が無い")
    else:
        seen = set()
        for n in nails:
            fi = n.get("finger")
            if not isinstance(fi, int) or not 0 <= fi <= 9: errs.append(f"finger {fi} が 0〜9 でない"); continue
            if fi in seen: errs.append(f"finger {fi} が 2 回"); seen.add(fi)
            seen.add(fi)
            for k in ("cut", "side", "up", "fwd"):
                v = n.get(k)
                if not (isinstance(v, list) and len(v) == 3 and all(isinstance(x, (int, float)) for x in v)): errs.append(f"finger {fi} の {k} が数 3 つでない")
    img = os.path.splitext(path)[0] + ".jpg"
    if not os.path.exists(img): errs.append("手の画像（同じ名前の .jpg）が無い")
    elif os.path.getsize(img) > IMG_MAX: errs.append(f"画像が {os.path.getsize(img)//1024} KB（200 KB まで）")
    return errs

def files(args):
    for a in args:
        if os.path.isdir(a):
            for r, _, fs in os.walk(a):
                for f in sorted(fs):
                    if f.endswith(".json") and f != "index.json": yield os.path.join(r, f)
        else: yield a

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    bad = 0
    for p in files(sys.argv[1:]):
        e = check(p); bad += bool(e)
        print(("OK  " if not e else "NG  ") + p + ("" if not e else "\n    " + "\n    ".join(e)))
    sys.exit(1 if bad else 0)
