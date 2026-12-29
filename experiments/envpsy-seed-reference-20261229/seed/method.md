# 从教材到有声影像｜《看不见的气泡》同系列制作方法

种子：astra63-run01，环境心理学第六章第一节。**先让学生作一次选择，最后让他用学到的东西改掉原方案。** 全片用同一份录音时间轴驱动画面、字幕、音乐和拟音。换教材时，保留这两条工作方法，不保留原片的故事和造型。

**使用顺序**：第 1 章定教学动作 → 第 2 章定人物、现场、图解、文字的画法 → 第 3 章搭工程 → 第 4、5 章录音定时 → 按第 3 章先看样帧再分卷出片 → 第 6 章验成片 → 第 7 章排错。分工时把第 1 章的新分镜和第 2 章参数一并交给绘制者，允许读种子源码和抽帧。只发色板会丢掉关节、遮挡、笔触和运动。

**最小交接单**：每场交一行“目标动作｜教材依据及限制｜起态/终态｜侧视或俯视｜录音编号和换字块｜揭晓与停顿｜声音事件｜验收办法”。开工前先挑最难一场，在新工程里验证能画出同一对象的两种视角、讲到哪里才发生变化、如何从末帧验结论。三项中有一项说不清，先改分镜。

| 标签 | 新片怎么用 | 不要混入 |
|---|---|---|
| 【骨架】 | 可直接复用工程实现，包括读写、对时、编码、烧字、量测。换工程路径、数据和接口绑定。 | 旧句号、卷号、时长限制、片名及缓存 |
| 【模式】 | 保留构造顺序、参数量级和检验方法，按新对象**重写**路径、动作、图解和声音设计。 | 把人物换色就算新角色；给动物套人的关节 |
| 【示例】 | 只解释本片为何这样做，**不可照抄**到新片。 | 原台词、研究数字、人物外形、场景坐标、配乐和事件表 |

下文代码是按职责截取或等价整理的片段，共用所在节说明的变量，不是一份自顶向下执行的程序。数字分三种：**设定**来自脚本，**实测**来自本包成片或注明的原检验记录，**建议**是迁移时新增的检查，不冒充原程序硬阈值。帧号从 0 起，录音编号从 1 起，区间左闭右开，时间单位秒，画布单位 px，旋转用弧度。

## 1. 论证法｜先写学生的动作，再写解说

### 1.1 把课本压成一张决策表

1. **读受众和动词，不先摘定义。** 本节面向自学的环境艺术设计学生。把目标改写成能观察的输出：从行为认距离、用阈值解释一次退身、用数值查座位。每个输出至少配一处让学生自己判断的镜头。若只出现过术语、学生没有机会使用它，就还没教完。
2. **逐条抄准事实边界。** 建四列：原文事实与适用对象｜容易误读成什么｜用什么可见变化区分｜结尾怎么验。术语、单位、对照组、时限、限定语一同入表；自己编的尺寸另列为算例。数字用图上写法和口读写法各校一遍。只用新教材给的事实，不把上一节结论带过去。
3. **找两个不能互相代答的问题。** 本片前半“他靠多近，我开始不自在？”量个体在当时的反应；后半“我们要做什么，隔多远合适？”查活动的参考区间。前者用人喊停，后者用图纸和尺子。先把会混的两件事拆开，再提供数表，避免学生反用数表诊断每个人。
4. **按证据删材料。** 直接支撑判断、反驳误解或供改图验算的保留；重复结论的实验、研究数量、全部影响因素和各区间近远端不逐条讲。删完倒查目标，不可为省时删掉研究对象或把“几乎”改成“零”。新教材只有一条机制时，用“看见什么 → 为什么 → 改一个条件会怎样”，不硬凑四段或两张表。

【示例】以下是选择证据的结果，不是下一片的知识清单。

| 教材原意 | 要阻止的误读 | 可拍成的检验 |
|---|---|---|
| 从 3 m 外接近；有点不舒服是 D1 不适阈，相当不舒服是 D2 止步距离；小于 D1 才是个人空间 | 第二次喊停才开始不适；50 cm 是统一红线 | 人不动，对方走两次；第一次切俯视填内侧，第二次保留第一根线。退身近景划掉假设的 50 cm，改指当时的不适阈。 |
| 阅览室半小时内离座，受侵犯组 70%，对照组 13% | 把百分比当人数，或以为人总会躲 | 先收肩、竖书、离开，再揭两组同尺度格子；随后换到利益相关的排队，圈反而缩小。 |
| 霍尔的对象是美国西北部中产阶级；密切、个人、社会、公共依次为 0–0.45、0.45–1.20、1.20–3.60、3.60–7.60 m | 把密切说成亲密，把参考说成强制 | 同一近距先拥抱再争执；从手能否碰到、能否看全身拉到讲课。再以一进一退限定个体差异。 |
| 促膝交谈从 0.75–1.20 m 起步，最远 2.10 m；朝向也影响交往 | 转过来就够；所有人都应靠近 | 自拟背对背、相距 2.40 m，先转，仍超 0.30 m，再移至试值 1.00 m。陌生人场景另留独坐端。 |

### 1.2 先排观察顺序，再分录音

【示例】六段按成片主场景起点分。录音可以跨转场；这些时长是预算参照，不是六个固定模板。

| 秒｜录音 | 观众先做什么 | 画面怎样给答案，为什么放在这里 |
|---|---|---|
| 0–27.82｜1–4 | 你累了，空位坐不坐？换成设计师又会数几个座位？ | 湖边侧视留空 → 平面数三位 → 加上人的边界，圆扩成片名。先让“放得下”和“愿意用”冲突。 |
| 27.82–95.48｜5–15 | 追踪看不见的边界，预测何时喊停 | 侧面看柱与锥、跟人移动；实验全景和主观近景交替，回到同一基线核两次停点。用生活误解检查是否听懂。 |
| 95.48–150.19｜16–24 | 判断人是防卫、离开、靠近还是绕行 | 行为 → 比例 → 排队反例 → 默立与交谈时同一行人的直行/绕行。改变情境而保留识别点，排除“总是越远越好”。 |
| 150.19–234.06｜25–37 | 换问法，再按行为认区间 | 深底个体问题切浅底活动问题；总表 → 四个案例沿用同一角标 → 回表改成适用限制 → 进退舞。先看全貌，再逐项找到证据。 |
| 234.06–279.86｜38–44 | 在揭晓前指出两处问题 | 给原图、停顿、转椅、切侧面验视线、量尺、回原图移位。每次只改一个变量，学生能说明第一步为什么还不够。 |
| 279.86–305.52｜45–48 | 重答开头，不把朋友方案套给陌生人 | 一段绕铰点转成 L 形，交谈与独处并存。回到湖边，同一人这次自己落座；最后留水声和题名。 |

【模式】每条先填“学生要看哪里｜起态 → 动词 → 终态｜旁白及换字点｜哪个词才揭答案｜留给判断的时间”。侧视给姿态，俯视给间隔和路径，近景给感受，数表只承担比较。若关掉字幕后起、终帧没有可指出的差异，补动作或改镜位，不再加一段解释。

【示例】一行是一次连续录音，竖线只切字幕。用这一行走通从台词到验收的全过程：
```text
量一量，两个人隔了两米四。|椅子还背对背。|你打算先改哪儿？
```
【示例】第 39 条：字幕 240.76、243.24、244.72 起；先显示跨两人中心的尺寸，朝外的视线保持可见，问号从末块前 .39 秒开始淡入，伴奏在问句处收住。录音时间轴 246.24 结束，下一条 248.80 开始，留 2.56 秒；字幕尾 246.40 到下一条字幕头 248.72 只有 2.32 秒。量的是两种间隔，不要混用。

【模式】用同类预算估稿：本片 SRT 按连续相接的字幕归组，48 条、96 块，单块/双块/三块的录音分别 4/40/4 条；按汉字范围“一–龥”计 1,141 字，含停顿约 224 字/分钟。先用这密度估长，录完按实际采样和逐句留白重算。超长先去重复例证，短了补一次预测或对照，不靠全片匀速拉伸。原委托 280–330 秒，新片以新委托为准。

【模式】换题练习：若教材只给出三类自助机使用距离的相对次序，先问“同一条等候线能否通用”，让同一人换机器，在同一平面上比较，再让学生调整线位。只画教材能支持的远近关系，不自造米数或沿用本片四段。这样换的是要验证的变量，不只是片名。

## 2. 视觉语言·逐类元素｜先把一帧画对，再让证据动起来

### 2.1 四类共用：颜色、线、纸纹和坐标

【模式】不是照片推拉，也不是几张静态课件。每帧用 Cairo 画矢量路径，Pillow 造字形蒙版，OpenCV 处理像素。以下七组按 `draw.py` 声明顺序分组；颜色名也是后文代码的变量名。

| 色组 | 设定 hex（顺序对应） | 用途 |
|---|---|---|
| 深青 | ink #132d38、deep #0c3943、spruce #125358 | 发、鞋、字、结构线，或整页反白底 |
| 青绿 | jade #218785、mint #8ccaba、sage #b7d6be、sky #a6d6d2 | 远景、水、玻璃、覆盖域、第二组数据 |
| 纸沙 | cream #f8edcf、white #fff6df、paper #f3e7c8、sand #edd193 | 图纸、墙面、亮字、受光面 |
| 黄 | gold #ffb328、lemon #ffdc65 | 角色识别、当前读数、视线交点 |
| 朱橙 | brick #b4382d、red #ef5638、coral #ff8154 | 结构暗面、动作、对比数据、越界 |
| 肤粉 | skin #f8ac79、blush #ef7356 | 肤色、颊色及邻近暖色 |
| 蓝紫 | blue #44618c、lilac #a29fba | 衣物、远处阴影及邻近过渡色 |

【模式】**实测面积，不靠数十六进制相等的像素。** 从 MP4 用 BT.709 解成 RGB24，在原尺寸上取全宽 y=[0,930)，排除字幕带；每像素归给上表 20 色中 RGB 欧氏距离最近者，再按组加总。分母 1,785,600；先量解码像素，不用二次压缩的 JPG。表内为 %，四舍五入。渐变、暗角、混色也被分配，所以“肤粉”不是人物面积，深青不是单个色值的面积。

| 帧 / 秒｜用途 | 深青 | 青绿 | 纸沙 | 黄 | 朱橙 | 肤粉 | 蓝紫 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 240 / 9.60｜湖边现场 | 17.01 | 47.72 | 21.31 | 1.10 | 5.12 | 5.39 | 2.36 |
| 610 / 24.40｜片名页 | 52.97 | 28.15 | 11.06 | 4.79 | 1.02 | 1.12 | 0.89 |
| 950 / 38.00｜人物与形态 | 3.49 | 15.82 | 75.93 | 1.09 | 0.86 | 0.68 | 2.13 |
| 2540 / 101.60｜阅览室 | 28.19 | 25.38 | 19.33 | 2.15 | 17.36 | 3.83 | 3.76 |
| 2965 / 118.60｜百分比图 | 94.01 | 0.79 | 1.24 | 0.20 | 0.87 | 2.15 | 0.74 |
| 3990 / 159.60｜问题页浅底 | 3.45 | 5.44 | 87.89 | 0.55 | 1.48 | 0.61 | 0.59 |
| 4150 / 166.00｜区间表 | 94.40 | 1.29 | 0.94 | 0.62 | 0.31 | 0.43 | 2.00 |
| 6140 / 245.60｜改图前 | 5.63 | 6.13 | 81.15 | 1.10 | 2.35 | 1.43 | 2.22 |
| 6920 / 276.80｜改图后 | 4.75 | 8.78 | 79.58 | 0.54 | 1.69 | 1.47 | 3.19 |

【模式】迁移时按**同功能帧**比：图纸先铺约八成纸沙，反白表约九成深青，现场拆为几层而不套图纸比例。主角衣服在全画面占比很小，靠与环境的色差识别。若图表不易读，先减少底层争色和网格强度，再改字重。上表不是逐帧硬门槛。

【骨架】复测上表；`v` 为 PyAV 解码帧，`palette` 为按表排列的 20 个 hex 字符串。先转有符号数再算距离，避免 uint8 相减回绕。
```python
from av.video.reformatter import Colorspace
from scipy.spatial import cKDTree
rgb24 = v.reformat(format='rgb24', src_colorspace=Colorspace.ITU709).to_ndarray()
pal = [list(bytes.fromhex(h.lstrip('#'))) for h in palette]
_, idx = cKDTree(pal).query(rgb24[:930].reshape(-1, 3).astype('f'))
share = np.bincount(idx, minlength=20) * 100 / len(idx)
print(np.add.reduceat(share, [0, 3, 7, 11, 13, 16, 18]))
```

【模式】原点左上，x 向右、y 向下。正式 `canvas(t)` 的 size=1，1920×1080，RGB24 曲面，Cairo 默认抗锯齿，**整帧超采样 1×，没有 2×/4× 缩回**。近景是局部坐标放大后重画，不是放大一张 1080p 图片。圆头圆接；主体用填色相接，只有结构、接触、表情等处落线。局部线宽会随变换缩放。

【骨架】每帧创建曲面并刷新全局时钟。Windows 小端的 Cairo RGB24 每像素占 4 字节，按 BGRA 读取再丢弃空通道；宽度从 stride 取，防止误把对齐字节读进画面。`stock` 的做法见下方，`c` 是 pycairo。
```python
def canvas(t):
    global C,clock
    clock=t; surf=c.ImageSurface(c.FORMAT_RGB24,1920,1080); C=c.Context(surf)
    C.set_line_cap(c.LINE_CAP_ROUND); C.set_line_join(c.LINE_JOIN_ROUND)
    return surf

def getframe(surf):
    surf.flush(); h,w=surf.get_height(),surf.get_width()
    buf=np.ndarray((h,surf.get_stride()//4,4),np.uint8,buffer=surf.get_data())
    bgr=cv2.cvtColor(buf[:,:w],cv2.COLOR_BGRA2BGR)
    return cv2.add(bgr,stock(w,h),dst=bgr,dtype=cv2.CV_8U)
```
【模式】路径语法：首点定位，二元组直线、六元组三次贝塞尔；开放线不闭合。下列 `D` 指 `import draw as D`，`C` 只在绘图模块内部取当前 context。每个物体的平移、旋转、缩放或裁切都在一次 save/restore 内。
```python
def path(points, fill=None, edge=None, w=1, close=True, dash=None):
    C.new_sub_path(); C.move_to(*points[0])
    for xy in points[1:]:
        if len(xy)==2: C.line_to(*xy)
        else: C.curve_to(*xy)
    if close: C.close_path()
    finish(fill, edge, w, dash)     # 有描边时先 fill_preserve，stroke 后清空 dash

@contextmanager
def at(x=0, y=0, s=1, r=0, sy=None):
    C.save(); C.translate(x,y); C.rotate(r); C.scale(s, s if sy is None else sy)
    try: yield
    finally: C.restore()
```
【模式】`tint(色,α)` 给 RGB 追加透明度，`mix(a,b,u)` 对三通道线性插值；渐变停点等距，给纯 RGB 补 α=1，已有 α 不覆盖。多件一起淡入用 `push_group → 绘制 → pop_group_to_source → paint_with_alpha`，否则重叠部位先变黑。斜排线默认间距 10、宽 1；错列网点默认间距 16、半径 2；只铺在受裁切的材质面。

【模式】纸纹是**固定在屏幕上的一张噪声场**。下段在 `draw.py` 内定义；`np`、`cv2`、`lru_cache` 分别来自 NumPy、OpenCV、functools。三通道共用一值，避免彩点；加法饱和而非溢出。
```python
@lru_cache(2)
def stock(w,h):
    rng=np.random.default_rng(7)
    a=rng.normal(0,4,(h,w)).astype('f')
    for scale,sd in [(2,3),(7,1.8),(55,1.9),(170,1.7)]:
        z=rng.normal(0,sd,(h//scale,w//scale)).astype('f')
        a+=cv2.resize(z,(w,h),interpolation=cv2.INTER_CUBIC)
    for _ in range(w*h//210):
        x,y=rng.integers(w),rng.integers(h)
        tip=(x+int(rng.integers(-4,6)), y+int(rng.integers(-3,4)))
        cv2.line(a,(x,y),tip,float(rng.uniform(-17,14)),1)
    return np.repeat(a.round().astype(np.int8)[:,:,None],3,axis=2)
```
【模式】本机重算原始纸纹：9,874 条纤维，单通道均值 −0.197、标准差 5.545、5%/95% 分位 −9/+9 灰阶。四类画面同用；暗角在字幕**前**画，以 (940,488) 为心、半径 420→1190，ink α 从 0 到 .13；纸纹在字幕**后**加。若背景每帧在爬，先查随机种子和缓存，不用降码率掩盖。

### 2.2 人物｜先搭遮挡关系，再动关节

【模式】为每人登记六个色槽：上衣、衣暗面、裤、脸、发、点缀。再定远景可见的轮廓、跨视角保留的发型或配件、近景表情。先画同一人的侧身站/坐和俯视三张，缩小后只看剪影、主色、朝向能否认出。新人物从骨点、发型、服装路径重写，不把旧人换名。

【示例】黄衣角色六槽依次为 #ffb328、#e47826、#125358、#f8ac79、#132d38、#ef5638；发髻、斜背包和红鞋作第二识别点。帧 950 截 x=[1180,1510)、y=[200,860) 的人物框，含背景和透明罩；按上表近邻，黄组 8.90%、朱橙 5.99%、深青 13.69%。不能把框内比例说成净衣料面积。

【模式】侧面以脚底为局部 (0,0)，横向乘方向 ±1，纵向不翻。站立髋高 175，坐下减 60；肩在髋上约 96，头原点在髋上 137，脸椭圆半轴 33×36。先投影（半轴 104×11、79×6，α .16/.15），再远腿、近腿、背物、远臂、颈、衣片与暗面、头、道具、近臂。道具插在两臂之间，才像被手拿住。

【模式】用同一相位驱动腿和反摆的臂。以下为局部骨点，`walk`、`sit` 为 0–1，`side` 区分远近。先算端点，再以折面包腿、两段圆头线包臂，手掌按肘腕连线转向。
```python
sway=sin(phase)*walk
hip=-175+60*sit-6*abs(sway)
breath=1.9*sin(2.6*t+2*index)
for side in (-1,1):
    lift_y=-max(0,side*cos(phase))*walk*29
    foot_x=side*16+side*sway*76+sit*(78+side*5)
    knee_x=.55*foot_x+18+28*sit+.7*max(0,-lift_y)
    knee_y=.56*hip-43*sit
    wrist_swing=-side*sway*52
# 肩、肘、腕由新动作指定；近袖基宽 30，远袖 28
w=30 if near else 28
line(sx,-96,ex,ey,shade,w+4); line(ex,ey,wx,wy,shade,w-1)
line(sx,-97,ex,ey,cloth,w);   line(ex,ey,wx,wy,cloth,w-5)
hand_angle=atan2(wy-ey,wx-ex)
```
【模式】后腿色向 ink 混 .55；近袖向暗面混 .23。衣褶/口袋 2–2.5，扣子半径 2.5，袖口 5，鞋边 1.5–1.6。眼半轴 2.05×3.25，闭眼弧 1.8，眉 2.1，嘴 1.7–1.8；每 3.85 秒闭眼 .15 秒，各人错开 .81 秒。嘴开度超过 .35 才画椭圆，这只是交谈动作，不是对旁白做口型。

【示例】侧脸靠轮廓而非整圈黑描边：先后发，再脸椭圆，接鼻尖、下颌，再盖前发；耳朵、腮红、眼眉、嘴最后落笔。下列只是脸部局部摘录，省去头发与嘴。新片要用新脸型和头发路径；不要只换 `face`。
```python
oval(0,-29,33,36,face)
path([(-10,-44),(29,-44),(30,-28),(39,-17),(32,-15),(32,-2,29,5,19,6),(4,7),(-11,-2)],face)
dot(-9,-18,9,face); arc(-9,-18,5,pi,pi*1.83,tint(brick,.62),1.3)
oval(11,-13,7,4,tint(blush,.68),r=-.13)
if (t+.81*index)%3.85<.15 or mood=='eyes':
    bez([(19,-23),(22,-20,24,-20,26,-23)],ink,1.8)
else: oval(23,-24,2.05,3.25,ink)
```
【示例】读书时两手目标 x=61/99，y=−40−64×lift，书心跟到 y=−38−64×lift，书转角 .18−.53×lift。收肩时先改躯干倾角，再抬书，最后起身移出；只移整个人形，观众就看不到防卫先于离开。

【模式】俯视重画，不把侧身压扁：椅或阴影 → 双脚与裤腿 → 肩背暗面（椭圆半轴 44×68）和上衣（81×121、圆角 34）→ 双臂 → 面、鼻、发顶及配件。鼻在局部 +x 方向、发髻在后，整组绕中心转，视线箭头同角度；否则正反朝向不可辨。换动物或器件时保留层序和运动支点的思路，另定关节与轮廓。

### 2.3 场景｜先固定透视和遮挡，再分配运动

【模式】按远到近列绘制顺序：天/墙渐变 → 远处剪影或窗内小景 → 地面和汇聚线 → 设施后半 → 接触影和人 → 遮住人的桌沿等前半 → 边缘枝叶 → 教学标记。镜头移到哪里，脚与椅腿仍落在同一地面；前景只裁边，不穿过数据。现场的天空、沙地、深色物体配比参照帧 240，室内参照帧 2540；不是每处都放树和红灯。

【示例】日景：天空 sky→cream 到 y=550，三排山用 #b7d6be、#7eb6a8、#589a92；水面从 y=483 起 sky→jade，地面 y=707 起 cream→sand。115 条水纹宽 1.3–4.4，另有 22 道反光；栏杆 11/3，木板亮沿 3、螺帽半径 4。回到同地时天换 #e68570→#ffd276，太阳下移 166，水面底改 blue，保留地平线和人。时间变化服务于“回来再选”。

【示例】以下三笔展示一处木板如何给出厚度，不是新场景的长椅资产。
```python
for j in range(4):
    yy=-256+j*34
    rect(-w/2,yy,w,30,brick,5); rect(-w/2,yy,w,24,coral,5)
    line(-w/2+5,yy+2,w/2-5,yy+2,sand,3)
    for k in (-1,1): dot(k*(w*.5-100),yy+14,4,ink)
```
【模式】小物件也用“暗底 → 露出厚度的主面 → 一根受光线 → 接合点”。室内窗先 clip 后画远楼、树和 α=.21 斜反光，解除裁切再盖 12–13 宽窗棂。地砖横缝按行号平方增距，竖缝上端向画心收；枝干曲线宽 4、叶脉 1.5，用独立固定随机数定叶长，只随时间改转角。下例为等价结构，换新场景的地平线和消失点。
```python
for x in range(-1870,4100,260):
    line(cx+(x-cx)*.24,horizon,x,horizon+680,tint(ink,.18),2)
for j in range(7):
    y=horizon+15*j*j
    line(-90,y,2110,y,tint(ink,.16),2)
with at(x0,y0,scale,base_angle+.03*sin(1.7*t+seed)):
    path([(0,0),(.3*L,-B,.78*L,-.52*B,L,0),(.8*L,.77*B,.37*L,.63*B,0,0)],leaf_color)
```
【模式】镜头先把观察中心移到原点、缩放、再落到画心，Cairo 调用顺序为 translate(960,540) → scale(z) → translate(−x,−y)。参数 `u` 先截断到 [0,1]，再用 `u²(3−2u)` 缓起停。远景小动和证据大动分开：新镜头要能回答“为什么推/拉”。

【示例】开头 .30–4.70 秒从 1.36 拉到 1，露出整张长椅和两端；阅览室推到 1.34 再随离开拉回；试衣店由 1.67 到 1，正好从局部变为全身。不要在需要读固定刻度时给刻度和人物各自独立的缩放。

### 2.4 信息图｜先声明示意还是可量测

【模式】**示意**只表达方向、顺序、内外。图纸网格默认步长 54，线宽 1.5，普通线 α=.07，每五格 α=.14，交叉短标宽 2、半长 6、α=.28。关系环填充 α=.16，实边宽 3、α=.95，外扩 10/6 再画宽 2、虚线 [3,11]。把半透明罩拆为后片 → 人 → 前缘高光，不透明实心圆会盖掉动作。

【示例】侧面罩上缘 y=−419、腰 y=−181，下端收到 ±16；后片横向透明度 .40/.09/.27，前腰线虚段 [7,6]。俯视通行对照先画两圈和直箭头，再把人转向彼此、合成一圈，同时换成绕行点列。两条路径共用起终方向，才能比较。环半径不换算为米。

【模式】**比例图**保持分母、单位、时限和基线一致。百分数可排成 25 列×4 行，每格 25×25，中心距 35，圆角 5，底部短线宽 3。下例把原片的动画判定整理为共用整数计数，防止中间帧数字和点亮数差一格；终值以原文核准。
```python
n=round(progress*percent)                  # progress 由本组揭晓锚点算出
for i in range(100):
    x=x0+(i%25)*35; y=y0+(i//25)*35
    rect(x-12,y-12,25,25,active if i<n else tint(mint,.19),5)
    line(x-7,y+7,x+7,y+7,deep if i<n else spruce,3)
txt(label_x,label_y,f'{n}%',78,active,'e','l')
```
【示例】帧 2965 的底为 deep，受侵犯组 coral、对照组 mint。按 RGB 三通道各距目标 ≤16 单独计，三色在上方 930 行分别占 86.12%、1.17%、0.53%（与近邻法不同）。从 (469,364) 和 (469,594) 起每格取中心 9×9，第一组均值 R>100、第二组 G>130，实际 70/13 格。屏上标“每格代表一个百分点”；人数未知不画成 100 名被试。

【模式】**可量测图**先写单位、测量端点和比例，再由同一个变量计算坐标、尺寸线和数字。用双端三角、竖端线 ±16、主线宽 3，延长线宽 2；文字避开端点。总表的行色、顺序、区间来自同一数据表，切案例时只点亮当前项。

【示例】改图平面比例 400 px/m，测两位使用者中心，角度 `u` 和移位 `v` 分开动；剖面读尺另用 543 px/m。下段只解释本算例，别把两个比例混用。
```python
half=480-280*v
for i,d in enumerate((1,-1)):
    x=960-d*half; angle=pi*(1-u) if i==0 else -pi*u
    topview(x,495,angle,i,1.52,True)
dim(960-half,960+half,736,ink)
txt(960,734,'%.2f m'%(2*half/400),46,lemon if v<.98 else mint,'m')
# 独立读尺页：q、v2、w2 依次揭开起步上端、最远值、原图值
x=290+(.75+.45*q+.90*v2+.30*w2)*543
```
【示例】帧 6140 两端落点 x=480、1440；帧 6920 为 760、1160，y=751 的暗点均可从成片取到。差 960→400 即 2.40→1.00 m。尺页每 .1 m 一刻，每 .5 m 标数。验算只用这两页，不从装饰尺、侧视人物或总表同心圆推尺寸。

### 2.5 文字页｜标题、判断句、表、角标各司其职

【模式】标题用思源宋体 CN Bold（`h`），正文/标签用微软雅黑粗/常规（`b/n`），数值单位用 Consolas Bold（`m`），百分数 Arial Bold（`e`），序号与问号 Georgia Italic（`i`）。先量实际墨迹框再对齐，横排中、左、右分别减去宽度的 .5、0、1 倍，y 永远指字形框中心，不是基线。标题不另加虚拟描边；细分隔线 2–3，强调线 5–7。

【模式】Pillow 逐字时用前缀实测长度，不用“汉字数×字号”去排混合单位。`f` 为字体对象，`sw` 为描边宽度。`letters` 缓存 400 项，字体缓存 128 项。下段是 A8 蒙版关键路径，`c` 为 cairo；颜色由调用者先设在当前 `C` 上。
```python
l,t,r,b=f.getbbox(text,stroke_width=sw)
w=r-l+gap*(len(text)-1); h=b-t
im=Image.new('L',(w+8,h+8)); d=ImageDraw.Draw(im)
if gap:
    for j,ch in enumerate(text):
        d.text((4-l+round(f.getlength(text[:j]))+j*gap,4-t),ch,font=f,fill=255,stroke_width=sw)
else: d.text((4-l,4-t),text,font=f,fill=255,stroke_width=sw)
s=c.ImageSurface(c.FORMAT_A8,w+8,h+8)
a=np.ndarray((h+8,s.get_stride()),np.uint8,buffer=s.get_data())
a[:,:w+8]=im; s.mark_dirty()
C.mask_surface(s,x-{'c':.5,'l':0,'r':1}[align]*w-4,y-h*.5-4)
```
【示例】片名帧 610 左文右圆窗：左起 x=154，三级中心 y=234/370/524，字号 31/54/127，字距 4/4/7。左区 x=[95,1035)、y=[175,680)，按各通道 ±16 测得 white 占 5.39%、lemon 占 .49%；不要把整页铺成同亮度的大字。右侧圆窗中心 (1442,480)，外半径约 337、内 315，裁入角色而不挤左列。

【示例】先出章节，再出概念，最后出记忆标题；每级迟 .24 秒、用 .77 秒从下方 26 px 归位，随后伸展下划线。
```python
for j,(s,sz,yy) in enumerate([('环境心理学    /    第六章  第一节',31,234),
                              ('个人空间与人际距离',54,370),('看不见的气泡',127,524)]):
    q=e(dt,-.2+j*.24,.57+j*.24)
    with opacity(q):
        txt(154,yy+26*(1-q),s,sz,lemon if j==0 else white,'h' if j else 'b','l',4 if j!=2 else 7)
```
【模式】问句页留一边给动作，另一边一行概念 47、两行问句 93，行心相隔 127；反问时同步换底和字色。总表每行间隔 158，序号 39、名称 54、区间 43 右对齐；分案例角标固定在左上，503×122，10 宽色条，名称 49、区间 36、四个半径 9 的进度点。表和角标共用索引，读者不必每镜重新找单位。长题先改断句、再重排，字幕另占下方独立带。

## 3. 渲染与编码管线｜一条时间轴，两路生产，一次视频编码

### 3.1 先判定拿到的是参考包还是可重建工程

**本目录是参考包。** 有 `source.md`、原 `brief.md`、18 个 Python 脚本、`captions.srt`、`final.mp4`、`note.md`、`sound_report.md`、`qc.json` 及部分 ASR 配置。当前没有 `script.txt`、`voice/`、`wav/`、`asr.json`、`recognized.json`、`timeline.json`、`mix.wav`、完整模型、`fonts/serif.otf`、分卷或 `rebuild.ps1`。原制作记录说的保留件不等于本包现有件。不要在种子根目录直接重跑，更不要假造丢失的录音。

【骨架】在新片自己的工程目录用 UTF-8 写新 `script.txt`，一行一条、无空行。先备字体与获准使用的语音接口，按下列顺序建立中间件。用相对路径的脚本必须以该工程为工作目录；嵌入式 Python 用 `-X utf8 -B`，本地导入前 `sys.path.insert(0,os.getcwd())`。不要让新工程误读旧编号缓存。

【骨架】执行关系。方括号表示可选复核；首次 ASR 缺失时仍能按字数和能量切分，但不能声称做过交叉识别。
```text
新教材 → 分镜/事实表 → script.txt → speak → voice/NN.mp3 → [checkvoice → asr.json]
                   script.txt + MP3 + [asr.json] → timing → wav/NN.wav + timeline.json + captions.srt
                          [listen → 疑点 → retake → 人选版本并同步原稿/MP3 → 重新对时]
锁定 timeline.json ┬→ score + wav → mix.wav
                   └→ draw → cast → places → part1 → part2 → part3 → film 样帧 → audit_art → film run → reels/
reels/ + mix.wav → join → final.mp4 → verify + 响度复测 + 人工对画复核
```
【骨架】记录环境而非盲装：原工程 Python 3.12.7、PyAV 16.0.1、pycairo 1.29.2 / Cairo 1.18.6、Pillow 12.3.0、NumPy 2.1.3、SciPy 1.14.1、SoundFile 0.12.1、imageio-ffmpeg 0.7.0 内置 FFmpeg 7.1；字形校验另需 fontTools。此机 `cv2.__version__` 实测 4.11.0，`qc.json` 的 opencv-python 分发元数据为 4.13.0.92，不把两者写成同一来源。嵌入版装库须显式指定其 site-packages。

### 3.2 18 个脚本各管什么

每条写明“输入 → 输出；要保留或重写什么”。绘制模块除 `film.py` 外只定义对象/场面供调用，不各自产出一段影片。

1. 【骨架】`assets.py`：从 Adobe Source Han Serif 的 CN Bold 子集、许可证地址和 Systran/faster-whisper-small 资源取件 → `fonts/serif.otf`、`fonts/LICENSE.txt`、`asr/` 下 config.json、tokenizer.json、vocabulary.txt、model.bin。4 线程、超时 120 s，先 `.tmp` 再替换，已有跳过。须先确认允许联网；系统字体不打包。
2. 【骨架】`speak.py`：`script.txt` → `voice/01.mp3` 起的逐条录音，3 线程、去竖线、报每条时长和总时长。只查文件存在，不查文案变更；调用要服务权限及额度。
3. 【骨架】`checkvoice.py`：原始 MP3、原稿、本地 small 模型 → `asr.json` 的逐词时间与概率，中文、CPU int8。无参数全量，指定编号时读取已有 JSON 后局部更新。不是字幕生成器。
4. 【骨架】`timing.py`：原稿、MP3、可选逐词结果 → 24 kHz 浮点 `wav/`、`timeline.json`、`captions.srt`。4 线程、25 fps；只在 WAV 不存在或比 MP3 旧时重转。重写每句 `wait`、变速表和补偿表。
5. 【骨架】`listen.py`：第二套普通话 Paraformer 的 tokens.json、am.mvn、model_quant.onnx 与已变速 WAV → `recognized.json` 和差异行。缺模型会联网取至 `asr/cn/`；`tries` 模式仅盲转候选 MP3 并报近似时长，不会自动选片。
6. 【骨架】`retake.py`：自写的候选字典 → `proof/try/候选号.mp3`，3 线程。候选号不是时间轴句号；另设准用清单，由人把中选文本、音频一起换到新工程，旧 `alts` 全部作废。
7. 【模式】`draw.py`：时间、路径、字体、颜色 → 当前 Cairo 曲面、字形 A8 和最终 BGR 数组。1920×1080，`cv2.setNumThreads(1)`，缓存纸纹和字形；依第 2 章重写画法，不读外部画片。
8. 【模式】`cast.py`：服装色槽、姿态、相位和 `D.clock` → 侧视、俯视、阴影、道具、覆盖域和声纹弧。先做人物三视态校准，换人重写轮廓和动作集；图上的声纹弧不产生声音。
9. 【模式】`places.py`：时间、比例、角度和局部种子 → 湖岸、枝叶、座椅、室内窗灯、图纸网格等绘制函数。按远中近拆层，设施有侧、俯两种表示；换题重做地点和道具。
10. 【示例】`part1.py`：导入时读 `timeline.json` → 时间锚 `A/B/E/END` 及 00–07 场（湖岸、平面、题名、形态、实验、误解、阅览、统计）。保留时间接口，不保留实验坐标；实验内部另切近景与俯视。
11. 【示例】`part2.py`：继承前段函数和锚点 → 08–17 场（排队、穿行、两问、总表、四例、回表、进退舞）。同一 `four` 根据时间分支，`hud` 读同一名称/区间/颜色数组，不能漏改第二次出现的内容。
12. 【示例】`part3.py`：前两段和后部锚点 → 18–22 场（图纸、验尺、回图、折椅、回湖边）。图纸内部插入两次侧视，片尾在总长前 .75 秒起淡出，到前 .025 秒收至 ink。
13. 【骨架】`film.py`：场景表、时间轴和字幕 → 无参 `proof/` 样帧或 `run [卷号…]` 生成 `reels/NN.mp4`。每卷 5 编码线程、独立从 0 计 PTS；`test` 只编 0–74 帧到 99 卷，不是交付卷。换场景表和导入的绘制模块。
14. 【骨架】`layout.py`：相对路径图片 → 终端最近色字符图。默认宽 120，高取原高宽比×.51×宽；参数可写 `proof/01_0.jpg:90:100:80:1800:930`（宽、左、上、右、下）。用于查空位与轮廓，不能代替原尺寸辨字。
15. 【骨架】`audit_art.py`：渲染函数、字体和时间轴 → 字符覆盖、最长字宽、越界候选、`proof/labels.json`。先确保 `proof/` 存在；对各绘制模块替换 `txt` 钩子，改模块名时同步改钩子列表。
16. 【骨架】`score.py`：锁定的时间轴、裁切前的逐条 WAV → `mix.wav`，48 kHz 双声道 PCM_24。24 kHz 建总线，旁白居中，合成音乐、动作、空间声。重写音符、事件表、特例字幕下标和原 48 条断言。
17. 【骨架】`join.py`：按 `sections()` 顺序校验分卷和母带 → `reels.txt`、`main_tmp.mp4`，验过才替换 `final.mp4`。视频流复制，只编码 AAC；修改标题、章节注释及语言元数据。
18. 【骨架】`verify.py`：无参读取合片、时间轴、WAV 和字形 → `proof/decoded/`、`qc.json`；传单卷号仅验该卷视频，不能据此宣称混音已验。换十个特殊抽帧号、原时长断言和必要的样式参数。

### 3.3 让声音而非手填秒数当总钟

【骨架】每行 `i` 是句号，`trim/stop` 为变速后 24 kHz 源中的样本下标；`start/end/next` 是片中帧号，分别为落轨点、按帧取整的语音尾、下一条起点或末尾。`caps` 是一组 `[首帧,尾后帧,原稿文字]`。画面用绝对秒，卷内 PTS 才用相对帧。
```python
T=json.loads(Path('timeline.json').read_text('utf8'))
A={r['i']:r['start']/25 for r in T}; E={r['i']:r['end']/25 for r in T}
B={r['i']:r['caps'][-1][0]/25 for r in T}
last=T[-1]['next']; END=last/25
assert [r['i'] for r in T]==list(range(1,len(T)+1))
assert all(x['next']==y['start'] for x,y in zip(T,T[1:]))
```
【骨架】`B` 是**最后一块字幕的显示起点**，不是固定的第二块，也不是声音起点。对音效，取目标块显示帧加 2 再除以 25。本片一块字幕时 B 甚至早于 A。把句号、块号、事件名并列登记；换稿后逐个检查下标存在，读音所在块正确。最后一行的 `next` 决定全片帧数，不取最后一个字幕尾。

【骨架】新片将画面显示点和声音事件分成两个函数；这是建议的通用写法。对块数越界直接报错，不用钳到最后一块。`T` 保持按录音编号连续排列。
```python
def block_time(i,j,for_sound=False):
    assert 1<=i<=len(T) and 0<=j<len(T[i-1]['caps'])
    return (T[i-1]['caps'][j][0]+(2 if for_sound else 0))/25

def e(t,a,b):
    u=max(0,min(1,(t-a)/(b-a)))
    return u*u*(3-2*u)
```
【示例】第 4 条第三块的显示点 `block_time(4,2)` 为 22.52 秒；音乐锚补两帧后是 22.60 秒，圆擦中点是 23.00 秒。种子 `score.py` 将第 4 条的 `c` 强制指到下标 2，其他默认 1；第 35、39 条还显式传 2。迁移时移除这些特例，按新事件逐一指定。只从 SRT 可恢复显示区间和取整后的 A/E，不能恢复 WAV 的 `trim/stop`。

【示例】以下为 23 个主场景的**切点或擦除中点**，依 `captions.srt` 的组首 +2 帧恢复 A，末块起点恢复 B，再套 `shots`；不是把每行都算一镜。它也给出可从成片查取的索引。

| 卷 | 秒 / 函数 / 进入方式 | 卷 | 秒 / 函数 / 进入方式 |
|---|---|---|---|
| 00 | 0.00 day 切 | 12 | 168.05 closeness 圆 |
| 01 | 12.69 plan1 斜 | 13 | 181.64 personal 斜 |
| 02 | 23.00 title 圆 | 14 | 195.26 boutique 切 |
| 03 | 27.82 shape 斜 | 15 | 212.48 lecture 斜 |
| 04 | 47.79 lab 门 | 16 | 220.47 four 圆 |
| 05 | 81.60 pressure 切 | 17 | 224.58 dance 切 |
| 06 | 95.48 reading 斜 | 18 | 234.06 design 斜 |
| 07 | 107.16 study 门 | 19 | 260.72 measure 门 |
| 08 | 120.16 tickets 斜 | 20 | 272.76 design 切 |
| 09 | 133.84 crossing 圆 | 21 | 279.86 fold 斜 |
| 10 | 150.19 twoquestions 门 | 22 | 293.77 home 圆 |
| 11 | 162.04 four 切 | 片尾 | 305.52，尾后帧 7638 |

【示例】平面切点取 A[3]−.39，题名圆擦中点取 B[4]+.48，实验开门取 A[8]−.61。画面先到、声音再解释；题名反过来由揭晓词触发。段内近景返回原机位时仍按同一绝对时钟算位置，避免人物跳回起步点。

【骨架】给新片填递增的 `shots=[(中点秒,场景函数,方式),…]`，首项从 0 开始。硬切用于立即比较，圆擦跟形状，斜擦换场，门擦打开对照。每次只取前后两场，建议相邻转场中点至少隔 .72 秒。下面 `wipe_path` 仅建立待裁切路径，`rim` 画同形边，均依下段参数实现。
```python
starts=[s[0] for s in shots]
bounds=[0]+[round(t*25) for t in starts[1:]]+[last]
sections=list(zip(bounds,bounds[1:]))
assert all(a<b for a,b in sections)
def frame(f):
    t=f/25; surf=canvas(t); k=bisect_right(starts,t+.36)-1
    st,fn,mode=shots[k]; u=e(t,st-.36,st+.36)
    if k==0 or u>=1 or (mode=='cut' and u>=.5): fn(t)
    else:
        with at(): shots[k-1][1](t)
        if mode!='cut' and u>0:
            with at():
                wipe_path(mode,u); D.C.clip(); fn(t)
            rim(mode,u,lemon if k%2 else coral)
    vignette(); words(f)
    return getframe(surf)
```
【模式】斜擦令 z=−412+2350u，裁切四点 (−550,0)、(z+405,0)、(z,1080)、(−550,1080)，边宽 24；圆擦中心 (960,530)、半径 1123u、边宽 9；门擦矩形左上 (960−962u,−1)、宽 1924u、高 1082，两边各 16。用空填充、空描边留下路径再 clip，不要先 stroke 把路径清掉。字幕不参加场景擦除，每帧最后只画一回。

### 3.4 写分卷、拼接、出母版

【骨架】用 PyAV 的 `VideoReformatter`、`Colorspace`、`Interpolation` 和 `fractions.Fraction`。将 `frame(f)` 的 BGR24 显式转到 ITU709；同时写矩阵、传递特性和原色标记，不能只贴元数据。一个卷用一个临时文件，编码缓冲全部冲出后再替换。
```python
conv=VideoReformatter()
with av.open(str(tmp),'w') as mux:
    s=mux.add_stream('libx264',rate=25)
    s.width,s.height,s.pix_fmt=1920,1080,'yuv420p'; s.codec_context.thread_count=5
    s.options={'crf':'13','preset':'medium','tune':'animation',
        'colorspace':'bt709','color_trc':'bt709','color_primaries':'bt709',
        'x264-params':'keyint=125:min-keyint=15:aq-mode=3:aq-strength=0.72:colorprim=bt709:transfer=bt709:colormatrix=bt709'}
    for f in range(beg,finish):
        v=av.VideoFrame.from_ndarray(frame(f),format='bgr24')
        v=conv.reformat(v,format='yuv420p',dst_colorspace=Colorspace.ITU709,interpolation=Interpolation.BICUBIC)
        v.pts=f-beg; v.time_base=Fraction(1,25)
        for packet in s.encode(v): mux.mux(packet)
    for packet in s.encode(None): mux.mux(packet)
tmp.replace(path)
```
【骨架】不设目标视频码率上限，CRF 控制质量；本片实得 H.264 High，不是把实测 8.711 Mb/s 当下次的 CBR。分卷按整帧切，不丢擦除的半段。可顺序执行；多进程必须分配不重叠卷号，不能多线程共享当前 Cairo context。原片分三进程跑 0–17 偶、奇及 18–22。样帧过关前不出全片。

【骨架】FFmpeg 只接已经锁定的卷和立体声母带；下段 `sections` 是上面算出的列表（原 `join.py` 调 `sections()`）。`new_title/new_chapter` 来自新教材。先核时长再替换，切勿用 `-shortest` 裁掉误差。
```python
ff=imageio_ffmpeg.get_ffmpeg_exe(); files=[]
for i,(a,b) in enumerate(sections):
    p=f'reels/{i:02}.mp4'
    with av.open(p) as c:
        s=c.streams.video[0]
        assert s.frames==b-a and s.duration*s.time_base*25==b-a
    files.append(f"file '{p}'\n")
Path('reels.txt').write_text(''.join(files),'utf8')
assert sf.info('mix.wav').frames==last*1920
subprocess.run([ff,'-loglevel','warning','-nostdin','-y','-f','concat','-safe','0',
    '-i','reels.txt','-i','mix.wav','-map','0:v:0','-map','1:a:0','-c:v','copy',
    '-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart',
    '-metadata','title='+new_title,'-metadata:s:a:0','language=zho',
    '-metadata:s:v:0','language=zho','-metadata','comment='+new_chapter,'main_tmp.mp4'],check=True)
with av.open('main_tmp.mp4') as c:
    assert abs(c.duration/1e6-END)<.032 and c.streams.video[0].frames==last
Path('main_tmp.mp4').replace('final.mp4')
```
【骨架】在**已改好内容、已有新录音且确认依赖齐备的新工程**内的 PowerShell 顺序；前置的合成、联网和改稿不混进无人值守循环。各步失败停下，样帧和文字日志须另看片判断，不能只看退出码。
```powershell
$py='D:\ComfyUI_windows_portable\python_embeded\python.exe'
function RunPy { & $py -X utf8 -B @args; if ($LASTEXITCODE) { throw "失败：$args" } }
RunPy checkvoice.py
RunPy timing.py
RunPy listen.py     # 已备第二套模型时执行；有疑点先回到录音和对时
RunPy film.py       # 这里只出样帧
RunPy audit_art.py
# 人工确认样帧、文本、术语及时间轴已锁，再继续
RunPy score.py
RunPy film.py run
RunPy join.py
RunPy verify.py
```

## 4. 声音｜录音决定时长，动作决定声音落点

### 4.1 TTS、变速和裁边

【骨架】原接口在指定目录的 `audio.py`，走 DashScope。只在有权调用且已确认额度时在**新工程**执行。保留标点，口播小数、百分号、单位写成汉字；数字标牌另排，不把显示用缩写送去猜读。下段补了空行及采样规格检查。
```python
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys, soundfile as sf
sys.path.insert(0,r'D:\qjcNetDiskDownload\deepseek-harness\project\103')
import audio
lines=Path('script.txt').read_text('utf8').splitlines()
assert lines and all(all(p.strip() for p in s.split('|')) for s in lines)
Path('voice').mkdir(exist_ok=True)
def take(i):
    out=Path(f'voice/{i:02}.mp3'); text=lines[i-1].replace('|','')
    if not out.exists(): audio._cosy_tts(text,out,'cosyvoice-v2/longxiaochun_v2',0)
    q=sf.info(out); assert q.samplerate==24000 and q.channels==1 and q.frames>0
    return q.duration
with ThreadPoolExecutor(3) as pool: print(sum(pool.map(take,range(1,len(lines)+1))))
```
【骨架】服务端 rate_pct=0；后续 FFmpeg `atempo` 放缓而不改音高，不把它当采样率。用 10 ms 非重叠窗找有效头尾，阈值是线性 RMS。保留原片的前 7、后 11 窗索引规则，超界截断；全静音直接退回录音。变速后还要计算第 5 章的分块锚点。
```python
tempo=tempo_by_id.get(i,.935)
subprocess.run([ff,'-loglevel','error','-y','-i',str(mp3),'-af',f'atempo={tempo}',
                '-c:a','pcm_f32le',str(wav_path)],check=True)
w,sr=sf.read(wav_path); assert sr==24000 and w.ndim==1
rm=np.sqrt(np.mean(w[:len(w)//240*240].reshape(-1,240)**2,axis=1))
nz=np.flatnonzero(rm>.003); assert len(nz)>0
lo=max(0,int(nz[0])-7)*.01; hi=min(len(rm),int(nz[-1])+11)*.01
trim,stop=round(lo*sr),round(hi*sr)
small=np.convolve(rm,np.ones(5)/5,mode='same')
```
【示例】种子改录后的 18/31/32/33 条分别为 .957/.948/.958/.991，其余 .935。变速表在转 WAV 和换算 Whisper 时间两个位置都用到；新片建议共用一个字典。重录不能只覆盖 SRT。若只是改 `atempo`，旧 WAV 的修改时间仍可能通过缓存检查，须另建新版本。

### 4.2 把原声放准，保留停顿

【骨架】在 24 kHz 网格先建单声道 `voice` 和双声道 `music/fx/room` 浮点零数组，长度 N=全片总帧数×960。`sig`、`ndi` 为 SciPy 的 signal、ndimage。只取 `[trim,stop)`，不要把录音补齐到取整的 `end`；不要对停顿做噪声门。
```python
R=24000; F=R//25; N=T[-1]['next']*F
voice=np.zeros(N,'f'); music=np.zeros((N,2),'f'); fx=np.zeros_like(music); room=np.zeros_like(music)
def db(x): return 10**(x/20)
def lev(x): return 20*np.log10(np.maximum(x,1e-10))
def rms(x): return np.sqrt(np.mean(x*x))
for r in T:
    w,sr=sf.read(f"wav/{r['i']:02}.wav",start=r['trim'],stop=r['stop'])
    assert sr==R and w.ndim==1 and len(w)==r['stop']-r['trim']
    w=sig.sosfiltfilt(sig.butter(2,73,fs=R,btype='highpass',output='sos'),w)
    t=np.arange(len(w))/R
    w*=np.clip(t/.003,0,1)*np.clip((t[-1]-t)/.006,0,1)
    env=np.sqrt(np.maximum(1e-12,ndi.uniform_filter1d(w*w,2400)))
    w*=db(-.30*ndi.gaussian_filter1d(np.maximum(0,lev(env[::120])+25),5).repeat(120)[:len(w)])
    w*=db(-21.4)/rms(w)*(rms(w)/.05)**.28
    a=r['start']*F; b=a+len(w); assert b<=r['next']*F
    voice[a:b]=w
```
【骨架】二阶 73 Hz 零相位高通去低频，首尾 3/6 ms 防爆，100 ms RMS 每 5 ms 看一次，超过 −25 dB 的部分按 .30 缓压；句间只部分拉齐以保留重音。24 kHz 一帧 960 样本，48 kHz 一帧 1,920 样本。两声道都加同一条干旁白，不做左右移动，不送房间混响。

### 4.3 给新内容另写音乐和拟音

【模式】原片配乐《湖的另一头》与拟音都由 NumPy/SciPy 离线合成，无外部曲库、采样或第二路台词。新片重写音乐材料，继承的是**按讲解事件伸缩的作曲法**：每段先选进入/退出的语音锚，定小节数、每小节拍数和是否要留空拍，再写低音、四个和声声部、少量主音事件。不要把旧音符表原样搬来。

【模式】种子 591983 控制音高、拍点和纹理的微扰。下段 `bars` 是新的逐小节事件列表，`j/beat` 从零开始；`note` 负责合成单音后送总线。把一个段落按实际秒数铺开，不拿固定 BPM 强迫教师改语速。
```python
rng=np.random.default_rng(591983)
beat_sec=(end_sec-start_sec)/len(bars)/meter
for j,bar in enumerate(bars):
    for beat,pitch,dur,gain,pan,kind in bar:
        at=start_sec+(meter*j+beat)*beat_sec+rng.uniform(-.014,.014)
        note(at,pitch,dur*beat_sec,gain,pan,kind)
```
【模式】音高用 440×2^((MIDI−69+微扰)/12)，微扰 ±.028 半音。击弦/木音用多组正弦和分音各自指数衰减，第 j 分音衰减乘数为 1+.9j+.34j²；再叠约 290–1400 Hz 的短带通噪声，按 exp(−49t) 收住。木条频比 1/3.97/9.24，幅度 1/.39/.115，起音 .003、衰减常数 .254 秒；毡琴 .012/1.15、电琴 .008/1、拨弦低音 .009/.58。弓弦/簧管起音 .23/.065 秒，振音约 4.35–5.15 Hz。低音约 −34.3、和声 −39.4、主音 −33 dB 加段落偏置，都是合成增益，不是响度读数。

【模式】声像 `p` 在 [−1,1]，左右乘 √(1−p)、√(1+p)。`put` 按 `round(at*R)` 写入，片头负起点裁掉、片尾不越 N。摩擦用二阶带通白噪声、归一 RMS、随机控制点插值调幅和双端包络；撞击用基频与 1.56、2.36、4.76、7.12 倍分音，加 240–3100 Hz 快衰噪声。把动作拆成接触前、接触、余响，少用不指向物体的提示音。
```python
def air(t,lo,hi):
    sos=sig.butter(2,[lo,hi],fs=R,btype='bandpass',output='sos')
    x=sig.sosfilt(sos,rng.normal(size=len(t)))
    return x/rms(x)
def put(bus,at,x,g,p):
    a=round(at*R); j=max(0,-a); k=min(len(x),N-a)
    if j>=k: return
    for ch,sign in enumerate((-1,1)):
        bus[a+j:a+k,ch]+=x[j:k]*db(g)*np.sqrt(1+sign*p)
```
【模式】一个可独立改写的撞击声单元。`at` 为接触秒数，`p` 为声像，`g` 为增益 dB。改材料先改基频、衰减，再改摩擦带宽；两个相邻接触点分别调用，不把一个长音拖过停步。
```python
def impact(at,p,g,f=172,tau=.059):
    t=np.arange(round(6*tau*R))/R
    modes=[(1,1,1),(1.56,.52,1.5),(2.36,.37,1.7),(4.76,.17,2),(7.12,.12,3)]
    x=sum(a*np.sin(2*np.pi*t*f*r+rng.uniform(-.14,.14))*np.exp(-t*b/tau)
          for r,a,b in modes)
    x+=.82*air(t,240,3100)*np.exp(-t*148)
    env=np.clip(t/.0016,0,1)*np.clip((t[-1]-t)/.024,0,1)
    put(fx,at,x*env,g,p)
```
【示例】把下表当作声画事件设计的推导，不是应继承的时间表。`s/e` 是语音起止秒，`c` 是对应字幕块起点补回两帧。`score.py` 的 `e` 与画面的缓动函数同名但不是同一件事。

| 录音 | 音乐做什么 | 拟音用什么，在何时响 |
|---|---|---|
| 1–7 | 两侧错落的木音让出题名入点，题名随第 4 句第 3 块展开 | 水声叠 125–590、1000–4400 Hz 两带、升频水滴；鸟叫用分段变频加 27 Hz 颤动，.097 秒后反侧低 14 dB 回声。题名前 .37 秒翻纸。 |
| 8–15 | 两次停步撤掉和声，让尾响结束 | 第一次走 10 步从 s(9)+.43 到 e(10)−.29，增益 −42→−29；第二次 5 步，止于 e(12)−.38。每步先擦地 .086 秒，86–112 Hz 后跟撞击，.074 秒后前掌高 1.38 倍、低 5 dB。 |
| 16–24 | 转为分散的短音，绕行听到左右变化 | 翻纸两带 280–1550、1670–6400 Hz 加 17 次短折痕，页末碰桌；第 17 句落书、拖椅。出票 4 次敲击间隔 .084 秒；人群用无字窄带共振。 |
| 25–37 | 四段配乐声像宽度 .16→.40→.67→.91，进退舞从四拍改三拍 | 衣料、后退脚步、板书跟随动作；交替脚步间隔 .635 秒，左右交换。旁白不跟着动。 |
| 38–44 | 第 39 句第 3 块发问处收束，等第 40 句再进 | 铺纸、碰尺、画线依次入场；石墨摩擦分 860–4650 和 420–1370 Hz，加高频颗粒。 |
| 45–48 | 回到开场的音色，旋律收束后留环境声 | s(45) 前 1.1 秒预入水声，第 48 句末块后约 1.32 秒椅响，衣料先于落座。 |

### 4.4 混音和峰值保护

【骨架】只给音乐、动作做左右独立的卷积。170–3200 Hz 噪声乘 exp(−7t/长度)，前 21 ms 清零，单位范数后加 25/47/77 ms 各随机延后 0–7 ms 的反射，强度 .57/.40/.25；每声道 `oaconvolve` 后裁至 N。音乐尾长 1.53 秒、湿量 .18，动作 .83 秒、.164。`room` 为独立环境底，不给旁白加同一尾巴。

【骨架】下面是限峰前后共用的响度函数。将两段 K 加权系数固定在 48 kHz，改采样率不能原样套用。全静音时直接停查输入，不能对空结果做归一化。
```python
def lufs(x):
    sos=np.array([[1.53512485958697,-2.69169618940638,1.19839281085285,1,-1.69065929318241,.73248077421585],
                  [1,-2,1,1,-1.99004745483398,.99007225036621]])
    energy=0
    for channel in x.T:
        y=sig.sosfilt(sos,channel)
        energy+=np.mean(y[:len(y)//4800*4800].reshape(-1,4800)**2,axis=1)
    power=np.convolve(energy,np.ones(4)/4,'valid')
    valid=power[power>10**((-70+.691)/10)]; assert len(valid)
    return -.691+10*np.log10(np.mean(valid[valid>np.mean(valid)*.1]))
```
【骨架】每 10 ms 从人声取电平，−48 到 −30 dB 映射到 0–1；29 格最大值再做 σ=16 格高斯平滑，字缝中背景不会反复抬起。非人声头 .1 秒淡入、尾 .8 秒淡出。2 倍多相升采样后测响度、联动限峰，再测一次。
```python
sp=np.sqrt(np.mean(voice.reshape(-1,240)**2,axis=1))
active=ndi.gaussian_filter1d(ndi.maximum_filter1d(np.clip((lev(sp)+48)/18,0,1),29),16)
for bus,boost,duck in [(music,4.95,3.5),(fx,4.3,1.9)]:
    bus*=np.repeat(db(boost-duck*active),240)[:,None]
bed=music+fx+room
bed[:2400]*=np.linspace(0,1,2400)[:,None]; bed[-19200:]*=np.linspace(1,0,19200)[:,None]
def up(x): return sig.resample_poly(x,2,1,axis=0,window=('kaiser',9.0))
master=up(bed)+up(voice)[:,None]
master*=db(-16-lufs(master))
peaks=np.max(abs(master.reshape(-1,48,2)),axis=(1,2))
reduc=np.maximum(0,lev(ndi.maximum_filter1d(peaks,14,origin=1))+1.94)
for j in range(1,len(reduc)): reduc[j]=max(reduc[j],reduc[j-1]*.979)
reduc=ndi.gaussian_filter1d(reduc,1.52)
master*=np.interp(np.arange(2*N,dtype='f')/48,np.arange(len(reduc)),db(-reduc))[:,None]
master*=db(-16-lufs(master))
```
【骨架】`lufs` 在 48 kHz 用 BS.1770 K 加权，每声道每 4,800 样本均方、两声道相加，4 块滑平均（400 ms 窗、100 ms 步），绝对门 −70 LUFS，再去掉低于剩余均能量 .1 倍的块，返回 −.691+10log10(保留均能量)。限峰按 1 ms 双声道共同峰值、约 5 ms 前视、−1.94 dB 起压；不能每声道各压。第 6 章验完浮点总线才用 SoundFile 写 `mix.wav`，48000 Hz、`PCM_24`。

【示例】原制作记录：初混人声比其余高约 20 LU，音乐、动作各提约 3 dB 后，母带增益前独测人声 −18.21、非人声 −35.46 LUFS；限峰最大衰减 2.82 dB。先比清晰度和动作是否可辨，再决定改哪条总线；不要为达整体响度把旁白叠两遍。

## 5. 字幕｜让原稿、切点与烧录像素共用一份数据

### 5.1 句内先预测，再找低能量点

【骨架】字幕文字取 `script.txt` 用竖线拆出的原文，保留标点。ASR 只提供时间线索，不替换字。先以累计汉字数占比估计分界，在能匹配两侧汉字且时间合理时改用词时间，最后在平滑 RMS 上找兼顾停顿和位置的最小代价。下段承接第 4 章的 `lo/hi/small/tempo`，`words_asr` 是该句的词、起止秒、概率列表，缺省为空。
```python
from difflib import SequenceMatcher
def zh(s): return ''.join(re.findall('[一-龥]',s))
parts=line.split('|'); text=zh(line); heard=''; centers=[]
for word,l,r,prob in words_asr:
    v=zh(word); heard+=v
    centers.extend((l+(r-l)*(j+.5)/len(v))/tempo for j in range(len(v)))
match={x+k:centers[y+k] for x,y,n in SequenceMatcher(None,text,heard,autojunk=False).get_matching_blocks()
       for k in range(n)}
ts=[lo]; n=0; t=np.arange(len(small))*.01+.005
for part in parts[:-1]:
    n+=len(zh(part)); expected=lo+(hi-lo)*n/len(text)
    if n-1 in match and n in match:
        g=(match[n-1]+match[n])*.5
        if abs(g-expected)<.64: expected=g
    loss=((t-expected)/.37)**2+np.minimum(7,(small/.002)**.55)*1.2
    ts.append(float(t[np.argmin(loss)]))
ts.append(hi)
```
【骨架】`.64` 秒挡住偏得太远的误识别；`.37` 秒是位置惩罚尺度，不是硬搜索窗。ASR 来自变速**前**，所以词心除以同一 `tempo`。若是纯数字、拉丁字母或单位块，汉字计数法会丢长度；先按口读重写或换可计数的分词方法，不给空块硬塞帧。逐个检查 `ts` 严格递增，错切先看竖线与词表，再调停顿或重录。

### 5.2 一次量化帧号，派生 JSON 与 SRT

【模式】怎样给新稿设停顿：先把连续解释和过渡句放在种子常见的 .6–1.2 秒附近，要求观众先数、先选的地方试 1.6–2.6 秒，片尾另留收声。再看样片，若第一眼还没看完两端就开始讲答案，延长该条 `wait` 而不是放慢每句。若只换一句且想保住后续时间，所借帧数等于新旧 `end` 之差，须复查剩余空白容得下两侧字幕和实际音尾。借不出就重排后续。

【骨架】首条 `k=32`（1.28 秒），每条循环后接 `k=nxt`。每块提前 2 帧显示；相邻块共用同一边界，不叠字、不空闪；只在整句末多留 4 帧。`wait` 是新稿按句指定的停顿秒数；`giveback` 只在短重录需借用句后空白时填。`flat` 和 `T` 在整片循环前各初始化一次为空列表。
```python
def stamp(f):
    h,x=divmod(f*40,3600000); m,x=divmod(x,60000); s,ms=divmod(x,1000)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'
caps=[]
for j,part in enumerate(parts):
    a=k+round((ts[j]-lo)*25)-2
    b=k+round((ts[j+1]-lo)*25)+(4 if j==len(parts)-1 else -2)
    assert b-a>10
    caps.append([a,b,part]); flat.append(f'{len(flat)+1}\n{stamp(a)} --> {stamp(b)}\n{part}\n')
end=k+round((hi-lo)*25); nxt=end+round(wait[i]*25)-giveback.get(i,0)
T.append(dict(i=i,start=k,trim=trim,stop=stop,end=end,next=nxt,caps=caps))
k=nxt
# 下列三行放在全部录音处理完之后
assert all(x['caps'][-1][1]<=y['caps'][0][0] for x,y in zip(T,T[1:]))
Path('timeline.json').write_text(json.dumps(T,ensure_ascii=False,indent=1),'utf8')
Path('captions.srt').write_text('\n'.join(flat),'utf8')
```
【示例】第 1 条两个字幕区间 [30,80)、[80,134)，语音起点 32、尾 130、下一条起点 171；所以 SRT 从 00:00:01,200 出字，00:00:03,200 换字，00:00:05,360 消失。第 4、11、35、39 条都是三块，不能假定每句只有两块。首句、题名、提问、片尾的 `wait` 原设分别为 1.65、2.50、2.56、3.50 秒；先按 25 fps 取整，原片最后实际留 88 帧。

### 5.3 在画布中烧字，不交给播放器

【骨架】用第 2 章的字形函数把每块扩为逐帧查表；先查不重叠再做字典，防止后写的文本覆盖前句。字幕在暗角之后、纸纹之前；转场也在画布坐标系中，不能被局部缩放或裁掉。
```python
captions={f:s for r in T for a,b,s in r['caps'] for f in range(a,b)}
def words(f):
    if f not in captions: return
    text=captions[f]; wd=letters(text,47,'b',1,0)[1]; y=980
    rect(960-wd*.5-30,y-39,wd+60,81,tint('#081f2b',.88),13)
    txt(960,y,text,47,'#fffefa','b',gap=1)
```
【骨架】单行微软雅黑 Bold 47 px、字距 1、描边 0、字色 #fffefa；底 #081f2b、α=.88、圆角 13、左右各 30、y=941 到 1022，画底余 58。不是固定通栏、卡拉 OK 或逐字弹入。实测最宽第 85 块 1,151 px，含底 1,211；最短 21 帧、最长 121 帧。建议把 1,151 当同系列排句参照而非硬上限，过长先改语义断点，不单独缩小某句。`captions.srt` 仅供校对，交付 MP4 不再加字幕流或二次烧录。

## 6. 质检｜验解码后的像素和采样，不只验工程预览

**判断规则**：下列“断言”失败就停，不带失败卷合片；“提示”回看对应首、中、尾帧或监听，不自动判废。原片达成值是比较基准，不能把它当程序阈值。所有检查都要记录文件版本、定位帧或句号、处理和复测结果。

### 6.1 录音和两路 ASR：先查事实，再查读音

【骨架】第一路 `checkvoice.py` 用本地 faster-whisper small，CPU int8、6 线程，中文、beam=5、temperature=0，**原始** 24 kHz 单声道 MP3 转 16 kHz。OpenCC t2s 后每词存 `[字串,始秒,末秒,概率]`；下面 `conv` 是 `OpenCC('t2s')`。概率留 3 位供定位，原程序没有概率及格线。
```python
m=WhisperModel('asr',device='cpu',compute_type='int8',cpu_threads=6,local_files_only=True)
a,sr=sf.read(f'voice/{i:02}.mp3'); assert sr==24000
segs,_=m.transcribe(resample_poly(a,2,3).astype('f'),language='zh',beam_size=5,
                    word_timestamps=True,temperature=0)
data[str(i)]=[(conv.convert(w.word),w.start,w.end,round(w.probability,3))
              for seg in segs for w in seg.words]
```
【骨架】第二路 `listen.py` 不看讲稿提示，对**变速后的整条 WAV** 用 ModelScope `iic/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-onnx` 量化模型，ONNX Runtime CPU、2 线程。下载最多 3 次，超时 65 秒，模型临时文件须大于 200,000,000 字节；这是文件检查，不是识别质量阈值。

【骨架】没有可用 torchaudio 时的前处理：2/3 重采样到 16 kHz 后乘 32768；400 样本窗、160 步长，去均值、.97 预加重和 Hamming 窗，512 点实 FFT 取功率。20–8000 Hz 按 1127·ln(1+Hz/700) 取 82 个等距节点做 80 个三角滤组；下限 1.192e−7 后取自然对数。每 6 帧一中心拼前后各 3 帧，越界夹紧，得到 560 维；按 `am.mvn` 两行参数先加再乘。送特征与 int32 长度，逐输出取 argmax，跳过 token id≤2。`tries` 模式的振幅 >.008 只估候选时长，不代替 RMS 裁切。

【骨架】逐句去非汉字与盲转结果比，**任何差异列出**，交叉查另一套词时标、原文和实际读音。数字、单位、否定词、术语不确定就暂停放行，改写歧义口语或重录，再跑两路及所有下游。不要把“域”自动改进字幕替掉“阈”。原记录为 40/48 条完全一致，另外 8 条含“叫作/叫做”“不适阈/不适域”“收窄/收展”和儿化等，不是 40 条过线就放行。

### 6.2 出卷前：先查布局、笔触与教学正确性

【骨架】`film.py` 每块取 `round(.39*首+.61*尾)` 写 JPEG 质量 92；全图通道标准差 <26 报提示。每个主切点另渲染 −.31、+.05、+.27 秒（负时间略过，默认不写这些帧）。检查主角在两镜之间是否换相、脚底是否离地、前景有无遮住行动、答案有没有在提问前出现；失败先修绘制或事件锚，再出该段样帧。

【骨架】`audit_art.py` 取每块首、中、尾前一帧和主切点的并集，原记录 311 个时点。追踪 `letters` 收集每一种字体真正用过的字符，`TTFont(...,fontNumber=0).getBestCmap()` 逐字查码点，缺字列表应为空；缺字换授权字体或调整符号写法后**重新量宽**。多字符标签将左右端点转为设备坐标，左 <37、右 >1883、中心 y<44 或 >1030 记为可疑裁切；y<930 另存标签表。检测不是逐像素碰撞判断，旋转字和单字须单看。

【骨架】检查 `proof/labels.json`：重合先辨是否分处擦除两侧，刻度出框先辨是否只是尺子滑入；真正遮字就移标签、缩短文案或改停留时间。没有图像输入时，用 `layout.py` 原图与局部各映射一次，另查像素和坐标，不能凭字符图宣布五官或字形合格。建议对每种图解做一次独立反算：分母、活跃格、坐标差/比例、数值标签和口播须一致；按第 2 章帧 2965、6140、6920 的方法做，不要只校代码常数。

### 6.3 编码前的音频断言

【骨架】母带 shape 必须为 `(2*N,2)`，绝对采样峰 <.93。逐条从浮点总线的精确起点隔点取平均，和变速后未作混音处理的 `ref` 相关，峰必须在**零偏移**。重新读时间轴须逐值等于开工快照；若被改过，弃掉本次混音重跑。分块 4× 插值真峰必须 <−1.3 dBTP。失败查录音起点、重采样相位、增益和限峰余量，不能只把最终文件截短。
```python
assert master.shape==(2*N,2) and np.max(abs(master))<.93
for r in T:
    ref,sr=sf.read(f"wav/{r['i']:02}.wav",start=r['trim'],stop=r['stop'])
    a=r['start']*1920; check=master[a:a+2*len(ref):2].mean(1)
    assert np.argmax(sig.correlate(check,ref,method='fft'))==len(ref)-1
assert json.loads(Path('timeline.json').read_text('utf8'))==T
tp=max(np.max(abs(sig.resample_poly(master[max(0,j-48):j+480000+48],4,1,axis=0,
                                    window=('kaiser',9.0)))) for j in range(0,2*N,480000))
assert tp<db(-1.3)
sf.write('mix.wav',master,48000,subtype='PCM_24')
```

### 6.4 视频解码、时戳与运动

【骨架】分卷先验帧数和以时间基换算的长度，合片临时文件允许的时长差 **<.032 s** 且总帧数完全相等。再对 MP4 逐帧解码：视频必须 1920×1080、H.264、yuv420p、25 fps；检查 High、BT.709、逐行和两轨起止时间。原 `verify.py` 对前四项和 PTS 有断言，profile、色彩和双轨时长还要读报告对照。若 PTS 断裂，先独验问题卷、查局部置零、尾包冲出和 concat 顺序，不要插帧掩盖。
```python
# first 为本卷全局首帧，整片为 0；ff 为当前全局帧号
assert v.pts*v.time_base*25==ff-first
p=v.planes[0]
y=np.ndarray((p.height,p.line_size),np.uint8,buffer=p)[:,:1920]
mini=cv2.resize(y,(240,135),interpolation=cv2.INTER_AREA)
if mini.std()<8 or mini.mean()<20: flat.append(ff)
if prev is not None:
    change=cv2.absdiff(mini,prev).mean()
    if change<.018: low.append(ff)
    changes.append((float(change),ff))
prev=mini
```
【骨架】每次解码后 `ff+=1`，结束必须等于 `stop`。所有低对比帧须满足 `f>last−24`；否则查黑屏、漏画和透明度。连续低运动按段长排序、帧差最大的 15 处按降序看；没有统一静止秒数或“大帧差”判废线。仅保留有阅读/判断目的的停顿，非预期冻结查缓存、时钟和场景分支。原验片另存每条起止中帧及 10 个重点帧，共 58 张。原片时长断言 280≤秒数≤330，换委托须更新。

### 6.5 烧录字幕像素：检查字内和底板，不只检查 SRT

【骨架】用同字体、位置和字距，在黑底画白字，取 y=[949,1012)，横向在字宽外各留约 6。排除抗锯齿边缘后字内每 3 点采一、字外每 8 点采一。对**所有应有字幕的帧**取实际压缩视频 Y 平面同位置，不在 RGB 或渲染预览上自证。
```python
@lru_cache(125)
def mask(text):
    s=canvas(0); bg('#000000'); txt(960,980,text,47,'#ffffff','b',gap=1); s.flush()
    w=letters(text,47,'b',1,0)[1]; L=960-w//2-6; R=1920-L
    im=np.ndarray((1080,1920,4),np.uint8,buffer=s.get_data())[949:1012,L:R,0].copy().ravel()
    return L,R,np.flatnonzero(im>224)[::3],np.flatnonzero(im<16)[::8]
if ff in captions:
    L,R,inside,outside=mask(captions[ff]); crop=y[949:1012,L:R].ravel()
    hi=crop[inside].mean(); lo=crop[outside].mean()
    if hi<195 or lo>96 or hi-lo<112: bad.append(ff)
```
【骨架】要求 `bad` 为空、覆盖帧数与所有字幕区间长度之和相等。失败看该帧原尺寸，查字库、布局、底板透明度、时钟和旧卷；改样式须同步改验字蒙版，不能降低阈值迁就。此法不查无字幕段的残字，也不证明原稿无错。建议逐句再看首帧前一帧与尾后帧，特别是转场和换行处；重复台词时按区间数验，不用不同文本数代替。

### 6.6 AAC 解码、逐句波形互相关和响度

【骨架】断言恰两轨，音频 AAC、48 kHz、双声道；逐块验证 `frame.time_base*frame.pts*48000` 等于此前已解码样本累计数。从双声道平面数组按声道平均成 `x`，按时间串接。每声道总样本须在 `[last×1920,last×1920+1024)`，多出不足一块可为 AAC 尾部填充；仍须核封装轨时长，不能把前导偏移也说成填充。

【骨架】在 24 kHz 格上对预计起点左右各搜 1,200 样本（±50 ms）。`valid` 相关峰给落点，在该位置按两段 L2 范数归一。下面沿用种子首尾留白足够的条件；若新片贴边，先补零或修正窗口原点。
```python
shifts=[]; coefs=[]
for r in T:
    start=r['start']*960
    ref=sf.read(f"wav/{r['i']:02}.wav",dtype='float32')[0][r['trim']:r['stop']]
    got=x[::2][start-1200:start+len(ref)+1200]
    cc=sig.correlate(got,ref,mode='valid',method='fft'); j=int(np.argmax(cc))
    coef=cc[j]/np.linalg.norm(ref)/np.linalg.norm(got[j:j+len(ref)])
    shifts.append(j-1200); coefs.append(round(float(coef),5))
assert min(coefs)>.78 and max(abs(n) for n in shifts)<=2
```
【骨架】偏移正值表示晚到。全片同偏查封装起点或误加静音；越往后越偏查采样率、帧率和重复变速；仅一条偏查句号、裁边和重录缓存；相关过低先核对源 WAV 是否同版，再查背景压过旁白或削波。重混后重新封装、再验 AAC。相关只能证明波形位置，不能鉴别同音字。

【骨架】FFmpeg 先测 WAV，再测最终 AAC；读 `input_i/input_tp/input_lra`，不是归一化后的 output，也不把进度条末尾当输入时长。以下命令只测量，输出送 null。
```powershell
$ff='D:\ComfyUI_windows_portable\python_embeded\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe'
& $ff -hide_banner -nostats -i mix.wav -af loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json -f null -
& $ff -hide_banner -nostats -i final.mp4 -map 0:a -af loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json -f null -
```
【骨架】目标约 −16 LUFS-I，复核 AAC 真峰余量；滤镜参数 TP=−1.5、LRA=9 是测量调用的目标，不是原 `verify.py` 断言。建议 AAC 超过 −1.5 dBTP 时回母带加余量再编码；响度偏差先查总线与两次归一，不在 `join` 中另加限幅。最后耳听术语、数字、两次停顿、动作落点、答题空白和尾音；没有监听条件必须注明。

### 6.7 用本片做基准，但不要虚报复检范围

| 来源 | 有证据的结果 |
|---|---|
| 本次从 `final.mp4` 复测 | 343,077,991 字节，305.520 秒；双轨从 0 到 305.520。H.264 High、1920×1080 逐行、BT.709、yuv420p、25 fps、8,710,782 bit/s；AAC-LC 48 kHz 双声道、266,977 bit/s，320k 是目标而非实得。 |
| 本次完整解码 | 7,638 帧、两轨 PTS 错误 0，低对比仅 7633–7637；低运动最长 2689–2766 共 78 帧即 3.12 秒，在统计值揭开前。音频每声道解码 14,665,728，减去有效 14,664,960，尾填充 768。 |
| 本次用 SRT 重建蒙版 | 96 段、6,490 个应有字幕帧，失败 0，最小亮差 170.916（帧 7157），最宽 1,151 px。原图帧测色与统计格复核见第 2 章。 |
| 本次 FFmpeg 和文件校验 | AAC 输入 −16.05 LUFS-I、−1.84 dBTP、LRA 3.40 LU。SHA-256 `ea9e2f53591e5d8171ea55332a630355d6245d1041512cbfe79b46c78473b5dc` 与 `qc.json` 一致。 |
| 仅原 `sound_report.md`、`qc.json`、`note.md` 记录 | WAV 输入 −16.05 LUFS-I、−1.83 dBTP、LRA 3.50 LU；AAC 对 48 条原声偏移均 0，最低相关 .96579。原字形审计 311 时点未见缺字，第二路 ASR 40/48 完全一致。本包缺原声、母带及模型全件，未重新运行这些原工程检查。 |

本次依据脚本、解码像素、字符布局映射、采样计数和仪表读数核对；不是人工逐镜看片或听音签收。新片留存同类记录，注明哪些只做了程序检测。更换成片后重新算文件摘要，不能沿用种子报告。

## 7. 踩坑与解法清单

| 坑 | 解法 | 对弱模型的提示 |
|---|---|---|
| 只读论证和配色，把现场做成静态讲义 | 每场写出同一对象的起态、动作和可验证终态；试画侧视、俯视、图解、正文 | 交给绘制者的是完整第 2 章和新分镜，不能禁读种子，也不能复制旧画面。 |
| 照旧笔记运行，缺时间轴或模型 | 按 3.1 盘点文件，另建工程，先产新录音和时间轴 | `part1` 在导入时就读 JSON；没有它，连 `film.py` 样帧都不会出。 |
| Skia 在宿主临时路径装不上，嵌入 Python 又找不到本地模块 | 使用现成 Cairo，入口显式加入当前工作目录 | 先验证实际解释器、Cairo 和单帧，不要改全局安装来追可选库。 |
| 画布换帧后画到旧对象；渐变缺透明度 | 函数内取 `D.C`、`D.clock`；色停点用 `(*rgb(col),1)[:4]` | 不要用导入时绑定的 `C`。局部 clip、dash、变换结束就复位。 |
| 纹理闪或人物像在滑 | 固定随机种子；步相位跟位移，停步令幅度归零 | 对比相邻帧静物与脚底，别每帧换一批树叶、书脊或纸纤维。 |
| 字体取件曾返回 503；回退字体能跑但字宽变了 | 字体和 OFL 许可分别补齐，核对真实文件；`h` 缺文件会退到宋体 | 数字、中文、百分号、单位分别查 cmap，补字体后重开进程再量宽。 |
| 坐标报警就删字；双场同位文字被当成叠印 | 查转场裁切边界与实际帧；尺子进出时边缘刻度可暂出框 | 区分提示和断言，常驻的字必须能读；截图要含转场前中后。 |
| 把百分比当样本量、把示意圈当实尺 | 单位和分母放上屏，验尺共用变量，示意图标明示意 | 新教材没给样本数或绝对值就不补。独立从像素反算最终两端。 |
| 台词改了仍复用同名 MP3，变速改了仍读旧 WAV | 给新版本单独缓存，换稿时同步更新 text/MP3/WAV/两路 ASR | `speak` 只看存在，`timing` 只比文件时间；有改动先核文件和句号。 |
| 第一轮改录 4、45、48 后总长 305.76→305.52，题名移到第 4 句第三块 | 重算全部时间，重绑场景和声效，废弃旧混音 | 不要用全片减 .24 秒补救；`B` 是末块，声音下标还要补 2 帧。 |
| torchaudio 动态库加载失败，或两套 ASR 都听混 | 用第 6 章手做滤组、低帧率拼接和 CMVN；试换“受到、够着、退到、点儿”等歧义说法 | 不改教材术语；候选另放 `proof/try/`，先核读音、语义和时长，选中才替换。 |
| 第二轮只想换 18、31、32、33，后面全部滑动 | 本片按第 4 章各自调速，并分别从句后借 5、1、2、1 帧；核其余 44 条未移位，重画 07、13、14，整条重混 | 这些编号不是默认值。新片先比每句 `start/end/next/caps`；留白不够就重排，不能削尾音。 |
| 渲染器按帧数跳过旧卷；转场一半新一半旧 | 改稿用新卷目录；只在内容不变的中断续跑才复用。检查改动场景覆盖的两侧 .36 秒及相邻卷 | 同帧数不等于同内容。共用画法或字体变动要重画所有引用卷。 |
| 合片二压、重复叠旁白或误报 AAC 尾长 | 仅映射 concat 视频和 WAV，`-c:v copy`；核两轨时间基和填充，再测响度 | 不用播放器外挂 SRT，不靠 `-shortest` 掩盖偏差，不把 ASR、相关或静帧统计当作人耳人眼。 |

## 附：逐章完备性自检

检验问题：如果读者只读本文，不打开原工程，能否为另一段教材作出必要的制作决定，并知道拿什么验收？下表逐项检查决策信息和已补的缺口；“通过”表示方法可据以实施，不代表已经制作或审听过新片。

| 章 | 不读源码时最容易缺的决定 | 复查结论 |
|---|---|---|
| 1 论证法 | 换一段教材时，先讲哪条事实，为什么删掉其余？ | 通过。给出受众动词、事实边界、误解与反例、六段任务和换题练习，补入一行分镜交接单及提问留白实算。 |
| 2 视觉语言 | 拿到配色后，怎样画出同一个人的不同姿态，分清现场、示意和实尺？ | 通过。四类均有做法、参数、代码及用途；补齐侧脸分层、关节、两种视角、纸纹实测与 1× 渲染，面积可在指定帧和区域复测。 |
| 3 渲染与编码 | 缺文件如何起步？录音变动后如何切卷而不丢帧或二压？ | 通过。列明参考包缺件和 18 个脚本的输入输出、23 场索引、统一时钟、转场、分卷、编码与 FFmpeg 校验链，明确复用边界。 |
| 4 声音 | 不用旧音乐，怎样安排新声音并避免抢词、错位或削波？ | 通过。给出 TTS 接口、裁边、落轨、按段定拍、音色与拟音合成、避让和限峰；补齐声音锚点、撞击单元和响度函数。 |
| 5 字幕 | 一条有三块或没有 ASR 时，怎么切、怎么烧、如何防重叠？ | 通过。给出字数回退、双侧匹配、能量代价、帧取整、首尾规则、停顿借帧、SRT 与画布共用区间及样式。 |
| 6 质检 | 哪些必须返工，哪些只提示；能证明的结论到哪里？ | 通过。逐项列输入、算法、阈值或无硬阈值、失败定位及复测。区分本次成片实测与原工程的波形、字库和 ASR 记录。 |
| 7 踩坑与解法 | 只改一句时，如何知道要重做哪些文件？ | 通过。14 条按“坑 → 解法 → 提示”列出，覆盖环境、画法、术语、两轮重录、缓存失效、跨卷和封装。 |

**交付前核对**：7 章均适用。37 个围栏块逐段标明【骨架】23、【模式】9、【示例】5；其中 33 个 Python 片段通过语法解析。代码片段按职责使用，未执行收费合成或整片重建。下一片应以新教材的事实表、新事件表和新成片的检测结果重新验收。
