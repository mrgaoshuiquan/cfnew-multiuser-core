# 部署教程（新手版）

一共 3 大步：① 更新 Cloudflare 后端 → ② 更新 Vercel 前端 → ③ 第一次使用。每步做完再做下一步。

## 第 0 步：先备份
在 Cloudflare 和 Vercel 里，先把你现在能用的版本留着（Vercel 每次部署都有历史记录，出问题可以一键回滚；Cloudflare 的话把旧的 `_worker.js` 留一份）。

## ① 更新 Cloudflare 后端

**如果你的后端是 Pages：**
1. 打开 https://dash.cloudflare.com 并登录。
2. 左边菜单 **Workers 和 Pages** → 点你的那个 Pages 项目。
3. 点 **创建部署**（Create deployment），把 `backend-pages-multiuser.zip` 拖进去上传，点部署。
4. 不要改任何环境变量：`u`（你自己的 UUID）和 KV 绑定（名称 `C`）都保持原样。

**如果你的后端是 Worker：**
1. Workers 和 Pages → 点你的 Worker → **编辑代码**。
2. 全选里面的代码删掉，把 `worker-only-_worker.js` 用记事本打开，全部复制粘贴进去，点 **部署**。

## ② 拿到 3 个 Cloudflare 信息（给面板用）

1. **账户 ID**：登录后在 Workers 和 Pages 概览页右侧能看到 **Account ID**，复制保存。
2. **KV 空间 ID**：左边菜单 **存储和数据库 → KV**，点你绑定给后端的那个 KV 空间，页面里有 **Namespace ID**，复制保存。（一定要是和后端绑定的同一个）
3. **API 令牌**：右上角头像 → **我的个人资料 → API 令牌 → 创建令牌 → 创建自定义令牌**。
   - 权限三栏选：**账户** / **Workers KV 存储** / **编辑**。
   - 账户资源选你自己的账户，然后一路继续，创建。
   - 令牌只显示一次，立刻复制保存。不要发给任何人（包括我）。

## ③ 更新 Vercel 前端

1. 解压 `frontend-panel-multiuser.zip`，得到文件夹 `cfnew-panel-main`。
2. 打开你 GitHub 上现在用来部署面板的那个仓库，把里面的文件**替换成这个文件夹里的内容**（网页上点 Add file → Upload files，把文件夹里所有东西拖进去，同名覆盖，提交 Commit）。不会操作的话告诉我你的仓库情况，我再一步步教。
3. 打开 https://vercel.com → 点你的项目 → **Settings → Environment Variables**，一个一个添加（名字区分大小写）：

| 名字 | 填什么 |
|---|---|
| `w` | 你的 Worker 地址，如 `https://xxx.pages.dev`（不要带末尾斜杠和路径）。**你原来已有，保持** |
| `ADMIN_UUID` | 后端环境变量 `u` 的值（你自己的 UUID） |
| `ADMIN_USER` | 你给后台起的登录名 |
| `ADMIN_PASSWORD` | 后台密码，要长而复杂 |
| `SESSION_SECRET` | 自己敲 40 个以上随机字符（字母数字混着，越乱越好） |
| `CF_ACCOUNT_ID` | 上一步的账户 ID |
| `CF_KV_NAMESPACE_ID` | 上一步的 KV 空间 ID |
| `CF_API_TOKEN` | 上一步的 API 令牌 |

   每个都勾选 Production（也可全选）。
4. 回到 **Deployments**，点最新一条右边的 **⋯ → Redeploy**。等它变成 Ready。

## ④ 第一次使用

1. 打开 `https://你的域名/administrator`，用 ADMIN_USER / ADMIN_PASSWORD 登录。
2. 点 **邀请码** → 填数量（比如 100）→ **生成邀请码** → **复制未使用的**，发给你的用户（一人一个，用过即作废）。
3. 用户打开 `https://你的域名/login` 点“注册”，填用户名、密码、邀请码，就会进入自己的面板，订阅链接是他们自己的。
4. 封禁：后台 **用户** 列表里点 **封禁**。约 30 秒内该用户的订阅和新连接失效，他也无法登录。点 **解封** 恢复。
5. 你自己的全局设置（ProxyIP、Socks5 等）：后台右上角 **全局节点配置**，这是原来的完整面板，只有管理员能进。

## 需要知道的事

- **用户能改什么**：只有优选 IP、协议开关、运营商和 IPv4/IPv6 这类订阅设置；ProxyIP、Socks5、Trojan 密码等全局设置只有你能改，所有用户共用。
- **封禁的延迟**：新连接约 30 秒内被拒；已经连着的会话要等它自己断开。
- **Cloudflare 免费额度**：KV 免费版每天只能写 1000 次，读 10 万次。注册、封禁、保存设置、登录失败都会写入。100 人日常够用，但如果大量用户同时频繁改配置会不够，到时升级 Workers 付费版（约 5 美元/月）即可。
- **你之前改的登录页**：这个版本用新的登录系统替换了它。logo 想换，替换 `src/logo.svg` 这个文件即可。
- **旧入口已关闭**：`/panel?uuid=…`、`/worker-api/…` 这些原版公共入口现在返回 404。
- **管理员自己的订阅**：仍然是 `https://你的域名/你的UUID/sub`，用原来的 UUID 节点不受影响。
- **登录失败锁定**：同一账号连续输错 5 次锁 15 分钟，记录在 KV，换浏览器、清缓存都没用；后台连续错 5 次锁 30 分钟。
