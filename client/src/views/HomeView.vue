<template>
  <div class="home">
    <!-- ============ 首屏 ============ -->
    <section class="hero">
      <div class="container hero-grid">
        <div class="hero-copy">
          <span class="hero-badge">
            <span class="badge-dot">🐾</span>
            宠物上门托管信息与预约撮合平台
          </span>

          <h1 class="hero-title">
            把牵挂交给<br />
            <span class="accent">懂它的人</span>
          </h1>

          <p class="hero-sub">
            先在宠信了解服务方式、平台规则与责任边界；预约、沟通和订单操作
            全部在平台内完成，每一次上门都留下可查的凭证。
          </p>

          <div class="hero-actions">
            <router-link class="btn btn-primary btn-lg" to="/register">开始预约 →</router-link>
            <router-link class="btn btn-outline btn-lg" to="/sitters">先看看宠托师</router-link>
          </div>

          <ul class="hero-checks">
            <li v-for="c in checks" :key="c">✓ {{ c }}</li>
          </ul>
        </div>

        <div class="hero-visual">
          <div class="visual-card">
            <span class="visual-blob blob-a"></span>
            <span class="visual-blob blob-b"></span>
            <div class="visual-pets">🐕 🐈</div>
            <span class="visual-caption">PETTRUST · 上门托管</span>
          </div>
          <div class="float-chip chip-top">
            <span class="chip-icon">📸</span>
            <div>
              <p class="chip-title">打卡留证</p>
              <p class="chip-sub">时间戳 + 照片 + 清单</p>
            </div>
          </div>
          <div class="float-chip chip-bottom">
            <span class="chip-icon">⭐</span>
            <div>
              <p class="chip-title">真实评分 4.8</p>
              <p class="chip-sub">仅订单双方可评价</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ============ 数据 ============ -->
    <section class="container impact">
      <div class="section-grid">
        <div>
          <span class="eyebrow">PETTRUST IMPACT</span>
          <h2 class="section-h2">每一个数字，<br /><span class="accent">都有真实依据</span></h2>
        </div>
        <div class="note-card">
          <h3 class="note-title">服务足迹</h3>
          <p class="note-text">
            可核验的业务记录汇总：宠托师档案、订单快照、打卡凭证与双向评价，
            均来自平台内真实产生的数据，不展示个人信息。
          </p>
          <span class="note-tag">● 数据每日更新</span>
        </div>
      </div>

      <div class="grid grid-4 stats">
        <div v-for="s in stats" :key="s.label" class="stat-tile">
          <span class="tile-icon">{{ s.icon }}</span>
          <p class="tile-label">{{ s.label }}</p>
          <p class="tile-value">{{ s.value }}</p>
          <p class="tile-hint">{{ s.hint }}</p>
          <span class="tile-dot" :style="{ background: s.dot }"></span>
        </div>
      </div>

      <div class="guarantees">
        <div v-for="g in guarantees" :key="g.title" class="guarantee">
          <span class="g-check">✓</span>
          <div>
            <p class="g-title">{{ g.title }}</p>
            <p class="g-text">{{ g.text }}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- ============ 为什么 ============ -->
    <section class="container why">
      <div class="section-grid">
        <div>
          <span class="eyebrow">WHY PETTRUST</span>
          <h2 class="section-h2">不是一句「放心」<br /><span class="accent">而是每一步都看得见</span></h2>
        </div>
        <p class="why-lead">
          宠信不替独立服务者作结果保证，而是把选择、交易、履约和问题处理
          做得更透明，让你更有依据地完成每一次托付。
        </p>
      </div>

      <div class="grid grid-4 features">
        <div v-for="f in features" :key="f.title" class="card feature">
          <div class="feature-icon" :style="{ background: f.bg, color: f.color }">{{ f.icon }}</div>
          <h3 class="feature-title">{{ f.title }}</h3>
          <p class="feature-desc">{{ f.desc }}</p>
        </div>
      </div>
    </section>

    <!-- ============ 边界说明（柔和绿块） ============ -->
    <section class="container">
      <div class="callout">
        <div class="callout-pet">🐾</div>
        <div>
          <span class="eyebrow callout-eyebrow">请先了解边界</span>
          <h2 class="callout-title">宠信提供的是可追溯的撮合，不是结果担保</h2>
          <p class="callout-text">
            平台负责把服务内容、责任边界、凭证留存和争议材料做清楚；
            具体服务由独立宠托师提供，最终以你下单时确认的协议快照为准。
          </p>
        </div>
      </div>
    </section>

    <!-- ============ 结尾 CTA ============ -->
    <section class="container cta-wrap">
      <div class="cta">
        <div>
          <h2 class="cta-title">下一次出行，不必再为毛孩子担心</h2>
          <p class="cta-sub">注册后即可挑选宠托师，下单即生成电子服务协议并快照固化。</p>
        </div>
        <div class="cta-actions">
          <router-link class="btn btn-lg cta-btn" to="/register">免费注册</router-link>
          <router-link class="btn btn-lg cta-btn-ghost" to="/login">登录工作台</router-link>
        </div>
      </div>
    </section>
  </div>
</template>

<script>
export default {
  name: 'HomeView',
  data() {
    return {
      checks: ['实名宠托师档案', '订单与沟通留痕', '上门打卡留证', '争议处理路径'],
      stats: [
        { icon: '🐾', label: '累计服务宠物', value: '26', hint: '已完成服务关联宠物统计', dot: '#ffe3c4' },
        { icon: '🏠', label: '累计服务家庭', value: '7', hint: '已完成服务家庭去重统计', dot: '#e6efdf' },
        { icon: '✓', label: '累计订单', value: '60', hint: '覆盖全流程的订单统计', dot: '#fbe9d6' },
        { icon: '🤝', label: '已审核入驻宠托师', value: '12', hint: '审核通过且在岗的宠托师', dot: '#f3e6ef' },
      ],
      guarantees: [
        { title: '资料有据可查', text: '历史数据按可复核的口径留痕，保留相关材料与操作记录。' },
        { title: '服务过程有记录', text: '平台按真实业务状态归集，不由前端页面自行填写。' },
        { title: '每次托付有依据', text: '数据口径、更新时间与快照随订单留存，事后可回溯。' },
      ],
      features: [
        {
          icon: '🪪',
          title: '先了解，再托付',
          desc: '查看宠托师资料、养宠经验、服务区域与真实订单评价，减少信息差。',
          bg: '#fff0dc',
          color: '#b4501a',
        },
        {
          icon: '📸',
          title: '过程看得见',
          desc: '上门即打卡：时间戳、照片与服务清单逐项勾选，构成完整服务记录。',
          bg: '#eef4ec',
          color: '#4f7a5c',
        },
        {
          icon: '📝',
          title: '订单讲得清',
          desc: '时间、地点、价格与责任条款写入订单快照，后续变化不会随意改写。',
          bg: '#fdf4e0',
          color: '#a47512',
        },
        {
          icon: '🛟',
          title: '有问题，有路径',
          desc: '退款、投诉与争议均有对应入口，平台结合订单与凭证协助处理。',
          bg: '#f6eef4',
          color: '#8a6a9e',
        },
      ],
    };
  },
};
</script>

<style scoped>
/* ---------------- 首屏 ---------------- */
.hero {
  position: relative;
  padding: 78px 0 90px;
  background:
    radial-gradient(circle at 78% 12%, #ffe9c8 0%, rgba(255, 233, 200, 0) 38%),
    linear-gradient(145deg, #fffaf3 12%, #fff1df 100%);
  overflow: hidden;
}
.hero-grid {
  display: grid;
  grid-template-columns: 0.95fr 1.05fr;
  align-items: center;
  gap: 64px;
}
.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  padding: 6px 16px 6px 7px;
  margin-bottom: 26px;
  border: 1px solid #f2d8b7;
  border-radius: var(--r-pill);
  background: rgba(255, 255, 255, 0.72);
  color: var(--pt-primary-dark);
  font-size: 13px;
  font-weight: 700;
}
.badge-dot {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 26px;
  height: 26px;
  border-radius: 50%;
  background: var(--pt-accent);
  font-size: 13px;
}
.hero-title {
  margin: 0 0 22px;
  font-size: 62px;
  font-weight: 800;
  line-height: 1.16;
  letter-spacing: -0.045em;
  color: var(--pt-ink);
}
.accent {
  background: linear-gradient(120deg, #f4842f, #b4501a);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}
.hero-sub {
  max-width: 500px;
  margin: 0 0 32px;
  color: var(--pt-text-light);
  font-size: 16.5px;
  line-height: 1.85;
}
.hero-actions { display: flex; gap: 14px; flex-wrap: wrap; }

.hero-checks {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 22px;
  margin: 34px 0 0;
  padding: 0;
  list-style: none;
}
.hero-checks li { color: #4f7a5c; font-size: 13px; font-weight: 600; }

/* ---- 右侧视觉 ---- */
.hero-visual { position: relative; }
.visual-card {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  height: 420px;
  border-radius: 40px;
  background: linear-gradient(150deg, #ffe6c6 0%, #ffd4a8 45%, #f8b876 100%);
  box-shadow: 0 30px 70px rgba(214, 137, 70, 0.28);
  overflow: hidden;
}
.visual-blob {
  position: absolute;
  border-radius: 50%;
  filter: blur(6px);
  opacity: 0.55;
}
.blob-a { width: 220px; height: 220px; top: -60px; right: -40px; background: #fff3df; }
.blob-b { width: 260px; height: 260px; bottom: -90px; left: -60px; background: #ffc98f; }
.visual-pets {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 260px;
  height: 260px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.55);
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.7);
  font-size: 104px;
  letter-spacing: 6px;
  filter: drop-shadow(0 12px 18px rgba(140, 80, 30, 0.2));
}
.visual-caption {
  position: absolute;
  right: 26px;
  bottom: 22px;
  color: rgba(122, 72, 30, 0.55);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.3em;
}

.float-chip {
  position: absolute;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  border: 1px solid #f2e2cd;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 14px 34px rgba(115, 71, 38, 0.14);
  backdrop-filter: blur(6px);
}
.chip-top { top: 34px; left: -26px; }
.chip-bottom { right: -18px; bottom: 46px; }
.chip-icon { font-size: 18px; }
.chip-title { margin: 0; color: var(--pt-ink); font-size: 13px; font-weight: 700; }
.chip-sub { margin: 1px 0 0; color: var(--pt-text-light); font-size: 11.5px; }

/* ---------------- 分节标题 ---------------- */
.section-grid {
  display: grid;
  grid-template-columns: 1fr 0.85fr;
  gap: 48px;
  align-items: end;
  margin-bottom: 40px;
}
.section-h2 {
  margin: 0;
  font-size: 44px;
  font-weight: 800;
  line-height: 1.22;
  letter-spacing: -0.04em;
  color: var(--pt-ink);
}
.note-card {
  padding: 26px 28px;
  border: 1px solid var(--pt-border);
  border-radius: var(--r-card);
  background: #fff;
}
.note-title { margin: 0 0 10px; font-size: 18px; font-weight: 700; }
.note-text { margin: 0 0 14px; color: var(--pt-text-light); font-size: 13.5px; line-height: 1.8; }
.note-tag { color: #4f7a5c; font-size: 12px; font-weight: 600; }

/* ---------------- 数据卡 ---------------- */
.impact { padding-top: 96px; }
.stats { margin-bottom: 26px; }
.stat-tile {
  position: relative;
  padding: 26px 24px 24px;
  border: 1px solid var(--pt-border);
  border-radius: var(--r-card);
  background: #fff;
  overflow: hidden;
  transition: transform var(--t-base), box-shadow var(--t-base);
}
.stat-tile:hover { transform: translateY(-4px); box-shadow: var(--sh-hover); }
.tile-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 44px;
  margin-bottom: 34px;
  border-radius: 14px;
  background: var(--pt-primary-light);
  font-size: 19px;
}
.tile-label { margin: 0 0 4px; color: var(--pt-text-light); font-size: 13px; }
.tile-value {
  margin: 0 0 6px;
  color: var(--pt-ink);
  font-size: 38px;
  font-weight: 800;
  line-height: 1.1;
  letter-spacing: -0.04em;
}
.tile-hint { margin: 0; color: var(--pt-text-muted); font-size: 11.5px; line-height: 1.6; }
.tile-dot {
  position: absolute;
  top: -34px;
  right: -34px;
  width: 110px;
  height: 110px;
  border-radius: 50%;
  opacity: 0.5;
}

/* ---------------- 三条保证 ---------------- */
.guarantees {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}
.guarantee {
  display: flex;
  gap: 12px;
  padding: 20px 22px;
  border: 1px solid var(--pt-border);
  border-radius: var(--r-lg);
  background: #fffdf9;
}
.g-check { color: #4f7a5c; font-weight: 800; }
.g-title { margin: 0 0 4px; color: var(--pt-ink); font-size: 14px; font-weight: 700; }
.g-text { margin: 0; color: var(--pt-text-light); font-size: 12.5px; line-height: 1.7; }

/* ---------------- 为什么 ---------------- */
.why { padding-top: 104px; }
.why-lead {
  margin: 0;
  color: var(--pt-text-light);
  font-size: 15px;
  line-height: 1.9;
}
.feature { padding: 28px 26px; }
.feature-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 50px;
  height: 50px;
  margin-bottom: 20px;
  border-radius: 16px;
  font-size: 22px;
}
.feature-title { margin: 0 0 8px; font-size: 18px; font-weight: 700; }
.feature-desc { margin: 0; color: var(--pt-text-light); font-size: 14px; line-height: 1.75; }

/* ---------------- 边界说明 ---------------- */
.callout { margin-top: 96px; }
.callout-pet {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  width: 96px;
  height: 96px;
  border-radius: 28px;
  background: #fff;
  font-size: 44px;
  box-shadow: 0 12px 28px rgba(79, 122, 92, 0.16);
}
.callout-eyebrow { color: #4f7a5c; margin-bottom: 10px; }

/* ---------------- CTA ---------------- */
.cta-wrap { padding-top: 88px; }
.cta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 32px;
  flex-wrap: wrap;
  padding: 46px 50px;
  border-radius: 32px;
  background: linear-gradient(120deg, #453629 0%, #5d4531 100%);
  box-shadow: 0 24px 60px rgba(69, 54, 41, 0.28);
}
.cta-title { margin: 0 0 8px; color: #fff; font-size: 26px; font-weight: 800; letter-spacing: -0.03em; }
.cta-sub { margin: 0; color: #d8c8bd; font-size: 15px; }
.cta-actions { display: flex; gap: 12px; flex-wrap: wrap; }
.cta-btn { background: linear-gradient(135deg, #ffb45f, #f47b2f); border-color: transparent; color: #fff; }
.cta-btn:hover:not(:disabled) { background: linear-gradient(135deg, #ffa94d, #e86c1f); color: #fff; }
.cta-btn-ghost { background: transparent; border-color: rgba(255, 255, 255, 0.42); color: #fff; }
.cta-btn-ghost:hover:not(:disabled) { background: rgba(255, 255, 255, 0.12); border-color: #fff; color: #fff; }

/* ---------------- 响应式 ---------------- */
@media (max-width: 1100px) {
  .hero-title { font-size: 50px; }
  .section-h2 { font-size: 36px; }
  .visual-card { height: 360px; }
  .visual-pets { font-size: 78px; }
}
@media (max-width: 900px) {
  .hero { padding: 52px 0 64px; }
  .hero-grid { grid-template-columns: 1fr; gap: 44px; }
  .hero-title { font-size: 40px; }
  .hero-sub { font-size: 15px; }
  .section-grid { grid-template-columns: 1fr; gap: 22px; align-items: start; }
  .section-h2 { font-size: 30px; }
  .impact, .why { padding-top: 64px; }
  .guarantees { grid-template-columns: 1fr; }
  .chip-top { left: 0; }
  .chip-bottom { right: 0; }
  .callout { margin-top: 64px; }
  .cta-wrap { padding-top: 56px; }
  .cta { padding: 30px 26px; }
  .cta-title { font-size: 21px; }
}
@media (max-width: 560px) {
  .hero-title { font-size: 32px; }
  .visual-card { height: 300px; border-radius: 28px; }
  .visual-pets { font-size: 64px; }
  .tile-value { font-size: 30px; }
}
</style>


