<template>
  <div class="home">
    <!-- 首屏 -->
    <section class="hero">
      <div class="container hero-inner">
        <span class="hero-badge">🐾 实名宠托师 · 全程打卡留证</span>
        <h1 class="hero-title">让每一次上门喂养<br />有据可查、有约可依</h1>
        <p class="hero-sub">
          节假日出行，毛孩子独自在家？宠信为每一次上门喂养建立信任闭环——
          实名档案 · 电子协议 · 打卡留证 · 双向评价。
        </p>
        <div class="hero-actions">
          <router-link class="btn btn-primary btn-lg" to="/register">立即开始</router-link>
          <router-link class="btn btn-outline btn-lg" to="/sitters">浏览宠托师</router-link>
        </div>
        <div class="hero-stats">
          <div class="hero-stat">
            <p class="stat-num">100%</p>
            <p class="stat-text">宠托师实名认证</p>
          </div>
          <div class="hero-stat">
            <p class="stat-num">4 重</p>
            <p class="stat-text">全程留证环节</p>
          </div>
          <div class="hero-stat">
            <p class="stat-num">30 分钟</p>
            <p class="stat-text">异常响应时限</p>
          </div>
        </div>
      </div>
    </section>

    <!-- 四重信任机制 -->
    <section class="container features">
      <div class="section-head">
        <h2 class="section-h2">四重信任机制</h2>
        <p class="section-desc">从建档到评价，每个环节都留下可追溯的凭证</p>
      </div>

      <div class="grid grid-4">
        <div v-for="f in features" :key="f.title" class="card card--hover feature">
          <div class="feature-icon" :style="{ background: f.bg, color: f.color }">{{ f.icon }}</div>
          <h3 class="feature-title">{{ f.title }}</h3>
          <p class="feature-desc">{{ f.desc }}</p>
        </div>
      </div>
    </section>

    <!-- 服务流程 -->
    <section class="container steps-section">
      <div class="section-head">
        <h2 class="section-h2">下单到完结，只要四步</h2>
        <p class="section-desc">权责在协议里写清，过程在时间线里留痕</p>
      </div>

      <div class="steps">
        <div v-for="(s, i) in steps" :key="s.title" class="step">
          <div class="step-num">{{ i + 1 }}</div>
          <h4 class="step-title">{{ s.title }}</h4>
          <p class="step-desc">{{ s.desc }}</p>
        </div>
      </div>
    </section>

    <!-- 行动号召 -->
    <section class="container cta-wrap">
      <div class="cta">
        <div>
          <h2 class="cta-title">下一次出行，不必再为毛孩子担心</h2>
          <p class="cta-sub">注册后即可查看附近宠托师的报价与评价，下单即生成电子服务协议。</p>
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
      features: [
        {
          icon: '🪪',
          title: '实名档案',
          desc: '宠托师实名信息与养宠经验档案，宠物健康状况、喂食禁忌提前建档，上门之前彼此心里有底。',
          bg: '#e8f5f3',
          color: '#21867a',
        },
        {
          icon: '📝',
          title: '电子协议',
          desc: '下单即签署服务协议，健康状况与责任边界写清存档，协议快照固化在订单里，事后不再扯皮。',
          bg: '#fdf3e7',
          color: '#c97b3d',
        },
        {
          icon: '📸',
          title: '打卡留证',
          desc: '每次上门强制打卡：时间戳 + 现场照片 + 服务清单逐项确认，服务过程全程可追溯。',
          bg: '#e8f2fb',
          color: '#3d8bd4',
        },
        {
          icon: '⭐',
          title: '双向评价',
          desc: '订单完成双方互评，信用沉淀替你淘汰不专业的人，好宠托师值得被更多人看见。',
          bg: '#f1ebfc',
          color: '#7c5cbf',
        },
      ],
      steps: [
        { title: '完善宠物档案', desc: '填写品种、年龄、健康备注与喂养禁忌。' },
        { title: '挑选宠托师', desc: '按区域与报价筛选，查看经验与历史评价。' },
        { title: '下单签协议', desc: '确认时间与进门方式，协议自动快照固化。' },
        { title: '打卡与互评', desc: '上门打卡留证，服务完结后双方互评沉淀信用。' },
      ],
    };
  },
};
</script>

<style scoped>
/* ---- 首屏 ---- */
.hero {
  background: linear-gradient(180deg, #eef8f6 0%, #f7fbfa 55%, var(--pt-bg) 100%);
  padding: 84px 0 72px;
  text-align: center;
}
.hero-inner { display: flex; flex-direction: column; align-items: center; }
.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 16px;
  border-radius: var(--r-pill);
  background: #fff;
  color: var(--pt-primary-dark);
  font-size: 13px;
  font-weight: 500;
  box-shadow: var(--sh-sm);
}
.hero-title {
  margin: 24px 0 20px;
  font-size: 46px;
  font-weight: 700;
  line-height: 1.32;
  letter-spacing: -1px;
  color: var(--pt-ink);
}
.hero-sub {
  max-width: 620px;
  margin: 0;
  color: var(--pt-text-light);
  font-size: 17px;
  line-height: 1.75;
}
.hero-actions { display: flex; gap: 14px; justify-content: center; margin-top: 32px; flex-wrap: wrap; }

.hero-stats {
  display: flex;
  gap: 56px;
  margin-top: 56px;
  padding-top: 32px;
  border-top: 1px solid rgba(42, 157, 143, 0.16);
}
.hero-stat { min-width: 96px; }
.stat-num { margin: 0 0 2px; color: var(--pt-primary-dark); font-size: 26px; font-weight: 700; }
.stat-text { margin: 0; color: var(--pt-text-light); font-size: 13px; }

/* ---- 分节标题 ---- */
.section-head { text-align: center; margin-bottom: 40px; }
.section-h2 { font-size: 30px; font-weight: 700; margin: 0 0 10px; letter-spacing: -0.5px; }
.section-desc { margin: 0; color: var(--pt-text-light); font-size: 15px; }

/* ---- 特性卡 ---- */
.features { padding: 72px 20px 0; }
.feature { text-align: left; padding: 28px 24px; }
.feature-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 52px;
  height: 52px;
  margin-bottom: 18px;
  border-radius: 14px;
  font-size: 24px;
}
.feature-title { margin: 0 0 8px; font-size: 17px; font-weight: 600; }
.feature-desc { margin: 0; color: var(--pt-text-light); font-size: 14px; line-height: 1.7; }

/* ---- 流程 ---- */
.steps-section { padding: 72px 20px 0; }
.steps {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 20px;
}
.step {
  position: relative;
  padding: 26px 24px;
  border-radius: var(--r-card);
  background: #fff;
  box-shadow: var(--sh-card);
}
.step-num {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  margin-bottom: 14px;
  border-radius: 50%;
  background: var(--pt-primary-light);
  color: var(--pt-primary-dark);
  font-size: 15px;
  font-weight: 700;
}
.step-title { margin: 0 0 6px; font-size: 16px; font-weight: 600; }
.step-desc { margin: 0; color: var(--pt-text-light); font-size: 14px; line-height: 1.65; }

/* ---- CTA ---- */
.cta-wrap { padding: 72px 20px 20px; }
.cta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 32px;
  flex-wrap: wrap;
  padding: 44px 48px;
  border-radius: 18px;
  background: linear-gradient(120deg, #2a9d8f 0%, #21867a 60%, #1b6f66 100%);
  box-shadow: 0 16px 40px rgba(33, 134, 122, 0.28);
}
.cta-title { margin: 0 0 8px; color: #fff; font-size: 24px; font-weight: 700; }
.cta-sub { margin: 0; color: rgba(255, 255, 255, 0.82); font-size: 15px; }
.cta-actions { display: flex; gap: 12px; flex-wrap: wrap; }
.cta-btn { background: #fff; border-color: #fff; color: var(--pt-primary-dark); }
.cta-btn:hover:not(:disabled) { background: #f2faf8; border-color: #f2faf8; color: var(--pt-primary-dark); }
.cta-btn-ghost { background: transparent; border-color: rgba(255, 255, 255, 0.5); color: #fff; }
.cta-btn-ghost:hover:not(:disabled) { background: rgba(255, 255, 255, 0.12); border-color: #fff; color: #fff; }

/* ---- 响应式 ---- */
@media (max-width: 900px) {
  .hero { padding: 56px 0 48px; }
  .hero-title { font-size: 34px; }
  .hero-sub { font-size: 15px; }
  .hero-stats { gap: 32px; margin-top: 40px; padding-top: 26px; }
  .stat-num { font-size: 22px; }
  .features, .steps-section { padding-top: 52px; }
  .section-h2 { font-size: 24px; }
  .cta { padding: 32px 26px; }
  .cta-title { font-size: 20px; }
}
@media (max-width: 480px) {
  .hero-title { font-size: 28px; }
  .hero-stats { gap: 20px; flex-wrap: wrap; justify-content: center; }
}
</style>
