# positions/ から index.json を作り直す（Merge のあとに流す。GitHub Actions に置く）
#   python build_index.py <repo フォルダ> [pulls.tsv]
#   index.json は「データベース」の一覧（2026-12-20 ユーザー）。ブラウザのページ（/db）と、ゆにつめの「ID を入れて適用」が読む
#   ID: 使う人の投稿 = 送ったときの受付番号（UTM00001。Pull Request の番号 − NUM_BASE。受け口の worker.js の receipt と同じ式）
#       オフィシャル（author.json）= avatars.json に書いた固定の番号（UTMA00001）。一度付けた番号は変えない・使い回さない
#   pulls.tsv: Merge 済みの Pull Request を 1 行ずつ「番号<TAB>枝の名前<TAB>題」。投稿のファイル名は枝 submit/<名前> と同じなので、番号が分かる
#   check.py を通らないファイルは一覧に載せない（ここが関所。2026-12-19）。ゆにつめもページも、一覧に載ったものしか見ない
import json, os, re, sys
from datetime import date
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check

def numbers(tsv, base):
    """投稿のファイル名 → ID。題の頭の番号と食いちがったら止める（NUM_BASE が受け口とずれているしるし）"""
    out = {}
    for line in open(tsv, encoding="utf-8") if tsv else []:
        n, ref, title = (line.rstrip("\r\n").split("\t") + ["", ""])[:3]
        if not ref.startswith("submit/"): continue
        k = int(n) - base
        if k <= 0: continue   # 公開の前の試し
        no = f"UTM{k:05d}"; m = re.match(r"UTM(\d+)\b", title)
        if m and int(m[1]) != k: sys.exit(f"#{n}: 計算した番号 {no} と題の番号 UTM{m[1]} がちがう。NUM_BASE を受け口（wrangler.toml）とそろえる")
        out[ref[len("submit/"):]] = no
    return out

def main(repo, tsv=None, base=0):
    root = os.path.join(repo, "positions"); out = []; nums = numbers(tsv, base); seen = {}
    p = os.path.join(repo, "avatars.json"); book = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {"ids": {}, "names": {}}
    for guid in sorted(os.listdir(root)):
        g = os.path.join(root, guid)
        if not os.path.isdir(g): continue
        entries = []
        for f in sorted(os.listdir(g)):
            if not f.endswith(".json"): continue
            errs = check.check(os.path.join(g, f))
            if errs: print(f"載せない: positions/{guid}/{f}（{' / '.join(errs)}）"); continue
            d = json.load(open(os.path.join(g, f), encoding="utf-8")); own = f == "author.json"; no = book["ids"].get(guid, "") if own else nums.get(f[:-5], "")
            if not no: print(f"ID が無い: positions/{guid}/{f}（" + ("avatars.json の ids に足す" if own else "Merge 済みの Pull Request が見つからない") + "。一覧には出るが、ゆにつめでは使えない）")
            elif no in seen: sys.exit(f"ID {no} が 2 つある: {seen[no]} と positions/{guid}/{f}")
            else: seen[no] = f"positions/{guid}/{f}"
            entries.append({"id": no, "file": f"positions/{guid}/{f}", "image": f"positions/{guid}/{f[:-5]}.jpg",
                            "author": str(d.get("author") or ("unitsume" if own else ""))[:40], "date": str(d.get("date", ""))[:10],
                            "official": own, "ver": d.get("ver", 1), "nails": len(d.get("nails", []))})
        if not entries: continue
        entries.sort(key=lambda e: (not e["official"], e["date"], e["id"]))   # オフィシャル → 古い順
        first = json.load(open(os.path.join(repo, entries[0]["file"]), encoding="utf-8")); name = first.get("avatar", ""); jp, en = book["names"].get(name, ["", ""])
        out.append({"guid": guid, "avatar": name, "jp": jp, "en": en, "body": first.get("body", ""), "bones": first.get("bones", []), "default": entries[0]["file"], "entries": entries})
    idx = {"format": "unitsume-pos-index", "ver": 1, "built": date.today().isoformat(), "avatars": out}
    json.dump(idx, open(os.path.join(repo, "index.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"index.json: {len(out)} 体、{sum(len(a['entries']) for a in out)} 件、ID {len(seen)} 件")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "repo"), sys.argv[2] if len(sys.argv) > 2 else None, int(os.environ.get("NUM_BASE") or 0))
