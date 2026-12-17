# -*- coding: utf-8 -*-
"""_fix_ls804.py — ls-8-04 版面越界返工：scene1 三层/三账/收束（原画到 y=1130）、
scene3 易修盒(690+300=990)/老曹盒(1010)、scene4 第三块面板(740+238=978)与右下两盒(910/1030)、
scene6 今天就能做(740+200=940)/下一段条(990+90)。全部压回 y<=904（字幕带 930 起留空）。"""
from pathlib import Path

p = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\ls-8-04\code\index.html")
s = p.read_text(encoding="utf-8")


def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:80])
    s = s.replace(old, new)


# ---------- scene1 ----------
rep("""  txt('三角地主园路平面图',cx,cy+sz*0.62+30,22,INK3,'center',600);""",
    """  txt('三角地主园路平面图',cx,cy+sz*0.44+34,22,INK3,'center',600);""")

rep("""  // four icons row
  const icons=[['foot','脚踩'],['eye','眼看'],['car','车压'],['rain','雨落']];
  const iy=760;""",
    """  // four icons row
  const icons=[['foot','脚踩'],['eye','眼看'],['car','车压'],['rain','雨落']];
  const iy=676;""")

rep("""    txt(it[1],x,iy+88,22,on>0.5?INK1:INK4,'center',on>0.5?700:400);
  });
  txt('铺装＝场地里面积最大的硬质界面',dx,700,30,INK1,'left',700);""",
    """    txt(it[1],x,iy+76,22,on>0.5?INK1:INK4,'center',on>0.5?700:400);
  });
  txt('铺装＝场地里面积最大的硬质界面',dx,586,28,INK1,'left',700);""")

rep("""    layers.forEach((L,i)=>{
      const x=dx+i*228;
      box(x,880,206,96,12,WHITE,TEAL,2);
      txt(L[0],x+103,922,28,TEAL,'center',700);
      txt(L[1],x+103,952,20,INK3,'center',400);
    });""",
    """    layers.forEach((L,i)=>{
      const x=dx+i*228;
      box(x,798,206,88,12,WHITE,TEAL,2);
      txt(L[0],x+103,838,26,TEAL,'center',700);
      txt(L[1],x+103,866,18,INK3,'center',400);
    });""")

rep("""    cards.forEach((C,i)=>{
      const x=dx+i*228;
      box(x,1000,206,120,12,TEAL,TEAL,2);
      txt(C[0],x+103,1046,28,WHITE,'center',700);
      txt(C[1],x+103,1080,18,rgba('#FFFFFF',0.85),'center',400);
    });""",
    """    cards.forEach((C,i)=>{
      const x=120+i*230;
      box(x,780,216,100,12,TEAL,TEAL,2);
      txt(C[0],x+108,820,26,WHITE,'center',700);
      txt(C[1],x+108,854,17,rgba('#FFFFFF',0.85),'center',400);
    });""")

rep("""  // closing
  const ca=clamp((t-s[6])/0.5,0,1);
  if(ca>0){
    ctx.save();ctx.globalAlpha=ca;
    txt('先答踩上去什么感觉，再答看起来什么样子',1300,1130,26,INK1,'center',700);
    ctx.restore();
  }""",
    """  // closing
  const ca=clamp((t-s[6])/0.5,0,1);
  if(ca>0){
    ctx.save();ctx.globalAlpha=ca;
    box(120,700,676,56,14,rgba(TEAL_L,0.5),TEAL,2);
    txt('先答踩上去什么感觉，再答看起来什么样子',458,736,25,INK1,'center',700);
    ctx.restore();
  }""")

# ---------- scene3 ----------
rep("""    box(920,540,906,120,14,CARD,INK3,1.6);
    txt('贵的材料要留给看的地方',950,584,26,INK1,'left',700);
    txt('入口 · 井台 · 节点广场',950,626,24,TEAL,'left',700);""",
    """    box(920,540,906,84,14,CARD,INK3,1.6);
    txt('贵的材料要留给看的地方',950,578,24,INK1,'left',700);
    txt('入口 · 井台 · 节点广场',950,608,21,TEAL,'left',700);""")

rep("""    const bx=920,by=690;
    box(bx,by,906,300,16,WHITE,TEAL,2.4);
    txt('耐久账关键词：易修',bx+28,by+46,32,TEAL,'left',700);
    // big stone cracked
    txt('大块石材破了',bx+50,by+98,22,INK2,'left',700);
    ctx.fillStyle='#CBD6D2';ctx.fillRect(bx+50,by+116,330,110);
    ctx.strokeStyle=INK3;ctx.lineWidth=1.6;ctx.strokeRect(bx+50,by+116,330,110);
    ctx.strokeStyle=INK1;ctx.lineWidth=2.4;
    ctx.beginPath();ctx.moveTo(bx+180,by+116);ctx.lineTo(bx+210,by+150);ctx.lineTo(bx+180,by+185);ctx.lineTo(bx+215,by+226);ctx.stroke();
    txt('难找同色补',bx+50,by+262,21,INK3,'left',600);
    // small bricks replaceable
    txt('小规格砖坏了',bx+520,by+98,22,INK2,'left',700);
    const bx0=bx+520, by0=by+116;""",
    """    const bx=920,by=640;
    box(bx,by,906,264,16,WHITE,TEAL,2.4);
    txt('耐久账关键词：易修',bx+28,by+42,30,TEAL,'left',700);
    // big stone cracked
    txt('大块石材破了',bx+50,by+84,21,INK2,'left',700);
    ctx.fillStyle='#CBD6D2';ctx.fillRect(bx+50,by+96,330,104);
    ctx.strokeStyle=INK3;ctx.lineWidth=1.6;ctx.strokeRect(bx+50,by+96,330,104);
    ctx.strokeStyle=INK1;ctx.lineWidth=2.4;
    ctx.beginPath();ctx.moveTo(bx+180,by+96);ctx.lineTo(bx+210,by+130);ctx.lineTo(bx+180,by+165);ctx.lineTo(bx+215,by+200);ctx.stroke();
    txt('难找同色补',bx+50,by+232,21,INK3,'left',600);
    // small bricks replaceable
    txt('小规格砖坏了',bx+520,by+84,21,INK2,'left',700);
    const bx0=bx+520, by0=by+96;""")

rep("""    txt('可以单块换',bx+520,by+262,21,TEAL,'left',700);
    // 闻笛
    const wa2=clamp((t-s[28])/0.7,0,1);
    if(wa2>0){
      ctx.save();ctx.globalAlpha=wa2;
      txt('闻笛（并排两张图）：主路我选能单块换的透水砖',bx+28,by+286,20,INK2,'left',600);
      ctx.restore();
    }""",
    """    txt('可以单块换',bx+520,by+232,21,TEAL,'left',700);
    // 闻笛
    const wa2=clamp((t-s[28])/0.7,0,1);
    if(wa2>0){
      ctx.save();ctx.globalAlpha=wa2;
      txt('闻笛（并排两张图）：主路我选能单块换的透水砖',bx+28,by+256,18,INK2,'left',600);
      ctx.restore();
    }""")

rep("""    box(920,1010,906,72,14,WHITE,INK3,1.8);
    txt('老曹：曲线上一刀刀切下来的砖，多耗一成',950,1056,24,INK1,'left',700);
    ctx.restore();
  }
  const za=clamp((t-s[30])/0.5,0,1);
  if(za>0){
    ctx.save();ctx.globalAlpha=za;
    txt('这一成，就是钱',1373,1090,30,TEAL,'center',700);
    ctx.restore();
  }""",
    """    box(96,806,780,84,14,WHITE,INK3,1.8);
    txt('老曹：曲线上一刀刀切下来的砖，多耗一成',120,856,20,INK1,'left',700);
    ctx.restore();
  }
  const za=clamp((t-s[30])/0.5,0,1);
  if(za>0){
    ctx.save();ctx.globalAlpha=za;
    txt('这一成，就是钱',850,858,24,TEAL,'right',700);
    ctx.restore();
  }""")

# ---------- scene4 ----------
rep("""  const panels=[
    {k:32,label:'① 骨格＝走向',y:200},
    {k:34,label:'② 块径',y:470},
    {k:36,label:'③ 边带',y:740}
  ];""",
    """  const panels=[
    {k:32,label:'① 骨格＝走向',y:190},
    {k:34,label:'② 块径',y:430},
    {k:36,label:'③ 边带',y:670}
  ];""")

rep("""    const x=96,y=p.y,w=1080,h=238;""",
    """    const x=96,y=p.y,w=1080,h=230;""")

rep("""    const px=x+40, py=y+76, pw=1000, ph=130;""",
    """    const px=x+40, py=y+70, pw=1000, ph=118;""")

rep("""      ctx.fillStyle='#C9D5D0';ctx.fillRect(px+20,py+14,300,ph-28);
      ctx.strokeStyle=INK3;ctx.lineWidth=1.3;
      for(let r=0;r<4;r++)for(let c2=0;c2<6;c2++)ctx.strokeRect(px+20+c2*50,py+14+r*26,50,26);""",
    """      ctx.fillStyle='#C9D5D0';ctx.fillRect(px+20,py+10,300,ph-20);
      ctx.strokeStyle=INK3;ctx.lineWidth=1.3;
      for(let r=0;r<4;r++)for(let c2=0;c2<6;c2++)ctx.strokeRect(px+20+c2*50,py+10+r*25,50,25);""")

rep("""      ctx.fillStyle='#CBD6D2';ctx.fillRect(px+420,py+14,340,ph-28);
      ctx.strokeStyle=INK3;ctx.lineWidth=1.8;
      for(let r=0;r<2;r++)for(let c2=0;c2<3;c2++)ctx.strokeRect(px+420+c2*113,py+14+r*51,113,51);""",
    """      ctx.fillStyle='#CBD6D2';ctx.fillRect(px+420,py+10,340,ph-20);
      ctx.strokeStyle=INK3;ctx.lineWidth=1.8;
      for(let r=0;r<2;r++)for(let c2=0;c2<3;c2++)ctx.strokeRect(px+420+c2*113,py+10+r*49,113,49);""")

rep("""    const x=1216,y=200,w=610,h=300;
    box(x,y,w,h,16,WHITE,RED,2.4);
    txt('无障碍铺装',x+26,y+44,28,RED,'left',700);
    // direction bricks
    for(let k=0;k<6;k++){
      const bx=x+40+k*64, by=y+84;""",
    """    const x=1216,y=200,w=610,h=280;
    box(x,y,w,h,16,WHITE,RED,2.4);
    txt('无障碍铺装',x+26,y+42,28,RED,'left',700);
    // direction bricks
    for(let k=0;k<6;k++){
      const bx=x+40+k*64, by=y+76;""")

rep("""    txt('方向砖',x+40,y+180,22,INK2,'left',700);
    // warning bricks
    for(let k=0;k<6;k++){
      const bx=x+40+k*64, by=y+200;""",
    """    txt('方向砖',x+40,y+162,22,INK2,'left',700);
    // warning bricks
    for(let k=0;k<6;k++){
      const bx=x+40+k*64, by=y+182;""")

rep("""    txt('提示砖（路口必须有）',x+40,y+276,22,INK2,'left',700);""",
    """    txt('提示砖（路口必须有）',x+40,y+256,22,INK2,'left',700);""")

rep("""    const x=1216,y=530,w=610,h=360;
    box(x,y,w,h,16,WHITE,TEAL,2.4);
    txt('合格铺装图：七样齐全',x+26,y+44,28,TEAL,'left',700);
    const seven=['纹样','材料','规格','缝宽','基层做法','坡度','防滑'];
    seven.forEach((n,i)=>{
      const col=i%2, row=Math.floor(i/2);
      const bx=x+34+col*288, by=y+80+row*74;""",
    """    const x=1216,y=500,w=610,h=350;
    box(x,y,w,h,16,WHITE,TEAL,2.4);
    txt('合格铺装图：七样齐全',x+26,y+42,28,TEAL,'left',700);
    const seven=['纹样','材料','规格','缝宽','基层做法','坡度','防滑'];
    seven.forEach((n,i)=>{
      const col=i%2, row=Math.floor(i/2);
      const bx=x+34+col*288, by=y+74+row*68;""")

rep("""  const ka=clamp((t-s[41])/0.5,0,1);
  if(ka>0){
    ctx.save();ctx.globalAlpha=ka;
    box(1216,910,610,110,14,TEAL,null,0);
    txt('铺装图，是给脚看的',1521,978,34,WHITE,'center',700);
    ctx.restore();
  }
  const qa2=clamp((t-s[40])/0.6,0,1);
  if(qa2>0){
    ctx.save();ctx.globalAlpha=qa2;
    box(1216,1030,610,60,12,WHITE,INK3,1.6);
    txt('只画纹样 → 基层多厚？缝留几毫米？',2521,1068,21,INK2,'center',600);
    ctx.restore();
  }""",
    """  const ka=clamp((t-s[41])/0.5,0,1);
  if(ka>0){
    ctx.save();ctx.globalAlpha=ka;
    box(1216,864,610,62,14,TEAL,null,0);
    txt('铺装图，是给脚看的',1521,906,30,WHITE,'center',700);
    ctx.restore();
  }
  const qa2=clamp((t-s[40])/0.6,0,1);
  if(qa2>0){
    ctx.save();ctx.globalAlpha=qa2;
    txt('只画纹样 → 基层多厚？缝留几毫米？',1521,842,21,INK3,'center',600);
    ctx.restore();
  }""")

# ---------- scene6 ----------
rep("""      const y= i===0? 220 : (i===1? 220 : 560);""",
    """      const y= i===0? 220 : (i===1? 220 : 370);""")

rep("""    const x=96,y=740,w=1730,h=200;
    box(x,y,w,h,16,WHITE,INK3,1.8);
    txt('今天就能做',x+28,y+46,28,INK1,'left',700);""",
    """    const x=96,y=560,w=1730,h=190;
    box(x,y,w,h,16,WHITE,INK3,1.8);
    txt('今天就能做',x+28,y+48,28,INK1,'left',700);""")

rep("""      const bx=x+40+i*570, by=y+72;""",
    """      const bx=x+40+i*570, by=y+70;""")

rep("""    box(96,990,1730,90,16,INK1,null,0);
    txt('下一段 ls-8-05：踩线——给图纸做第二次校订',960,1046,30,WHITE,'center',700);""",
    """    box(96,790,1730,90,16,INK1,null,0);
    txt('下一段 ls-8-05：踩线——给图纸做第二次校订',960,846,30,WHITE,'center',700);""")

p.write_text(s, encoding="utf-8")
print("ls-8-04 patched", len(s))
