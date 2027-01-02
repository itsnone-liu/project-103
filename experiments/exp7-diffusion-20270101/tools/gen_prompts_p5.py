# -*- coding: utf-8 -*-
"""sol 替换镜提示词生成：共享人物/世界/风格圣经 + 逐镜动作（英文，t2v 配方）。"""
from pathlib import Path

E7 = Path(r'D:\AI-Teaching-Assistant\groups\g1\exp7-diffusion')
PD = E7 / 'prompts'
PD.mkdir(exist_ok=True)

CHAR = """<Subject 1> is a young adult female college student drawn as a flat simplified vector figure: round simplified head slightly larger than realistic, black chin-length bob hair, terracotta hooded zip jacket #B4755C over a cream top, dark slim trousers, black backpack, carrying a white drawing tube held low in her hand; clean rounded silhouette, small dark dot eyes, simple line mouth, calm friendly expression, relaxed posture, adult but stylized proportions; her face stays fully visible throughout - she never raises the paper to her face."""

WORLD_DAY = """<Subject 2> is a tidy campus print room in the same flat vector illustration world: bright and airy, light paper-sand walls with large empty areas, one deep-teal accent wall, two simple large teal-green printer boxes along the left wall, a simple light wooden pickup counter in the center-right, a door on the far right, plain beige floor; exactly five students in muted-colored casual clothes (sage green, slate blue, denim, mustard, cream) standing in a simple evenly spaced line in front of the printers, each a clean simplified silhouette with dot eyes; this exact set of people stays the same for the whole clip; minimal furniture, generous negative space, no clutter."""

WORLD_NIGHT = """<Subject 2> is the same tidy campus print room at night in the same flat vector illustration world: warm cozy interior light, light paper-sand walls with large empty areas, one deep-teal accent wall, two simple teal-green printer boxes along the left wall, a simple light wooden pickup counter in the center-right, a door on the far right, plain beige floor, a simple wall-mounted TV screen above the counter glowing warm; exactly eight students in muted-colored casual clothes gathered around the screen and tables, each a clean simplified silhouette with dot eyes; this exact set of eight people stays the same for the whole clip; minimal furniture, generous negative space, no clutter."""

WORLD_NEW = """<Subject 2> is the same tidy campus print room after redesign, in daylight, same flat vector illustration world: bright and airy, light paper-sand walls with large empty areas, one deep-teal accent wall, two simple teal-green printer boxes along the left wall, a simple light wooden pickup counter in the center-right, a plain beige floor with a clear pickup line marked as a simple dashed path from the door to the counter, a door on the far right, a low plain screen beside a quiet corner table; exactly six students in muted-colored casual clothes in two short separate lines plus one seated in the quiet corner, each a clean simplified silhouette with dot eyes; this exact set of people stays the same for the whole clip; minimal furniture, generous negative space, no clutter."""

STYLE = """Modern flat vector-style illustration for an adult-education explainer video, drawn like high-quality courseware artwork: clean simplified shapes with crisp edges, warm soft window daylight from the left side, no ceiling lamps, no harsh contrast, the frame reads as warm cream and light beige with teal used only as accent - light paper-sand walls #C5C49C, beige floor #C7B288, deep-teal accent wall #28434F, teal-green machines #4A7470, warm mustard-yellow small accents, sage/slate/cream clothing, the protagonist's warm terracotta jacket #B4755C as the strongest accent; the walls carry a few simple flat narrative props (one arched window, a small door sign plate, one framed poster) drawn as simple flat shapes; figures with rounded big-headed stylized proportions like quality modern explainer animation, relaxed varied poses, faces highly simplified - small dark dot eyes, simple short line mouth, no nose detail; even soft lighting, only simple flat single-tone shadow shapes; a faint paper-grain print texture over everything; no gradients, no glow, no complex machinery, no clutter, no photorealism, no 3D, no semi-realistic faces, no realistic body proportions, no cute chibi exaggeration. All in-scene plates and signs are plain flat color rectangles with nothing written on them; no readable text anywhere in the frame."""

CAM = "Camera: static shot, no camera movement, no zoom, no pan."""

SHOT_DEF = [
    ('S01', 32, 182, 'enter_see_queue', WORLD_DAY, 'day',
     "Action: the door on the right opens inward and the student steps into the print room carrying her drawing tube; she walks a few steps forward into the room and slows down, stopping as she notices the line of students queuing in front of the printers; she stands still looking at the queue. She enters within the first second and never leaves the frame; after stopping she remains still. The queuing students stand in place and do not move."),
    ('S02', 182, 330, 'squeeze_through', WORLD_DAY, 'day',
     "Action: the student walks forward from the right side of the frame and squeezes sideways through the group of students waiting in front of the printers, holding her drawing tube close to her chest and turning her shoulders to pass between them, heading toward the pickup counter. Her position makes steady continuous forward progress from right to left-center with no reversal; the waiting students stay in place, shifting only slightly as she passes."),
    ('S03', 330, 484, 'scan_thinking', WORLD_DAY, 'day',
     "Action: the student stands still in the middle of the print room facing the room; she slowly turns her head left and right as she scans the printers, the queue and the counter, visibly thinking; the queue inches forward slowly. She stays in place the whole time; only her head and eyes move."),
    ('S04', 484, 560, 'note_answer', WORLD_DAY, 'day',
     "Action: the student takes a small notebook and pencil from her jacket, writes a short note with two quick strokes, closes the notebook and looks up toward the room. Calm short beat; she remains in place."),
    ('S20', 3030, 3184, 'room_unchanged', WORLD_DAY, 'day',
     "Action: late afternoon in the print room; the queue of students still waits in front of the printers, machines run; the student stands beside the pickup counter looking across the crowded room. Static tableau; the queue sways gently in place, she looks and does not move."),
    ('S21', 3184, 3355, 'drawing_behind_crowd', WORLD_NIGHT, 'night',
     "Action: evening; the student sits at a study table in the print room, bent over a large drawing, pencil working steadily; behind her students walk past and stand chatting, their motion continuous around her; she keeps working but her shoulders tense slightly. She stays seated at the table; background people keep moving calmly."),
    ('S22', 3355, 3543, 'night_cheer', WORLD_NIGHT, 'night',
     "Action: night; the wall-mounted TV screen shows a football match; around the screen the same group of eight students stands and sits close together; as a goal is scored they raise their arms and cheer together; the student in the red jacket joins the cheering with a relieved smile. The crowd celebrates in place; nobody leaves the frame."),
    ('S23', 3543, 3707, 'night_mixed', WORLD_NIGHT, 'night',
     "Action: night, same room; near the screen some students cheer with raised arms, while others turn away covering their ears, frowning at the noise; a visible mix of joy and irritation in the crowded room; the student in the red jacket stands between the two groups looking uncertain. People move in place; no one crosses the whole frame."),
    ('S24', 3707, 3884, 'reenter_day', WORLD_DAY, 'day',
     "Action: daylight again; the student pushes the door on the right and steps back into the print room, stopping just inside the doorway, looking at the queue of students in front of the printers. She enters within the first second, takes two steps and stops; the queuing students stand still."),
    ('S45', 7195, 7357, 'walk_pickup_line', WORLD_NEW, 'day',
     "Action: the redesigned print room in daylight; the student enters through the door on the right and walks smoothly along the clear pickup line marked on the floor toward the pickup counter, passing beside the short lines without crossing them; steady continuous progress from the door to the center, no reversal, slowing to a stop at the counter."),
    ('S46', 7357, 7497, 'two_binding_lines', WORLD_NEW, 'day',
     "Action: the same redesigned room; students waiting for binding stand in two short separate lines at the two binding stations; one student sits at the table behind the low screen, working quietly; the student in the red jacket stands at the counter picking up her print. People shift gently in place; no one walks across the frame."),
    ('S47', 7497, 7676, 'quiet_corner_choice', WORLD_NEW, 'day',
     "Action: the student stands between two zones: on one side a lively group of students near the TV screen, on the other side a quiet corner with a low screen and an empty table; she glances at the lively group, then turns toward the quiet corner and takes two calm steps toward it. Only she moves; the others stay in place."),
    ('S48', 7676, 7872, 'calm_ending', WORLD_NEW, 'day',
     "Action: daylight; the student stands in the middle of the calm reorganized print room slowly looking around: short lines at the binding stations, people at the counter, a quiet corner with one seated student; she takes a slow breath and looks toward the door. She remains roughly in place, only her head turns; everyone else moves gently in place."),
]

for sid, a, b, slug, world, daynight, action in SHOT_DEF:
    dur = (b - a) / 25
    ret_char = "fully_preserved - keep her black chin-length bob hair, red hooded jacket, cream top, dark trousers, black backpack and white drawing tube identical in every frame; no face drift, no change of clothing."
    ret_world = "fully_preserved - keep the room layout, machines, counter, stations, wall colors and the positions of background students consistent in every frame; background people do not teleport or change clothes."
    txt = f"""subject_definitions:
{CHAR}
{world}

summary:
One shot of an adult-education course video about density and crowding, set in a campus print room. Beat: {slug}.

retention_analysis:
<Subject 1> (appears throughout): {ret_char}
<Subject 2> (appears throughout): {ret_world}

detailed_description:
{STYLE}
Setting: {world.split('world:', 1)[1].strip() if 'world:' in world else world}
{CAM}
Continuity discipline: this is ONE single continuous take from the first frame to the last - no cuts, no scene changes, no camera reframing; the camera framing, the background layout, the wall positions and the set of people present in the room stay exactly the same for the entire clip; nobody appears or disappears midway; the number of people in the frame never changes.
{action} Motion discipline: every figure moves in one clear direction with no backward jumps; positions change smoothly between consecutive frames; no sudden appearance or disappearance of people; no crowd teleporting.

overall_soundscape: quiet print-room ambience, soft footsteps, faint machine hum, distant murmur.
non_diegetic_music: none.
"""
    (PD / f'p5_{sid}_{slug}.txt').write_text(txt, encoding='utf-8')
    print(f'{sid} [{a},{b}) {b-a}f={dur:.2f}s -> prompts/p5_{sid}_{slug}.txt')

# 试点：只交 S01
import json
shots = [{"id": f"R{sid}", "kind": "t2v", "prompt_file": f"prompts/p5_{sid}_{slug}.txt",
          "duration": round((b - a) / 25 + 0.8, 2), "steps": 4} for sid, a, b, slug, w, d, act in SHOT_DEF]
json.dump({"stage": "sol-replace-pilot", "shots": shots[:1]},
          (E7 / 'shots9.json').open('w'), ensure_ascii=False, indent=1)
print('试点 shots9.json =', shots[:1])
