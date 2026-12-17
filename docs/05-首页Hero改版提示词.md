# 首页 Hero 改版提示词（To B 数据安全风格 → 宠信 PetTrust 版）

> 来源：用户提供的 `securify` 全屏 Hero 提示词。原版是 React + TypeScript + Tailwind 的 SaaS 落地页，
> 本项目是 **Vue 2.7 + Vue Router + 原生 CSS 变量**（无构建、无 Tailwind），因此下面把提示词改写成
> 「同视觉规则、同版式节奏，但可直接落在本项目技术栈与宠物托运业务上」的版本。
>
> 与原版的差异只在四类，其余照搬：**① 技术栈换成 Vue 单文件 + 项目 CSS 变量；② 背景从抽象科技视频换成宠物实景图循环（预留 `<video>` 槽位）；③ 文案换成托运业务；④ 品牌橙只在极小面积保留，主色板仍是纯黑白 + white 透明度。**

---

## 1 字体与全局

- 新增 Google 字体 **Readex Pro**（300/400/500/600/700），走项目已有的自托管镜像：
  `https://miaoda.feishu.cn/fonts/css2?family=Readex+Pro:wght@300;400;500;600;700&display=swap`
  中文继续用 Noto Sans SC，两者组成字体栈：`'Readex Pro', 'Noto Sans SC', system-ui, -apple-system, sans-serif`。
- Hero 内部：`background:#000; color:#fff; -webkit-font-smoothing:antialiased`。
- `html, body, #root` 高度 100% —— 本项目根节点是 `#app`，对应写成 `html, body, #app{height:100%}`。
- 大字类 `.hx-word`：`letter-spacing:-0.04em; line-height:0.95;`。

## 2 区块容器

```html
<section class="hx">              <!-- position:relative; height:100vh; width:100%; overflow:hidden; background:#000 -->
```

高度用 `height:100svh`（移动端地址栏不跳动），并 `min-height:620px` 兜底，防止矮屏压扁。

## 3 背景层（原版为全屏循环视频）

原版：`<video autoPlay loop muted playsInline>` + 指定 mp4。
本项目没有宠物实拍 mp4（素材只有实景图），因此：

- **默认实现**：3 张实景图（狗在车内 / 客厅寄养 / 窗台猫）做 9 秒一轮的交叉淡入，`object-fit:cover`，
  视觉上等价于一条慢速循环视频；切换节奏 3s，`transition:opacity 1.6s ease`。
- **视频槽位保留**：`data()` 里留 `heroVideo:''`，填入任意 mp4 地址即自动切换成 `<video autoplay loop muted playsinline>` 实体，
  图片层降级为 `poster`。这样以后补了实拍素材不用改结构。
- 遮罩：`linear-gradient(90deg, rgba(0,0,0,.82) 0%, rgba(0,0,0,.55) 40%, rgba(0,0,0,.12) 100%)`，
  保证左侧大字与描述在任何一帧上都够对比度。

## 4 悬浮胶囊导航

不新增第二条导航（会与项目既有的 `pt-header` 打架），而是**让既有顶栏在首页自动切换为悬浮胶囊形态**：

- 首页（`$route.path === '/'`）时 `.site-header` 加 `is-hero`：`position:fixed; background:transparent; border:0;`
  导航内容包在胶囊里：`bg-neutral-900/90 backdrop-blur rounded-full`（本项目写成 `rgba(10,10,10,.82)` + `backdrop-filter:blur(14px)`）。
- 左侧胶囊：白色 logo（沿用现有爪印 SVG，`h-5 w-5`）+ 品牌字 `securify` → `securify` 位置写 `宠信 PETTRUST`（小写化处理：`p e t t r u s t` 不适用中文，保持 logo + 中文名）。
- 中间胶囊（`hidden md:flex`）：四个链接 → 「服务项目 / 价格查询 / 托付记录 / 联系我们」，
  `text-neutral-300 hover:text-white transition-colors text-sm px-5 py-2 rounded-full`；悬停底色用 `rgba(255,255,255,.08)`，不用品牌橙。
- 右侧按钮：`get started` → 「立即预约」，`bg-white text-black text-sm rounded-full px-6 py-3 hover:bg-neutral-200`。
- 滚动超过 40px 后顶栏收成实心深色（`rgba(8,8,8,.92)`），保证内页可读性；离开首页恢复项目原有的深色吸顶栏。

## 5 前景内容（`position:relative; height:100%; width:100%`）

三个错位大字，每个都是 `<h1 class="hx-word">`，字号 `text-[14vw] md:text-[13vw]`，`font-weight:500`：

| 词 | 定位 |
| --- | --- |
| `托付` | `left-4 md:left-10 top-[18%]` |
| `每一程` | `right-4 md:right-10 top-[38%]` |
| `都安心` | `left-[18%] md:left-[28%] top-[58%]` |

> 原版是 `protect / your / data` 三个英文词，中文没有大小写，改为三个**语义递进**的三字短句，
> 仍保持「左—右—中左」的错位节奏，字重 500 与原版一致。

描述段落（`absolute left-6 md:left-10 top-[46%] max-w-[240px] text-[15px] leading-snug text-white/90`）：

> 我们把每一次托付都做成可查的记录：接宠体检、在途位置、每日日报、送达复核。

## 6 三处数据

| 位置 | 结构 | 文案 |
| --- | --- | --- |
| 右上 `right-6 md:right-24 top-[14%]` | 斜线 `h-px w-24 bg-white/40 rotate-[20deg]` + 数字 `text-4xl md:text-5xl font-medium` | `+12.8万` / `累计完成托付`（右对齐） |
| 左下 `left-6 md:left-20 bottom-20 md:bottom-24` | 数字 + 斜线 `rotate-[-20deg]` | `+46` / `座城市在服务` |
| 右下 `right-6 md:right-20 bottom-16 md:bottom-20` | 斜线 `rotate-[-20deg]` + 数字 | `+320` / `家认证寄养家庭`（右对齐） |

数字部分用 Readex Pro，`font-variant-numeric:tabular-nums`，避免跳动。

## 7 遮罩与收尾

- 底部渐变：`pointer-events-none absolute bottom-0 left-0 right-0 h-48 bg-gradient-to-b from-transparent to-black`
  （本项目：`.hx-fade{position:absolute;left:0;right:0;bottom:0;height:12rem;background:linear-gradient(to bottom,transparent,#000);pointer-events:none}`）。
- 底部居中一行 `向下查看服务 ↓`（`text-[11px] tracking-[0.2em] text-white/55`），点击滚到服务区。
- Hero 之后接原有的「快捷查询卡」，卡片上移 58px 压在渐变上，保持项目原有动线不丢。

## 8 约束（与原版一致）

1. 所有英文文案小写；中文按中文排版。
2. 导航胶囊 `rgba(10,10,10,.82)` + 背景模糊；**不出现紫/靛蓝**。
3. 只保留两类过渡：导航链接 `hover:text-white`、按钮 `hover:bg-neutral-200`；另有背景淡入与大字入场，其余不加花哨动效。
4. 响应式：`md` 以下隐藏导航链接与三条斜线；字号用 `vw`，`prefers-reduced-motion` 下关闭背景淡入。
5. 品牌橙 `#e95412` 只出现在品牌 logo 与 6px 状态圆点上，不铺面积、不做按钮底色。

---

## 9 与原版的逐项映射

| 原版 | 本项目 | 说明 |
| --- | --- | --- |
| React + TS + Tailwind | Vue 2.7 + 原生 CSS 变量 | 全站技术栈统一，不引入构建链 |
| 全屏 mp4 | 3 张实景图交叉淡入 + `<video>` 槽位 | 没有宠物实拍素材，视觉等价且可随时替换 |
| `protect / your / data` | `托付 / 每一程 / 都安心` | 语义递进，保持错位节奏 |
| `+65k startups use` | `+12.8万 累计完成托付` | 与项目既有统计口径一致 |
| `+1.5b gb data was protected` | `+46 座城市在服务` | 与 46 城覆盖一致 |
| `+300k downloads` | `+320 家认证寄养家庭` | 与首页既有「320+ 认证寄养家庭」一致 |
| 独立 `<nav>` | 复用 `pt-header`，首页切胶囊形态 | 避免双导航，路由切换无闪烁 |

## 10 落地记录（2026-12-17）

- `index.html`：字体 link 合并为 `family=Noto+Sans+SC…&family=Readex+Pro:wght@300;400;500;600;700`；`--font` 首位改为 `Readex Pro`，中文自动回落到 Noto Sans SC。
- `static/css/main.css`：原 `.hero/.slide/.hero-arrow/.hero-dots` 整块（约 54 行）删除，替换为 `.hx-*`；880px 断点内的 `.hero/.slide h1` 死规则同步清理。
- 巨型字实际用 `font-size:min(13vw,19vh)`：纯 `vw` 在 1440×746 这类「宽而矮」的视口里会让「每一程 / 都安心」相互压字，加 `vh` 上限后三行不再重叠，且仍随宽度放大。
- 移动端（≤880px）单独重排：三行字 19% / 30% / 41%，描述段落改为整行块级放在 53%，统计位收到 66px / 58px，滚动提示上移到 126px。
- 「向下查看服务 ↓」不固定在 16px：首页下方的快捷查询卡会压在 Hero 底部（`.quick{margin-top:-58px}`），提示固定在 88px 才不被卡片盖住。
- `pt-header`：`heroMode`（`$route.path === '/'`）+ `solid`（`scrollY > 40`）两个状态；首页为胶囊形态并显示白色「立即预约」，注册按钮在首页隐藏，其余路由完全是原来的深色吸顶栏（实测 `position:sticky`、`.hero-cta` 为 `display:none`）。
- 实测：`shot.py` 桌面 1418×746 与移动 500×690 均 `consoleErrors: 0`、`brokenImages: 0`；首页 `hidden: 0`（reveal 全部触发）、表格 8 行、接口状态「接口已连接 · FastAPI 服务运行中」。
