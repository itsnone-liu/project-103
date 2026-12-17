# -*- coding: utf-8 -*-
"""_fix_ls804b.py — ls-8-04 第二/五场景越界返工（scene2 缝宽刻度/没留缝/命门条、scene5 代价/系统/错在哪）。"""
from pathlib import Path

p = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\ls-8-04\code\index.html")
s = p.read_text(encoding="utf-8")


def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:90])
    s = s.replace(old, new)


# ================= scene2 =================
# 四个功能条压紧
rep("""    const x=1180, y=210+i*118, w=650, h=100;""",
    """    const x=1180, y=210+i*96, w=650, h=84;""")
rep("""    txt(String(i+1),x+42,y+42,26,TEAL,'center',700);
    txt(it.t,x+70,y+46,30,INK1,'left',700);
    txt(it.d,x+70,y+78,21,INK2,'left',400);
    txt(it.tag,x+w-22,y+46,20,INK3,'right',600);""",
    """    txt(String(i+1),x+42,y+38,26,TEAL,'center',700);
    txt(it.t,x+70,y+40,28,INK1,'left',700);
    txt(it.d,x+70,y+68,20,INK2,'left',400);
    txt(it.tag,x+w-22,y+40,19,INK3,'right',600);""")
# 平整度盒
rep("""    const dx2=1180,dy2=690;
    box(dx2,dy2,650,170,14,WHITE,INK3,1.8);
    txt('平整度剖面（示意）',dx2+24,dy2+34,22,INK2,'left',700);""",
    """    const dx2=1180,dy2=596;
    box(dx2,dy2,650,150,14,WHITE,INK3,1.8);
    txt('平整度剖面（示意）',dx2+24,dy2+32,22,INK2,'left',700);""")
rep("""    txt('高差 ≤ 5 mm',dx2+420,dy2+120,26,INK1,'left',700);
    txt('轮椅才不卡',dx2+420,dy2+152,20,INK3,'left',400);""",
    """    txt('高差 ≤ 5 mm',dx2+420,dy2+104,26,INK1,'left',700);
    txt('轮椅才不卡',dx2+420,dy2+134,20,INK3,'left',400);""")
# 缝宽刻度
rep("""    const gx2=1180, gy2=880, gw2=650;
    box(gx2,gy2,gw2,120,14,WHITE,INK3,1.8);
    txt('缝宽刻度',gx2+24,gy2+34,22,INK2,'left',700);""",
    """    const gx2=1180, gy2=756, gw2=650;
    box(gx2,gy2,gw2,114,14,WHITE,INK3,1.8);
    txt('缝宽刻度',gx2+24,gy2+32,22,INK2,'left',700);""")
rep("""    const rx=gx2+24, ry=gy2+70, rw=600;""",
    """    const rx=gx2+24, ry=gy2+68, rw=600;""")
# 没留缝反例 → 左列下部
rep("""    const rx2=1180, ry2=1010;
    box(rx2,ry2-90,650,150,14,WHITE,RED,2.4);
    // bulging slab
    ctx.save();ctx.beginPath();ctx.rect(rx2+24,ry2-60,300,100);ctx.clip();
    ctx.fillStyle='#D5E0DC';ctx.fillRect(rx2+24,ry2-20,300,80);
    ctx.beginPath();ctx.moveTo(rx2+24,ry2+22);ctx.quadraticCurveTo(rx2+174,ry2-30,rx2+324,ry2+22);
    ctx.lineTo(rx2+324,ry2+44);ctx.quadraticCurveTo(rx2+174,ry2-8,rx2+24,ry2+44);ctx.closePath();
    ctx.fillStyle='#BFCFC9';ctx.fill();ctx.strokeStyle=INK2;ctx.lineWidth=1.6;ctx.stroke();
    ctx.restore();
    circ(rx2+392,ry2-40,26,RED_L,RED,2.6);
    txt('✕',rx2+392,ry2-28,34,RED,'center',700);
    txt('没留缝',rx2+392,ry2+4,22,RED,'center',700);
    txt('路面拱起来，十有八九是没留缝',rx2+430,ry2-24,20,INK2,'left',600);
    ctx.restore();""",
    """    const rx2=96, ry2=660;
    box(rx2,ry2,520,200,14,WHITE,RED,2.4);
    txt('反例：没留缝',rx2+24,ry2+38,22,RED,'left',700);
    // bulging slab
    ctx.save();ctx.beginPath();ctx.rect(rx2+24,ry2+54,300,104);ctx.clip();
    ctx.fillStyle='#D5E0DC';ctx.fillRect(rx2+24,ry2+94,300,64);
    ctx.beginPath();ctx.moveTo(rx2+24,ry2+136);ctx.quadraticCurveTo(rx2+174,ry2+74,rx2+324,ry2+136);
    ctx.lineTo(rx2+324,ry2+158);ctx.quadraticCurveTo(rx2+174,ry2+96,rx2+24,ry2+158);ctx.closePath();
    ctx.fillStyle='#BFCFC9';ctx.fill();ctx.strokeStyle=INK2;ctx.lineWidth=1.6;ctx.stroke();
    ctx.restore();
    circ(rx2+392,ry2+98,26,RED_L,RED,2.6);
    txt('✕',rx2+392,ry2+110,34,RED,'center',700);
    txt('没留缝',rx2+392,ry2+146,22,RED,'center',700);
    txt('路面拱起来，十有八九是没留缝',rx2+24,ry2+186,19,INK2,'left',600);
    ctx.restore();""")
rep("""    box(700,880,430,56,12,TEAL,null,0);
    txt('留缝，就是铺装的命门',915,919,28,WHITE,'center',700);""",
    """    box(96,872,520,52,12,TEAL,null,0);
    txt('留缝，就是铺装的命门',356,907,26,WHITE,'center',700);""")

# ================= scene5 =================
rep("""    const cx=430,cy=470,sz=250;""",
    """    const cx=430,cy=420,sz=230;""")
rep("""    txt('主园路 180 ㎡',cx,cy+sz*0.62+34,26,TEAL,'center',700);""",
    """    txt('主园路 180 ㎡',cx,cy+sz*0.44+34,26,TEAL,'center',700);""")
# 径流系数盒
rep("""    const x=820,y=230;
    box(x,y,1010,140,16,WHITE,INK3,1.8);
    txt('径流系数（落下的雨有多少变成地面水）',x+26,y+40,24,INK2,'left',700);
    const bx=x+26, by=y+70, bw=700, bh=36;""",
    """    const x=820,y=214;
    box(x,y,1010,126,16,WHITE,INK3,1.8);
    txt('径流系数（落下的雨有多少变成地面水）',x+26,y+32,22,INK2,'left',700);
    const bx=x+26, by=y+66, bw=700, bh=34;""")
rep("""    txt(val.toFixed(2),mx,by-18,24,INK1,'center',700);
    txt('0.85 → 0.35',bx+bw+40,by+26,26,TEAL,'left',700);""",
    """    txt(val.toFixed(2),mx,by-10,20,INK1,'center',700);
    txt('0.85 → 0.35',bx+bw+22,by+26,24,TEAL,'left',700);""")
# 算式盒
rep("""    box(820,400,1010,300,16,WHITE,INK3,1.8);
    txt('按 30 mm 雨计算',846,440,26,INK1,'left',700);""",
    """    box(820,352,1010,276,16,WHITE,INK3,1.8);
    txt('按 30 mm 雨计算',846,390,25,INK1,'left',700);""")
rep("""      const y=486+i*104;""",
    """      const y=430+i*92;""")
# 差额盒
rep("""      box(820,720,1010,130,16,TEAL,null,0);
      txt('一场雨少来',850,770,28,rgba('#FFFFFF',0.9),'left',600);
      const shown=(t>=s[46]+0.7)?2.7:2.7*clamp((t-s[46])/0.7,0,1);
      txt(shown.toFixed(1)+' m³',1200,778,44,WHITE,'left',700);
      txt('≈ 省雨水花园容积的 11%',1460,772,24,WHITE,'left',600);""",
    """      box(820,640,1010,96,16,TEAL,null,0);
      txt('一场雨少来',850,694,26,rgba('#FFFFFF',0.9),'left',600);
      const shown=(t>=s[46]+0.7)?2.7:2.7*clamp((t-s[46])/0.7,0,1);
      txt(shown.toFixed(1)+' m³',1200,702,40,WHITE,'left',700);
      txt('≈ 省雨水花园容积的 11%',1460,696,22,WHITE,'left',600);""")
# 代价盒
rep("""    box(820,870,1010,210,16,WHITE,INK3,1.8);
    txt('代价也有，一样不能少',846,910,26,INK1,'left',700);""",
    """    box(820,752,1010,148,16,WHITE,INK3,1.8);
    txt('代价也有，一样不能少',846,790,24,INK1,'left',700);""")
rep("""      const y=950+i*42;""",
    """      const y=824+i*32;""")
rep("""    txt('透水铺装是系统',1325,1110,32,TEAL,'center',700);""",
    """    txt('透水铺装是系统',446,856,30,TEAL,'center',700);""")
# 错在哪盒
rep("""    const x=96,y=760,w=700,h=320;
    box(x,y,w,h,16,WHITE,RED,2.6);
    txt('错在哪？把面层当成全部',x+26,y+44,28,RED,'left',700);
    // rainy granite scene
    ctx.save();ctx.beginPath();ctx.rect(x+26,y+66,w-52,170);ctx.clip();
    ctx.fillStyle='#E9EFEC';ctx.fillRect(x+26,y+66,w-52,170);
    ctx.fillStyle='#C6D2CE';ctx.fillRect(x+26,y+170,w-52,66);
    ctx.strokeStyle=INK4;ctx.lineWidth=1.2;
    for(let i=0;i<=6;i++){ctx.beginPath();ctx.moveTo(x+26,y+170+i*11);ctx.lineTo(x+26+w-26,y+170+i*11);ctx.stroke();}
    ctx.strokeStyle=INK3;ctx.lineWidth=2;
    for(let i=0;i<20;i++){const rx=x+40+i*34;ctx.beginPath();ctx.moveTo(rx,y+76);ctx.lineTo(rx-9,y+164);ctx.stroke();}
    ctx.restore();
    ctx.strokeStyle=INK4;ctx.lineWidth=1.4;ctx.strokeRect(x+26,y+66,w-52,170);
    box(x+300,y+160,230,58,10,RED_L,null,0);
    txt('滑冰场',x+415,y+199,30,RED,'center',700);
    txt('全场铺光面花岗岩，雨季一湿直接变滑冰场',x+26,y+278,21,INK2,'left',600);""",
    """    const x=96,y=572,w=700,h=236;
    box(x,y,w,h,16,WHITE,RED,2.6);
    txt('错在哪？把面层当成全部',x+26,y+36,26,RED,'left',700);
    // rainy granite scene
    ctx.save();ctx.beginPath();ctx.rect(x+26,y+50,w-52,112);ctx.clip();
    ctx.fillStyle='#E9EFEC';ctx.fillRect(x+26,y+50,w-52,112);
    ctx.fillStyle='#C6D2CE';ctx.fillRect(x+26,y+118,w-52,44);
    ctx.strokeStyle=INK4;ctx.lineWidth=1.2;
    for(let i=0;i<=4;i++){ctx.beginPath();ctx.moveTo(x+26,y+118+i*11);ctx.lineTo(x+26+w-26,y+118+i*11);ctx.stroke();}
    ctx.strokeStyle=INK3;ctx.lineWidth=2;
    for(let i=0;i<20;i++){const rx=x+40+i*34;ctx.beginPath();ctx.moveTo(rx,y+58);ctx.lineTo(rx-9,y+112);ctx.stroke();}
    ctx.restore();
    ctx.strokeStyle=INK4;ctx.lineWidth=1.4;ctx.strokeRect(x+26,y+50,w-52,112);
    box(x+300,y+108,230,48,10,RED_L,null,0);
    txt('滑冰场',x+415,y+142,26,RED,'center',700);
    txt('全场铺光面花岗岩，雨季一湿直接变滑冰场',x+26,y+206,20,INK2,'left',600);""")

p.write_text(s, encoding="utf-8")
print("ls-8-04 patched b")
