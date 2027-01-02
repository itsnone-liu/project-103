# -*- coding: utf-8 -*-
"""批量准备：12 镜 ref2va（S01 已完成）。
每镜：参考帧＝首末状态的无字幕窗口帧＋提示词（风格继承＋硬运动纪律＋接触规则）。"""
import sys, json
from pathlib import Path
import av

sys.stdout.reconfigure(encoding='utf-8')
G1 = Path(r'D:\AI-Teaching-Assistant\groups\g1')
ST = G1 / 'sol-high-run02' / 'studio'
E7 = G1 / 'exp7-diffusion'
REF = E7 / 'ref'
REF.mkdir(exist_ok=True)
FINAL = ST / 'final.mp4'

# (id, 替换区间, 首状态窗口, 末状态窗口, 每窗口取帧数)
SHOTS = [
    ('S02', (182, 330),   (165, 180),  (318, 330), 2, 2),
    ('S03', (330, 484),   (318, 330),  (428, 482), 2, 2),
    ('S04', (484, 560),   (428, 482),  (428, 482), 2, 1),
    ('S20', (3030, 3184), None,        (3172, 3184), 0, 3),
    ('S21', (3184, 3355), (3172, 3184), (3338, 3355), 2, 2),
    ('S22', (3355, 3543), (3338, 3355), (3531, 3543), 2, 2),
    ('S23', (3543, 3707), (3531, 3543), (3687, 3707), 2, 2),
    ('S24', (3707, 3884), (3687, 3707), (3862, 3884), 2, 2),
    ('S45', (7195, 7357), (7345, 7357), (7855, 7872), 2, 2),
    ('S46', (7357, 7497), (7345, 7357), (7481, 7497), 2, 2),
    ('S47', (7497, 7676), (7481, 7497), (7664, 7676), 2, 2),
    ('S48', (7676, 7872), (7664, 7676), (7855, 7872), 2, 2),
]

need = set()
picks = {}
for sid, rng, w0, w1, n0, n1 in SHOTS:
    picks[sid] = []
    for w, n in ((w0, n0), (w1, n1)):
        if w is None or n == 0:
            continue
        a, b = w
        for k in range(n):
            fi = a + (b - a) * (k + 0.5) // n
            fi = int(fi)
            picks[sid].append(fi)
            need.add(fi)
print('需要的参考帧:', sorted(need))

c = av.open(str(FINAL))
frs = {}
for i, f in enumerate(c.decode(video=0)):
    if i in need:
        frs[i] = f.to_image()
    if i >= max(need):
        break
c.close()

for sid, fl in picks.items():
    for fi in fl:
        p = REF / f'{sid}_ref_{fi}.png'
        frs[fi].save(p)
print('参考帧已存', sum(len(v) for v in picks.values()), '张 →', REF)

# ---------- 提示词 ----------
HEAD = """Generate one continuous shot of an adult-education course video about density and crowding, in the exact art style of the attached reference images: same flat vector illustration style, same warm paper-sand palette with deep-teal accents, same big-headed rounded simplified figures with dot eyes, same prop design (arched window, door sign plate, numbered printer plates, counter, floor), same soft warm lighting and paper-grain texture. Same campus print room, same characters as in the references."""

MOTION_HEAD = """MOTION (follow strictly):
- Camera: framing completely fixed for the entire clip - no zoom, no pan, no reframing; the window, ceiling, counter and door positions never move; no object ever enters or leaves the frame except the figures explicitly described below.
- One single continuous take: no cuts, no scene changes, no teleporting, no backward jumps; smooth natural motion between consecutive frames.
- Cast: keep the same set of people for the whole clip; nobody appears, disappears or changes clothes."""

TAIL = """All plates and signs stay blank flat rectangles; no readable text anywhere in the frame."""

BEATS = {
 'S02': """- Beat: the student in the terracotta jacket, holding her white drawing tube close to her chest, walks forward and carefully squeezes sideways through the group of students waiting in front of the printers, turning her shoulders to pass between them, heading toward the pickup counter.
- Contact discipline: she passes close to the waiting students but never overlaps or passes through anyone; each figure stays a clearly separate silhouette; the waiting students shift their weight slightly as she passes but keep their positions.
- Cast: exactly six people (her plus five waiting students) for the whole clip.""",
 'S03': """- Beat: the student stands still in the middle of the print room facing the room; she slowly turns her head left and right as she scans the printers, the queue and the counter, visibly thinking.
- Contact discipline: she stays in place the whole time; only her head and eyes move; the five queuing students stand still.
- Cast: exactly six people for the whole clip.""",
 'S04': """- Beat: the student takes a small notebook and pencil from her jacket, writes a short note with two quick strokes, closes the notebook and looks up toward the room.
- Contact discipline: she stays in place; the five queuing students stand still.
- Cast: exactly six people for the whole clip.""",
 'S20': """- Beat: late afternoon in the same print room; the queue of students still waits in front of the printers; the student in the terracotta jacket stands beside the pickup counter looking across the crowded room; static tableau, the queue sways gently in place, she looks and does not move.
- Contact discipline: everyone keeps their position; nobody walks.
- Cast: exactly six people for the whole clip.""",
 'S21': """- Beat: evening warm interior light; the student sits at a study table in the print room, bent over a large drawing, pencil working steadily; behind her students walk past and stand chatting; she keeps working but her shoulders tense slightly.
- Contact discipline: she stays seated at the table; background people walk calmly along clear paths, never overlapping her; eight people total including her.
- Cast: exactly eight people for the whole clip.""",
 'S22': """- Beat: night, warm interior light; the wall-mounted TV screen glows softly showing a football match; the same group of eight students stands and sits close together around the screen; as a goal is scored they raise their arms and cheer together; the student in the terracotta jacket joins the cheering with a relieved smile.
- Contact discipline: the crowd celebrates in place; figures stay separate clear silhouettes; nobody leaves the frame.
- Cast: exactly eight people for the whole clip.""",
 'S23': """- Beat: night, same room; near the screen some students cheer with raised arms while others turn away covering their ears, frowning at the noise; the student in the terracotta jacket stands between the two groups looking uncertain.
- Contact discipline: people move in place; no one crosses the whole frame; figures stay separate clear silhouettes.
- Cast: exactly eight people for the whole clip.""",
 'S24': """- Beat: daylight again; the student pushes the door on the right and steps back into the print room, stopping just inside the doorway, looking at the queue of students in front of the printers.
- Contact discipline: she enters within the first second, takes two steps and stops; the queuing students stand still; nobody overlaps.
- Cast: exactly six people for the whole clip.""",
 'S45': """- Beat: the redesigned print room in daylight with a clear pickup line marked on the floor from the door to the counter; the student enters through the door and walks smoothly along the marked line toward the pickup counter, passing beside the short lines without crossing them; steady progress, slowing to a stop at the counter by the end.
- Contact discipline: she never crosses or overlaps any waiting line; every figure keeps clear space.
- Cast: exactly seven people (her, two short lines of two, one counter staff, one seated) for the whole clip.""",
 'S46': """- Beat: the same redesigned room; students waiting for binding stand in two short separate lines at two binding stations; one student sits at a table behind a low screen working quietly; the student in the terracotta jacket stands at the counter picking up her print.
- Contact discipline: people shift gently in place; no one walks across the frame.
- Cast: exactly seven people for the whole clip.""",
 'S47': """- Beat: the student stands between two zones: on one side a lively group near the TV screen, on the other a quiet corner with a low screen and an empty table; she glances at the lively group, then turns toward the quiet corner and takes two calm steps toward it.
- Contact discipline: only she moves; the others stay in place; figures never overlap.
- Cast: exactly seven people for the whole clip.""",
 'S48': """- Beat: daylight; the student stands in the middle of the calm reorganized print room slowly looking around: short lines at the binding stations, people at the counter, a quiet corner with one seated student; she takes a slow breath and looks toward the door.
- Contact discipline: she remains roughly in place, only her head turns; everyone else moves gently in place.
- Cast: exactly seven people for the whole clip.""",
}

shots = []
for sid, rng, w0, w1, n0, n1 in SHOTS:
    a, b = rng
    dur = round((b - a) / 25, 2)
    txt = HEAD + "\n" + MOTION_HEAD + "\n" + BEATS[sid] + "\n" + TAIL
    pf = REF / f'{sid}_prompt.txt'
    pf.write_text(txt, encoding='utf-8')
    imgs = [f'ref/{sid}_ref_{fi}.png' for fi in picks[sid]]
    shots.append({"id": sid, "kind": "ref2va", "prompt_file": str(pf).replace(str(E7) + '\\', ''),
                  "images": imgs, "duration": dur, "steps": 4, "megapixels": 2.07})
    print(f"{sid} [{a},{b}) {b-a}f={dur}s refs={len(imgs)}")

# 等批令：先写好但不提交
(E7 / 'shots13.json').write_text(json.dumps({"stage": "sol-batch", "shots": shots}, ensure_ascii=False, indent=1), encoding='utf-8')
print('\nshots13.json 就绪（12 镜，等眼检通过后 --go 提交）')
