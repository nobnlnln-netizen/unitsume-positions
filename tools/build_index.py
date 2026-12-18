# positions/ から index.json を作り直す（Merge のあとに流す。GitHub Actions に置く想定）
#   python build_index.py <repo フォルダ>
#   ゆにつめの「取ってくる」（押したときだけ、PD09）は index.json を読み、要るファイルと画像だけを取る
#   同じアバターに何件もあれば、作者のもの（author.json）を既定にし、ほかは「使う人のもの」として並べる（PD08）
#   check.py を通らないファイルは一覧に載せない（無料の private ではブランチ保護が使えないので、ここを関所にする。2026-12-19）
#   ゆにつめは一覧に載ったものしか取らないので、間違って Merge しても使う人には届かない
import json, os, sys
from datetime import date
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check

def main(repo):
    root = os.path.join(repo, "positions"); out = []
    for guid in sorted(os.listdir(root)):
        g = os.path.join(root, guid)
        if not os.path.isdir(g): continue
        entries = []
        for f in sorted(os.listdir(g)):
            if not f.endswith(".json"): continue
            errs = check.check(os.path.join(g, f))
            if errs: print(f"載せない: positions/{guid}/{f}（{' / '.join(errs)}）"); continue
            d = json.load(open(os.path.join(g, f), encoding="utf-8"))
            img = f[:-5] + ".jpg"
            entries.append({"file": f"positions/{guid}/{f}", "image": f"positions/{guid}/{img}" if os.path.exists(os.path.join(g, img)) else "",
                            "author": d.get("author") or ("unitsume" if f == "author.json" else ""), "date": d.get("date", ""),
                            "official": f == "author.json", "ver": d.get("ver", 1), "nails": len(d.get("nails", []))})
        if not entries: continue
        first = json.load(open(os.path.join(repo, entries[0]["file"]), encoding="utf-8"))
        entries.sort(key=lambda e: (not e["official"], e["date"]))   # 作者のもの → 古い順
        out.append({"guid": guid, "avatar": first.get("avatar", ""), "body": first.get("body", ""), "bones": first.get("bones", []), "default": entries[0]["file"], "entries": entries})
    idx = {"format": "unitsume-pos-index", "ver": 1, "built": date.today().isoformat(), "avatars": out}
    json.dump(idx, open(os.path.join(repo, "index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"index.json: {len(out)} 体、{sum(len(a['entries']) for a in out)} 件")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "repo"))
