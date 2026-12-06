# _make_manifest.py — 生成 B1 段 manifest（SHA256 + 规格）
import hashlib, json, sys, pathlib

run_dir = pathlib.Path(sys.argv[1])
seg = sys.argv[2]
title = sys.argv[3]
model = sys.argv[4]
chars = int(sys.argv[5])
dur = float(sys.argv[6])
sents = int(sys.argv[7])
date = sys.argv[8]

out = run_dir / "out"
names = [f"final_{seg}.mp4", f"final_{seg}.ass", "poster.jpg", "qa_sheet.jpg"]
files = {}
for n in names:
    p = out / n
    b = p.read_bytes()
    files[n] = {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}

man = {"course": "构成（平面、色彩、立体）", "model": model, "chars": chars,
       "duration_s": dur, "sentences": sents, "files": files,
       "seed": f"{seg} {title}", "produced": date}
(out / "_manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"manifest 写入 {out / '_manifest.json'}")
for n, v in files.items():
    print(f"  {n}: {v['bytes']} B  {v['sha256'][:16]}…")
