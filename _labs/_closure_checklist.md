# 五门线上实践 · 收官执行清单（2026-12-10 版）

> 目标：设计表达（DEX）/构成（GC）/计算机辅助设计（CAD）/设计概论（GLN）/装饰材料与构造（ZSG）各 12 卡，
> 全 pass＋三场景实测＋视觉审计＋网盘归档＋画廊挂载＋台账 MD/CSV 同步＋git commit/push。
> 状态口径：`labgen_result.json`（权威）＋`qa_result.json`（兼容）。监控链＝quota_guard（pid 随时变）→ chain_next3（画廊自刷新已 armed）。

## A. 每课收官序列（卡全 pass 后）

1. **视觉全量审计**：`python -X utf8 _labs\_visual_audit.py <课>` → 0 张 DARK（深底卡走 L05 同款流程：任务书补强调＋html 搬 .dark.bak＋labgen_result/qa_result 翻 false → guard 重做）。
2. **首卡人工抽检**：inspect_image 该课 L01 的 qa_initial.png（口径四问：底色/四区/乱码/色值一致性）。已做：DEX-L01、DEX-L05 复检。
3. **三场景实测**：DEX/GC → `_labs\_dex_gc_3test.py`；三门 → `_labs\_next3_3test.py`。判据＝DONE N/N pass。
4. **索引重生成**：`python -X utf8 _labs\_mk_labs_index.py`（五页幂等）。
5. **画廊挂载刷新**：`python -X utf8 _labs\mount_labs.py`（patched 自动重启 8861；可先 --no-restart 看 diff）。
6. **抽查路由**：`/labs.html` 该课段、`/<prefix>lab/` 索引、首卡 URL 三处 200。
7. **归档＋manifest**：`python -X utf8 _labs\_dex_gc_archive.py [课...]`（五门通用，argv 选课）→ 远端逐件字节核对全对。
8. **台账同步**：课程课件完成情况台账_v1.md（行 47 三门/行 48 口径区＋各课线上实践行）、CSV、文件存储与网盘归档台账_v1.md（远端路径）、总览、变更记录。
9. **commit**：`course(<课>): 线上实践 12 卡收官 — 更新课件台账`（每课一次或合并提交，push）。

## B. 全局终验（五门全过后）

- [ ] 60 卡 labgen_result pass=true（含 L05 重做版，深底备份 .dark.bak 留证）
- [ ] _visual_audit.py 五课全 0 DARK
- [ ] 两个 3test 脚本 DONE N/N pass（dex_gc3_result.json＋next3_3test_result.json）
- [ ] 画廊 /labs.html 五段齐＋每课索引页 12 行全可玩
- [ ] 归档 5×(12 卡×5 件＋方案＋索引＋manifest) 远端核对全对
- [ ] 台账 MD/CSV/网盘台账/总览/变更记录齐
- [ ] git push 完成（log 可查）
- [ ] backlog 收口＋`update_goal complete`
- [ ] 向用户报告：样张链接（http://127.0.0.1:8861/deelab/tongxin_lab.html 等）＋五课目录页＋方案文档路径

## C. 护栏提醒

- sol 1308＝5h 窗耗尽：guard 解析恢复时间自动续跑，勿手动干预；401＝掉登录，需人工。
- 改 JSON 一律 python 重写（utf-8-sig 读→utf-8 写），防 PS BOM。
- 看护重启口径：改 chain_next3.py 后 kill 旧 pid＋Start-Process 重启（空闲轮询无损）。
- 8861 重启不影响批产（批产走 8080 codex-proxy + 自起 Chrome）。
