# 投稿の Pull Request に付けるコメントの文を作る
#   python pr_note.py <owner/repo> <枝の sha> <positions/….json>… → 標準出力に Markdown
import json, math, os, sys
sys.stdout.reconfigure(encoding="utf-8")
repo, sha, files = sys.argv[1], sys.argv[2], sys.argv[3:]
plain = lambda s: "".join(c for c in str(s or "") if c.isalnum() or c in " _-.")[:40]   # 送った人の書いた字は、記号を落としてから載せる（@ の呼び出し・リンク・画像を作らせない）
print("新しい投稿です。手の画像と数字を見て、Merge か Close を決めてください。\n")
for f in files:
    try:
        d = json.load(open(f, encoding="utf-8")); a = os.path.join(os.path.dirname(f), "author.json")
        print(f"### {plain(d['avatar'])}（名前: {plain(d.get('author')) or 'なし'}、爪 {len(d['nails'])} 本）\n")
        if os.path.exists(a):
            m = {n["finger"]: n for n in json.load(open(a, encoding="utf-8"))["nails"]}
            print("作者のものとの差（甘皮の点、mm）\n\n| 指 | 差 |\n|---|---|")
            for n in d["nails"]:
                o = m.get(n["finger"])
                if o: print(f"| {plain(n['bone'])} | {math.dist([float(v) for v in n['cut']], [float(v) for v in o['cut']]):.2f} |")
        else: print("作者のものは無いアバターです。")
    except Exception as e: print(f"読めないファイルです（{type(e).__name__}）。check の結果を見てください。")
    print(f"\n![手の画像](https://github.com/{repo}/blob/{sha}/{f[:-5]}.jpg?raw=true)\n")
