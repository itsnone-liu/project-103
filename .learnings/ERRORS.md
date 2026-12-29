# Errors

Command failures and integration errors.

---

## [ERR-20261004-001] edge-tts flags and package workdir

**Logged**: 2026-10-04T01:30:00+08:00
**Priority**: low
**Status**: resolved
**Area**: infra

### Summary
Canvas spike TTS/probe/typecheck chain initially used the wrong edge-tts option, then selected the repository root package and assumed ffprobe was on PATH.

### Error
`edge-tts` required `--file`; `ffprobe` was not recognized; `npm run typecheck` ran the root package because the command workdir was the spike parent rather than `attempt-1`.

### Context
Project 103 Canvas wave-interference spike.

### Suggested Fix
Use `edge-tts --file`, run npm inside the exact Remotion package directory, and resolve an installed ffprobe binary explicitly when PATH lacks it.

### Metadata
- Reproducible: yes
- Related Files: spikes/canvas-wave-interference/narration.txt
- See Also: ERR-20261003-001

### Resolution
- **Resolved**: 2026-10-04T01:31:00+08:00
- **Notes**: Split generation, probing and package-local typecheck into correctly anchored commands.

---

## [ERR-20261003-001] edge-tts relative working directory

**Logged**: 2026-10-03T15:30:00+08:00
**Priority**: low
**Status**: resolved
**Area**: infra

### Summary
Edge TTS failed twice because the narration input and output directory were resolved relative to the wrong working directory.

### Error
`FileNotFoundError` for narration.txt, then for the output audio directory.

### Context
The project workdir was `project/103`, while the first command assumed the spike directory; the second corrected input path but did not create `attempt-1/public/audio`.

### Suggested Fix
Before Edge TTS, create the output directory explicitly and make all paths relative to the declared `workdir`.

### Metadata
- Reproducible: yes
- Related Files: spikes/remotion-textbook-finance-inventory-turnover/narration.txt

### Resolution
- **Resolved**: 2026-10-03T15:32:00+08:00
- **Notes**: Created the audio directory and reran with paths anchored to project/103.

---

## [ERR-20261004-103] Remotion bundled ffmpeg filters

**Logged**: 2026-10-04
**Priority**: medium
**Status**: resolved
**Area**: tests

### Summary
Remotion's bundled FFmpeg did not support assumed contact-sheet filters.

### Error
The actual executable reported missing `pad`, `tile`, `hstack`, and `color` filters; FFmpeg rejected the generated graph.

### Context
Video QA integration using Remotion's internal Windows compositor package, which is not a general full FFmpeg build.

### Suggested Fix
Use actual tested capabilities only; this project now extracts frames with FFmpeg and composes PNG contact sheets with a standard-library codec. For other deployments, prefer full system FFmpeg/ffprobe.

### Metadata
- Reproducible: yes
- Related Files: p103/video_qa.py, tests/test_video_qa.py

---

## [ERR-20261004-104] capital-turnover setup path errors

**Logged**: 2026-10-04
**Priority**: low
**Status**: resolved
**Area**: infra

### Summary
The new video setup repeated two avoidable path mistakes: edge-tts was invoked before its output directory existed, and reference package files were copied using a path relative to the spike parent while the command ran in `final`.

### Error
`FileNotFoundError` for `final/public/audio/narration.mp3`; then `Copy-Item` could not locate the inventory-turnover package and `npm install` fell through to the monorepo workspace package.

### Context
- Edge TTS workdir: capital-turnover spike root.
- Package-copy workdir: capital-turnover `final` directory.

### Suggested Fix
Pre-create TTS output directories. Before copying sibling spike assets, count path levels from the declared command workdir; verify local `package.json` exists before running npm.

### Metadata
- Reproducible: yes
- Related Files: spikes/remotion-textbook-finance-capital-turnover
- See Also: ERR-20261003-001, ERR-20261004-001

### Resolution
- **Resolved**: 2026-10-04
- **Notes**: Created the directory, regenerated TTS, copied package files via `..\..\remotion-textbook-finance-inventory-turnover\final`, and installed locally.

---

## [ERR-20261028-BOOT] embedded_python_import_path

**Logged**: 2026-10-28
**Priority**: medium
**Status**: resolved
**Area**: infra

### Summary
Batch driver could not import a project-local verification module under ComfyUI embedded Python.

### Error
`ModuleNotFoundError: No module named '_freeze_check'`

### Context
The isolated embedded interpreter using a `._pth` file did not automatically add the project script directory to `sys.path`. Added an explicit project-root bootstrap in `_mui_batch1.py`.

### Suggested Fix
Keep explicit `sys.path` initialization in standalone scripts run by the embedded interpreter.

### Metadata
- Reproducible: yes
- Related Files: `_mui_batch1.py`, `_freeze_check.py`

### Resolution
- **Resolved**: 2026-10-28
- **Notes**: Added ROOT to sys.path before local imports; subsequent batch completed machine gates successfully.

---

## [ERR-20261028-TTS-CACHE] stale_sentence_audio_reused

**Logged**: 2026-10-28
**Priority**: high
**Status**: resolved, but pronunciation remediation still pending
**Area**: backend

### Summary
A TTS rerun rebuilt timing and video but silently reused sentence WAVs synthesized with the old text.

### Error
Unexpected result: sentence cache `.txt` files still matched the visible storyboard text, so `audio.py` reused old WAVs and skipped the new synthesis-only `App` → `A P P` mapping.

### Context
Deleted timing/narration/output artifacts but initially missed `audio/voice/<title>/sent_NN.wav` and matching `.txt` caches. Detected by comparing sentence-cache timestamps against regenerated timing timestamps. Stopped downstream subtitle repair before accepting the outputs.

### Suggested Fix
Clear the affected per-segment voice cache directories before synthesis-only text substitutions, then rerun the full chain and verify the cache timestamps are new.

### Metadata
- Reproducible: yes
- Related Files: `audio.py`, `_mui_batch1.py`, `_mui_app_pron_repair.py`, `_mui_app_hyphen_rerun.py`

### Resolution
- **Resolved**: 2026-10-28
- **Notes**: Cleared sentence caches; discovered CosyVoice v2 collapses `A P P` spaces to the same speech as literal `App` (identical WAV hash). Hyphens were then tried, but user confirmed CosyVoice says “杠”. This pronunciation strategy is rejected. A new short SSML `characters` sample is available for user audition; do not treat this cache incident as proof the pronunciation is fixed.

---

## [ERR-20261029-MUI-SWITCH] generated WEB_2D script duplicate lexical declaration

**Logged**: 2026-10-29
**Priority**: high
**Status**: resolved for mui-7-01; prevention pending for remaining B3 segments
**Area**: tests

### Summary
The first B3 render failed because generated JavaScript declared the same `const` name in two switch cases without block scopes.

### Error
Chrome never exposed `window.P103`; `web2d_capture.mjs` timed out waiting for the capture contract. `capture_errors.json` remained empty, so the producer's reported render-contract timeout obscured the parse-time JavaScript error.

### Context
- `runs/mui-7-01/code/index.html` contained `const xs` in both `case 33` and `case 37` of one `switch`.
- `node --check` identified `SyntaxError: Identifier 'xs' has already been declared`.
- Renamed the second variable and wrapped that case in a block; `node --check` passed, then the browser probe returned duration 305.939 with `errs: []`.
- The segment was rerun and its machine gates passed (duration 305.939s, 44 sentences, no freeze windows, frame vitality samples 155).

### Suggested Fix
For future WEB_2D outputs, run Node syntax validation immediately after codegen; case-local `const`/`let` declarations in a switch must use braces or unique names. Capture console/page errors in preflight so syntax errors are reported directly rather than as a generic contract timeout.

### Metadata
- Reproducible: yes
- Related Files: `_mui_batch3.py`, `pipeline/produce.py`, `pipeline/adapters/web2d_capture.mjs`, `runs/mui-7-01/code/index.html`
- Source: error investigation

---

## [ERR-20261029-MUI-BAND] deterministic subtitle-band patch selector mismatch

**Logged**: 2026-10-29
**Priority**: high
**Status**: resolved
**Area**: tests

### Summary
A one-off band-cleanup script failed partway because it assumed shared footer helper text that differs across MUI clip templates.

### Error
The script stopped with `expected 1 substitutions, got 0` on `mui-4-02`; an attempted mask also used `ctx` in a template whose canvas context is named `g`, causing render failure. Later visual sampling showed some masked regions were clipped or not drawn last, so they did not reliably clear the final frame.

### Context
Subtitle-safe band repair on B2. Templates vary by canvas context name, draw order, and footer/caption function. Running the original patch script again after manual edits was not idempotent.

### Suggested Fix
Inspect each template and `renderFrame` first; patch the final canvas draw after all clipping/restores using the correct context, then render with `--repair-rounds 0`. Verify the raw pre-mux crop at y=930 visually, and require fresh output timestamps plus successful QA/mux before declaring success.

### Metadata
- Reproducible: yes
- Related Files: `_mui_subtitle_band_fix.py`, `_mui_subtitle_band_rerender.py`, and the four affected `runs/mui-*/code/index.html` files

---

## 2026-11-29 codex-proxy 401 鉴别与远程登录
- **症状**：`http://127.0.0.1:8080/v1/chat/completions` 401 ≠ 账户掉线。先 `GET /auth/status`：`authenticated/pool` 字段才是账户真实状态；`/v1/*` 需要 `Authorization: Bearer <proxy_api_key>`（status 响应里直接给，如 `cpk-...`），裸调用必 401。
- **模型名**：ChatGPT 账户走 Codex 通道只认池内别名（`/v1/models`：gpt-5.6-sol、gpt-6.2-sol 等），用 `gpt-5.2` 这类裸名会 400 "not supported"。
- **远程登录（人不在电脑前）**：`POST /auth/login-start` → 手机打开 authUrl（被墙就手机 Tailscale 出口）→ 授权后回调落在打不开的 `localhost:1455/auth/callback?code=...&state=...` → 人把整条 URL 发回 → `POST /auth/code-relay {"callbackUrl":...}` 本机完成交换入池。设备码端点 `/oauth/device/code` 在 OpenAI 侧 404，不可用。
- **出口**：本机 Python urllib 直连 auth.openai.com 被 CF 530/403（指纹问题），代理自带 codex-tls 指纹可穿透；tailscale 出口节点雨云已选中。

## 2026-11-29 现代设计史 0/66 误判（台账口径错误）
- **现象**：台账长期记现代设计史「0/66 段、82 个工作目录无 final 成片」，实际云端 /apps/ss2archive/103/现代设计史/视频/ 早已归档 82 段 final（1.83 GB，2026-11-13）。
- **根因**：视频完成度只查本地 uns/dh-*（本地已清理/成片移走后只剩工作目录），未核云端归档目录；「82 个工作目录」恰是 82 段 final 的镜像证据，却被反读为未完成。
- **规则**：判断成片状态必须云端目录清点（bdpan ls + 字节数）优先于本地 runs；「工作目录数=段数且目录在但 final 不在」时，先查网盘是否已归档再下结论。


## 2026-11-29 用户口径纠正：完整度判定标准
- **纠正 1**：章节测验与线上实践为**二选一**——有其一即达标，不能把「无线上实验」一概记为缺口。补齐口径时先查该课是否已有章节测验。
- **纠正 2**：现代设计史/人体工程学/环境心理学为**指定教材**课程，无需自编读本/装配 DOCX；「教材未装配」「教材未成」不是缺口。
- **教训**：完整度标准以用户口径为准且会演进（本轮一次落账三则）；台账指标（如「有线上实验 5 门」）长期未随明细同步，产生陈旧值——每次口径变更时应重扫全部课程行再更新总览。


## [ERR-20261219-001] file-write path typo + force overwrite learning file

**Logged**: 2026-12-19T12:32:00+08:00
**Priority**: high
**Status**: resolved
**Area**: infra

### Summary
把 `qjcNetDiskDownload` 打成 `qjcNetNetDiskDownload`（本会话第 3 次），write 工具在错拼路径创建了整棵假树；修复转移时 Copy-Item -Force 覆盖了 git 已跟踪的 `.learnings/LEARNINGS.md`（旧 6 条记录）。

### Error
- 错拼路径: `D:\qjcNetNetDiskDownload\deepseek-harness\project\103\.learnings\LEARNINGS.md`
- LEARNINGS.md 被覆盖为 2839 B（原文 6 条记录全丢于工作区）

### Context
写 self-improvement 记录时手滑；随后 Copy-Item -Force 没加 Test-Path 断言（ERRORS/FEATURE 两个文件都加了保护，唯独 LEARNINGS.md 漏了）。

### Suggested Fix
① qjc 开头的长路径一律从既有输出复制或用变量，不手打；② 对已存在文件的合并写，先 `git show HEAD:<file>` 取底本；③ Copy-Item/写文件前对已存在文件一律 Test-Path 断言，禁止盲 -Force。

### Resolution
- **Resolved**: 2026-12-19T12:31:00+08:00
- **Notes**: `git show HEAD:.learnings/LEARNINGS.md` 恢复旧 6 条并追加新 2 条（合并后 8 条 10,608 B）；错拼目录树已删除。

### Metadata
- Reproducible: yes
- Pattern-Key: harden.path_typo_qjcnet
- Recurrence-Count: 3
- First-Seen: 2026-12-18
- Last-Seen: 2026-12-19

---
