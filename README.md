# CFnew 多用户内核（cfnew-multiuser-core）

> **这是 [byJoey/cfnew](https://github.com/byJoey/cfnew)（`core-only` 精简内核分支，版本 2026.10.17.2）的二次开发版本，不是原版。**
> 在原版内核上增加了「多用户补丁」：除管理员 UUID 外，后端还会去 Cloudflare KV 里查用户表，**按用户逐个放行或封禁**。其余协议、订阅、配置能力与原版内核一致。
> 原作者的来源和致谢保留，见文末「[来源与修改说明](#来源与修改说明)」。

配套前端面板（Vercel 端）：**[cfnew-multiuser-panel](https://github.com/mrgaoshuiquan/cfnew-multiuser-panel)**。**两个仓库必须配合使用**：本仓库是后端（Cloudflare），负责代理转发；前端负责注册、登录、管理后台和订阅。

> 本项目供学习与网络技术研究，请遵守当地法律及所用平台的服务条款。

## 目录

- [仓库里有什么](#仓库里有什么)
- [先搞清楚：Pages 还是 Worker](#先搞清楚pages-还是-worker)
- [方式一：Cloudflare Pages 部署（推荐新手）](#方式一cloudflare-pages-部署推荐新手)
- [方式二：Cloudflare Worker 部署](#方式二cloudflare-worker-部署)
- [必做：创建并绑定 KV](#必做创建并绑定-kv)
- [验证后端是否正常](#验证后端是否正常)
- [变量说明](#变量说明)
- [多用户补丁是怎么工作的](#多用户补丁是怎么工作的)
- [升级到上游新版本（重新打补丁）](#升级到上游新版本重新打补丁)
- [Free CPU 保护](#free-cpu-保护)
- [常见问题排查](#常见问题排查)
- [下一步：部署前端](#下一步部署前端)
- [来源与修改说明](#来源与修改说明)

## 仓库里有什么

| 文件 | 用途 |
| --- | --- |
| `pages.zip` | **Pages 部署用**。压缩包根目录只有一个 `_worker.js`（已含多用户补丁）。 |
| `worker.js` | **Worker 部署用**。内容与 `_worker.js` 相同，复制粘贴到 Worker 编辑器即可。 |
| `tools/apply-multiuser-patch.py` | 补丁脚本，上游升级后用来重新生成（高级用户用，新手可忽略）。 |
| `README.md` | 本说明。 |

> 注意：`pages.zip` 里面必须直接是 `_worker.js` 文件，**不能再套一层文件夹**，否则 Pages 认不出来。

## 先搞清楚：Pages 还是 Worker

| | Pages | Worker |
| --- | --- | --- |
| 难度 | 上传 zip 即可，新手友好 | 需要复制粘贴代码 |
| 自定义域名 | 支持 | 支持 |
| 本仓库文件 | `pages.zip` | `worker.js` |

两种选一个就行，**不用两个都部署**。下面按步骤分别说明；**新手建议用 Pages**。

## 方式一：Cloudflare Pages 部署（推荐新手）

### 1. 准备文件

1. 下载本仓库的 `pages.zip`（点文件 → 右上角下载按钮；**不要解压**）。
2. 准备一个管理员 UUID：用在线 UUID 生成器生成 v4，**全部小写**，记下来（后面前端也要填一模一样的）。

### 2. 创建 Pages 项目

1. 登录 [Cloudflare 控制台](https://dash.cloudflare.com/)。
2. 左侧 **计算（Workers 和 Pages）→ 创建 → Pages 标签页 → 上传资产（Direct Upload / Upload assets）**。
3. 项目名称自己起，例如 `my-core`（它会成为域名 `my-core.pages.dev`）。点创建项目。
4. 把 `pages.zip` 拖进上传区（部分界面会提示选文件夹或文件，选择 zip 或把里面的 `_worker.js` 放在一个空文件夹里上传），点 **部署站点**。
5. 看到部署成功后，点 **继续处理项目**。

### 3. 设置环境变量

1. 进入项目 → **设置（Settings）→ 变量和机密（Variables and Secrets）**（也可能叫「环境变量」）。
2. 在 **生产（Production）** 下点 **添加**：
   - 类型：**文本（Text）**
   - 变量名称：`u`（小写）
   - 值：你的管理员 UUID
3. 保存。

> ⚠️ **一定要设置 `u`。** 不设置时后端会悄悄使用内置的默认 UUID，所有人都知道，等于没锁。

### 4. 绑定 KV（见下一节）并设置兼容日期

1. 项目 **设置 → 运行时（Runtime）→ 兼容性日期**，填 `2026-01-20`。
2. 完成下一节的 KV 绑定。

### 5. 重新部署

修改变量、绑定、兼容日期后，**必须重新部署才生效**：项目 → **部署（Deployments）** → 重新上传一次 `pages.zip`，或在最新部署右侧菜单选择重试 / 重新部署。

## 方式二：Cloudflare Worker 部署

1. Cloudflare 控制台 → **计算（Workers 和 Pages）→ 创建 → Workers → 创建 Worker**，名称自己起，点部署。
2. 点 **编辑代码**，**删除**编辑器里原有的全部内容，打开本仓库的 `worker.js`，**全选复制**，粘贴进去。**不要删掉文件开头的 `import` 和结尾的 `export default`**，点 **部署**。
3. Worker 页面 → **设置 → 变量和机密**，添加文本变量 `u` = 管理员 UUID。
4. **设置 → 运行时 → 兼容性日期** 填 `2026-01-20`。
5. 绑定 KV（见下一节）。
6. **设置 → 域和路由** 绑定你的域名或使用 `workers.dev` 地址。
7. 重新部署。

## 必做：创建并绑定 KV

多用户功能**必须**绑定 KV：用户表、配置都存在这里，前端面板和后端共用它。

### 创建 KV

1. 控制台左侧 **存储和数据库 → KV → 创建**。
2. 名称随意（如 `cfnew-kv`），点添加。
3. 进入该 KV，**复制命名空间 ID**，后面部署前端时要填（`CF_KV_NAMESPACE_ID`）。

### 绑定到后端

**Pages：** 项目 → **设置 → 绑定（Bindings）→ 添加 → KV 命名空间**
**Worker：** Worker → **设置 → 绑定 → 添加 → KV 命名空间**

- 变量名称：**`C`**（大写，也可以用小写 `c`）
- KV 命名空间：选上面创建的那个

保存后**重新部署**。

> 前端面板与后端必须绑定/使用**同一个** KV 命名空间，否则注册的用户后端查不到，节点连不上。

## 验证后端是否正常

把下面的 `你的后端地址` 换成你的域名（例如 `https://my-core.pages.dev`），`UUID` 换成管理员 UUID。

| 访问地址 | 正常结果 | 说明 |
| --- | --- | --- |
| `https://你的后端地址/` | 页面显示 `hello` | 后端在运行 |
| `https://你的后端地址/UUID` | 显示 `{"error":"Not Found"}` | **这是正常的**，精简内核没有这个页面 |
| `https://你的后端地址/UUID/api/config` | 一段 JSON，含 `uuid`、`"kvEnabled":true`、`coreVersion` | ✅ **这才是正确的检查方式** |

如果 `kvEnabled` 是 `false`：KV 没绑定好，检查变量名是不是 `C`，并确认已重新部署。

## 变量说明

在 Pages / Worker 的变量里设置。**KV 中保存的配置优先于环境变量。**

| 变量 | 说明 |
| --- | --- |
| `u` / `U` | **管理员 UUID，必填。** 必须与前端的 `ADMIN_UUID` 一致，建议小写。 |
| `C` / `c`（KV 绑定） | **必须绑定 KV**，用于多用户与在线保存配置。 |
| `d` / `D` | 自定义配置入口路径（可选）。 |
| `ev` / `et` / `ex` | 协议开关：VLESS / Trojan / xhttp。**多用户下以管理员全局配置为准。** |
| `p` / `P` | 反代 / 出站相关（可选）。 |
| `s` / `S` | 出站代理设置（可选）。 |
| `qj` / `QJ` | 全局代理相关开关（可选）。 |
| `yx` / `YX` | 优选地址（可选）。 |
| `yxURL` / `YXURL` / `YX_URL` | 在线优选地址列表 URL（可选）。 |
| `jk` / `JK` | 家宽链式相关（可选）。 |
| `freeCpu` / `FREE_CPU` | 设为 `yes` 开启 Free CPU 保护（没有 KV 时才需要，KV 中设置优先）。 |

> 以上除 `u` 和 KV 外都是可选的，**第一次部署只需要 `u` + KV。** 其余项的详细含义与上游一致，可查看上游 [byJoey/cfnew](https://github.com/byJoey/cfnew/tree/core-only) 说明。

## 多用户补丁是怎么工作的

### 目标

原版只认**一个** UUID（环境变量 `u`）。补丁让后端在「UUID 不等于管理员 UUID」时，再去 KV 查用户表，决定是否放行。

### 数据（由前端面板写入）

| KV Key | 内容 |
| --- | --- |
| `user:<uuid>` | 用户记录，关键字段：`status`（`active` / `banned`）、`expire`（到期毫秒时间戳，0 为永久） |
| `th:<sha224(uuid)>` | Trojan 使用的密码哈希 → 对应 uuid |

### 放行逻辑

- **VLESS：** 从连接头里取出 UUID。等于管理员 UUID → 照原样放行；否则查 `user:<uuid>`，**状态为 active 且未过期**才放行。
- **Trojan：** 从连接里取出 56 位哈希，查 `th:<哈希>` 得到 uuid，再查 `user:<uuid>` 同样判断。
- 查询结果会在内存里缓存约 **30 秒**。所以封禁、解封、到期最多约 30 秒后对**新连接**生效；**已经建立的长连接不会被强制断开。**
- KV 暂时读不出来时，若有旧缓存就沿用旧缓存，否则按「未知用户」拒绝。

### 代码改动（共三处替换 + 一块新增）

在 `_worker.js` 里：

1. 文件开头新增一个模块级缓存 `const __uc=new Map();`
2. 在主函数 `$n(A){` 开头注入四个辅助函数：`__mu`（读 KV，30 秒缓存）、`__ok`（判断用户是否可用）、`__vu`（VLESS 查用户）、`__tu`（Trojan 查用户）。
3. 三处替换：

```text
const W=fn(T,k);              →  const W=fn(T,await __vu(T,D,k));
const W=await yn(T,k);        →  const W=await yn(T,await __tu(T,D,k));
o=await wn(ce||n)             →  o=await wn(n&&n[0]==="\u0001"?n.slice(1):ce||n)
```

> 这些是压缩后的变量名，**不同版本的上游会变**，所以补丁脚本会严格检查每一处只出现一次，对不上就直接报错，不会悄悄打出一个坏文件。

管理员 UUID 的行为和原版完全一样，**即使 KV 出问题，管理员自己的节点也不受影响。**

## 升级到上游新版本（重新打补丁新手可忽略）

上游（byJoey/cfnew `core-only` 分支）更新后，想跟进新版本：

1. 从上游 Releases 下载新的 `_worker.js`，放到一个新的空文件夹，例如 `work/_worker.js`。
2. 需要安装 Python 3（电脑上没有的话到 [python.org](https://www.python.org/) 下载）。
3. 在本仓库根目录运行：

```bash
python3 tools/apply-multiuser-patch.py work/_worker.js out_worker.js
```

4. 成功会输出文件长度，生成 `out_worker.js`。
5. 失败（出现 `AssertionError`，后面跟着一段代码）说明上游改了代码结构，**那三处锚点需要人工对照新代码重新找**——不要强行部署。
6. 用 `out_worker.js` 替换 `worker.js`，并重新打包 `pages.zip`（根目录只放 `_worker.js`）：

```bash
cp out_worker.js _worker.js
zip pages.zip _worker.js
```

7. 部署前先在自己的测试环境验证：管理员 UUID 能连、正常用户能连、被封禁用户连不上。

## Free CPU 保护

后端为 `2026.10.17.2` 或更新版本时，可在前端「管理员全局配置」里开启 **Free CPU 保护**（默认关闭）。开启后保留 WS 和 XHTTP：每条连接上下载合计最多 **384 KiB 或 96 个数据块**，超过就主动断开，新连接重新计算。没有 KV 时可设置变量 `freeCpu=yes` 或 `FREE_CPU=yes`。

这是估算保护，Worker 读不到实时 CPU 余量，不能保证免费账号零超限；正在进行的下载、视频和长连接可能中断，需要客户端重连。

## 常见问题排查

| 现象 | 原因与解决 |
| --- | --- |
| 访问 `/UUID` 显示 `{"error":"Not Found"}` | 正常。请改用 `/UUID/api/config` 检查。 |
| `/UUID/api/config` 里 `kvEnabled` 为 `false` | KV 没绑定 / 变量名不是 `C` / 绑定后没重新部署。 |
| 管理员能连，普通用户连不上 | ① 前后端用的不是**同一个 KV**；② 用户状态不是 active（被封禁或已过期）；③ 刚注册刚封禁需等待约 30 秒缓存；④ 部署的不是打过补丁的版本。 |
| 所有人（含知道默认 UUID 的陌生人）都能连 | 没设置 `u`，后端在使用内置默认 UUID。立即设置 `u` 并重新部署。 |
| 改了变量没生效 | Pages / Worker 改变量、绑定、兼容日期后都要重新部署。 |
| 前端提示读取全局配置失败 | `u` 与前端 `ADMIN_UUID` 不一致，或前端 `w` 地址写错（末尾不要带 `/`）。 |
| Pages 上传后无反应 / 404 | `pages.zip` 里 `_worker.js` 被套了一层文件夹；确认根目录直接是该文件。 |
| 被封禁用户仍在使用 | 已建立的连接要等它自己断开，新连接约 30 秒后被拒绝。 |
| KV 额度不够 | 免费版每天 1000 次写入、10 万次读取。后端只读 KV（有 30 秒缓存），写入主要来自前端。 |

## 下一步：部署前端

后端验证通过后，去部署前端面板：
👉 [cfnew-multiuser-panel](https://github.com/mrgaoshuiquan/cfnew-multiuser-panel#readme)

你需要带去的信息：**后端地址**、**管理员 UUID**、**KV 命名空间 ID**。

## 来源与修改说明

**本项目基于 [byJoey/cfnew](https://github.com/byJoey/cfnew) 的 `core-only` 精简内核二次开发，原作者 byjoey。** 上游 README 致谢并基于以下项目，本项目一并致谢：[zizifn/edgetunnel](https://github.com/zizifn/edgetunnel)、cmliu、qwer-search。

**许可：** 上游内核仓库页面未明确给出许可证文本。本仓库不主张对上游代码的原创权利；如果你要再分发或在此基础上继续开发，请先查阅[上游仓库](https://github.com/byJoey/cfnew)的最新许可与说明，并保留来源。配套前端采用原作者的自定义「CFnew 源码使用与署名许可」，允许修改和再分发，但须保留版权与来源、说明修改内容，**禁止冒充原创**。

### 本版本所做的修改

- 在 `_worker.js` 中新增多用户查询补丁（见上文，三处替换 + 一块新增函数 + 一个缓存）。
- 新增 `tools/apply-multiuser-patch.py` 补丁脚本。
- 重新整理了部署与排错说明。
- 其余代码与上游 `2026.10.17.2` 一致，未做改动。

> 本项目供学习与网络技术研究，请遵守当地法律及所用平台的服务条款。使用者需自行承担使用责任。
