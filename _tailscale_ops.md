# Tailscale 现状与操作纪律（2026-11-26 修复后）

## 一、两个实例，各管一件事

| 实例 | 节点名 | IP | 用途 | 启动方式 |
|---|---|---|---|---|
| 系统服务（推荐日常用） | desktop-n0hhqn3-sys | `100.84.28.40` | 电脑上网、出口节点、Google | Windows 服务 `Tailscale`（自动启动） |
| 用户态实例（画廊用） | desktop-n0hhqn3-2 | `100.74.238.39` | `tailscale serve 8861 → 127.0.0.1:8861`，公网 `http://199.68.217.229:8861/` 靠它 | `_start_tailscale_gallery.ps1`，state 在 `runs\_tsuser4` |

**两个都别删。** 用户态实例承载视频画廊的 nginx 反代，停掉画廊就 404/超时；系统实例承载本机上网。

## 二、系统实例当前配置（已登录并验证）

- 登录方式：auth key（不要用浏览器授权，Google OAuth 在无出口时是死循环）
- `accept-dns = true`（关键：否则 DNS 被污染，google.com 解析到 `2001::1` / `185.45.5.35`，必超时）
- 出口节点：rainyun 系列，`exit-node-allow-lan-access = true`
- 验证：`curl https://www.google.com` → 200；`youtube` → 200；`accounts.google.com` → 302

## 三、纪律（硬约束）

1. **不允许登出** tailscale；不允许 `tailscale down`；不允许结束 `tailscaled` / `tailscale` 进程。
2. 只允许在「直连」与「走本地代理 8899」之间切换：
   - 直连：清空 `HTTP_PROXY/HTTPS_PROXY`
   - 非直连：`HTTP_PROXY=http://127.0.0.1:8899`（`_local_connect_proxy.py`，ComfyUI 自带 python 启动）
3. 修网络只动 `tailscale set`（改 prefs），不动进程与登录态。

## 四、常见故障对照

| 现象 | 检查 | 处理 |
|---|---|---|
| Google 打不开但 `curl` 也失败 | `nslookup www.google.com` 是否返回 `2001::1` | `tailscale set --accept-dns=true` |
| 全部外网不通 | `tailscale status --json` 看 `ExitNodeStatus.Online` | `tailscale set --exit-node=<rainyun IP>` |
| 画廊 404 | 用户态实例 `serve status` | 重跑 `_start_tailscale_gallery.ps1`（只碰用户态实例） |
| 公网 8861「TCP 可连、HTTP 挂起 0 字节」 | `Get-NetTCPConnection -LocalPort 8899` 是否监听；用户态 `status` 自身节点是否 offline | 根因多为本地 CONNECT 代理 8899 退出导致用户态节点 offline；重跑 `_start_tailscale_gallery.ps1` 恢复 |
| 系统实例显示 Logged out | `tailscale status` | `tailscale up --authkey=tskey-auth-...`（勿用浏览器授权） |

## 五、2026-12-13 公网 8861 挂起故障（已修，附守护）

- **现象**：`http://199.68.217.229:8861/glv.html` 超时；外部节点 `check-tcp` 显示 8861 端口可连（0.1—0.2 s），但 `check-http` 25 s 超时 0 字节；同机 8862 返回 502。本机 `127.0.0.1:8861` 与系统尾网 `100.84.28.40:8861` 均 200。
- **根因**：公网 8861 由 rainyun VPS（199.68.217.229，同时是系统实例的出口节点）转发到用户态 tailscale 节点 `desktop-n0hhqn3-2`（100.74.238.39）。用户态 tailscaled 以 `--tun=userspace-networking` 运行，控制面与数据面都依赖本机 CONNECT 代理 `127.0.0.1:8899`；该代理进程已退出（节点显示 offline，last seen 2d），VPS 侧 TCP 仍 accept、但后端无节点，故 HTTP 挂起。
- **处理**：重跑 `_start_tailscale_gallery.ps1`（拉起 8899 代理 → tailscaled 自动重连 → 重新 `serve --bg --tcp=8861`）；用户态节点恢复 online，公网从保加利亚/美国外部节点实测 **HTTP 200（约 1.0—1.2 s）**，`/gcv.html` 与 `/glv.html` 均恢复。
- **防复发**：新增 `_gallery_guard.ps1`，检查 ①8899 是否监听 ②用户态节点是否 offline ③8861 是否监听，必要时自动重启代理/节点栈/`_serve_t1.py`；已注册计划任务 **"103 Gallery Guard"**（每 5 分钟，Interactive only），`Last Result: 0`。守护日志 `runs/_tsuser4/guard.log`。
