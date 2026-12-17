# -*- coding: utf-8 -*-
"""_fix_ls805.py — ls-8-05 返工：
1) bottomDecor 删掉 y=1002 十字纹与 y=936 双 teal 线（压字幕带，实测 bottom 0.86—2.36%）；
2) idx 守卫 1-based/0-based 混用：sec4/sec5/sec6 的守卫统一校正到与口播内容对齐（sec4 内
   starts[N-1] 与守卫 idx>=N 不一致，整段晚一句；idx>=54 永不触发导致「下一段」卡片不出现）；
3) 四级线型面板 h 575→620，容下六步画法（原 steps 画到 y=782 溢出卡片）；
4) 「今天就能做」与「下一段」互斥，避免最后一句两张卡叠在一起。"""
from pathlib import Path

p = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\ls-8-05\code\index.html")
s = p.read_text(encoding="utf-8")


def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:90])
    s = s.replace(old, new)


# 1) bottomDecor 清空
rep("""  function bottomDecor(t) {
    ctx.save();
    ctx.globalAlpha=.28;
    for(let i=0;i<9;i++){
      const x=170+i*205, y=1002+Math.sin(i*1.7)*14;
      line(x-52,y,x+52,y,C.line,2);
      line(x,y-52,x,y+52,C.line,2);
    }
    ctx.restore();
    const w=150+(t*37)%420;
    ctx.save();ctx.globalAlpha=.08;
    line(0,936,W,936,C.teal,12);
    line(W-w,936,W,936,C.teal,12);
    ctx.restore();
  }""",
    """  function bottomDecor(t) {
    // 原 y=1002 十字纹与 y=936 双 teal 线压字幕带，已移除
  }""")

# 2) 守卫校正
rep("""    if(idx>=19){
      const p=easeInOut((t-92.724)/5.1);""",
    """    if(idx>=18){
      const p=easeInOut((t-92.724)/5.1);""")

rep("""    if(idx>=33 && idx<=35){
      const img=requireAsset("fig-08-07.png");""",
    """    if(idx>=32 && idx<=34){
      const img=requireAsset("fig-08-07.png");""")
rep("""      if(idx>=34){
        const a=smooth((t-starts[33])/1.8);""",
    """      if(idx>=33){
        const a=smooth((t-starts[33])/1.8);""")
rep("""      if(idx>=35){
        const a=smooth((t-starts[34])/1.6);""",
    """      if(idx>=34){
        const a=smooth((t-starts[34])/1.6);""")
rep("""      if(idx>=32){
        const active=clamp(idx-32,0,9);""",
    """      if(idx>=31){
        const active=clamp(idx-32,0,9);""")
rep("""        if(idx>=35){
          rr(140,640,740,55,14,C.tealPale,null);""",
    """        if(idx>=34){
          rr(140,640,740,55,14,C.tealPale,null);""")
rep("""      if(idx>=36){
        const a=easeOut((t-starts[35])/2);""",
    """      if(idx>=35){
        const a=easeOut((t-starts[35])/2);""")
rep("""      if(idx>=37){
        rr(980,440,820,120,22,C.card,null);""",
    """      if(idx>=36){
        rr(980,440,820,120,22,C.card,null);""")
rep("""      if(idx>=38){
        const p=smooth((t-starts[37])/1.6);""",
    """      if(idx>=37){
        const p=smooth((t-starts[37])/1.6);""")
rep("""      if(idx>=40){
        const p=smooth((t-starts[39])/1.8);""",
    """      if(idx>=39){
        const p=smooth((t-starts[39])/1.8);""")
rep("""      if(idx>=41){
        const p=smooth((t-starts[40])/1.7);""",
    """      if(idx>=40){
        const p=smooth((t-starts[40])/1.7);""")
rep("""      if(idx>=42){
        const p=smooth((t-starts[41])/1.2);""",
    """      if(idx>=41){
        const p=smooth((t-starts[41])/1.2);""")

rep("""    if(idx>=43 && idx<=49){
      drawCP8Asset(t);""",
    """    if(idx>=42 && idx<=46){
      drawCP8Asset(t);""")
rep("""      rr(x,170,490,575,22,C.white,"rgba(30,73,66,.12)",1.5);""",
    """      rr(x,170,490,620,22,C.white,"rgba(30,73,66,.12)",1.5);""")
rep("""      if(idx>=47){
        txt("六步画法",1395,660,24,C.ink,760);""",
    """      if(idx>=46){
        txt("六步画法",1395,660,24,C.ink,760);""")
rep("""    if(idx>=48){
      const p=easeOut((t-starts[47])/1.4);""",
    """    if(idx>=47){
      const p=easeOut((t-starts[47])/1.4);""")
rep("""    if(idx>=49){
      const p=easeOut((t-starts[48])/1.4);""",
    """    if(idx>=48){
      const p=easeOut((t-starts[48])/1.4);""")
rep("""    if(idx>=50){
      const p=smooth((t-starts[49])/1.3);""",
    """    if(idx>=49){
      const p=smooth((t-starts[49])/1.3);""")

rep("""    if(idx>=51){
      rr(100,175,820,535,22,C.card,null);""",
    """    if(idx>=50){
      rr(100,175,820,535,22,C.card,null);""")
rep("""    if(idx>=52){
      rr(980,175,820,240,22,C.white,C.teal,2);""",
    """    if(idx>=51){
      rr(980,175,820,240,22,C.white,C.teal,2);""")
rep("""    if(idx>=53){
      const p=easeOut((t-starts[52])/1.6);""",
    """    if(idx>=52 && idx<53){
      const p=easeOut((t-starts[52])/1.6);""")
rep("""    if(idx>=54){
      const p=easeOut((t-starts[53])/1.3);""",
    """    if(idx>=53){
      const p=easeOut((t-starts[53])/1.3);""")

p.write_text(s, encoding="utf-8")
print("ls-8-05 patched")
