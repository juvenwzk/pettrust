<template>
  <article class="card card--hover sitter-card" @click="$emit('open', sitter.id)">
    <!-- 封面 + 悬浮头像（借用参考站「上图下文」的卡片节奏） -->
    <div class="sitter-cover">
      <span class="cover-pattern"></span>
      <span v-if="sitter.experience_years" class="cover-status">{{ sitter.experience_years }} 年经验</span>
      <div class="sitter-avatar" :class="{ 'has-avatar': !!sitter.avatar }">
        <img v-if="sitter.avatar" :src="sitter.avatar" :alt="sitter.nickname" @error="onAvatarError" />
        <span v-else class="avatar-fallback">{{ sitter.nickname.slice(0, 1) }}</span>
      </div>
    </div>

    <div class="sitter-body">
      <div class="sitter-head">
        <h3 class="sitter-name">{{ sitter.nickname }}</h3>
        <span class="sitter-rating" v-if="sitter.avg_rating !== null">
          <span class="star">★</span>{{ sitter.avg_rating }}
        </span>
      </div>

      <p class="sitter-region">📍 {{ sitter.region || '区域未填写' }}</p>
      <p class="sitter-bio">{{ sitter.bio || '这家伙很懒，还没写简介' }}</p>

      <div class="sitter-tags">
        <span class="tag tag-success">实名认证</span>
        <span class="tag tag-primary">上门服务</span>
        <span class="tag tag-gray" v-if="sitter.review_count">{{ sitter.review_count }} 条评价</span>
      </div>

      <div class="sitter-foot">
        <p class="sitter-price">
          <template v-if="sitter.price_base">
            <span class="price">¥{{ sitter.price_base }}</span>
            <span class="price-unit">/次起</span>
            <span class="price-unit" v-if="sitter.price_per_km"> · +¥{{ sitter.price_per_km }}/km</span>
          </template>
          <span v-else class="price-unit">价格面议</span>
        </p>
        <span class="sitter-link">查看详情 →</span>
      </div>
    </div>
  </article>
</template>

<script>
/**
 * 宠托师卡片组件（docs/03 组件清单）
 * 点击整卡跳详情页；评分区 M4 起展示真实数据
 */
export default {
  name: 'SitterCard',
  props: {
    sitter: { type: Object, required: true },
  },
  methods: {
    onAvatarError(e) {
      // 头像地址失效时退回首字母占位
      e.target.style.display = 'none';
    },
  },
};
</script>

<style scoped>
.sitter-card {
  display: flex;
  flex-direction: column;
  height: 100%;
  padding: 0;
  overflow: hidden;
}

/* ---- 封面 ---- */
.sitter-cover {
  position: relative;
  height: 92px;
  background: linear-gradient(120deg, #2a9d8f 0%, #35b3a3 55%, #7fd0c4 100%);
}
.cover-pattern {
  position: absolute;
  inset: 0;
  opacity: 0.35;
  background-image: radial-gradient(circle at 18% 120%, rgba(255, 255, 255, 0.55) 0, transparent 42%),
    radial-gradient(circle at 82% -20%, rgba(255, 255, 255, 0.45) 0, transparent 46%);
}
.cover-status {
  position: absolute;
  top: 12px;
  right: 12px;
  padding: 4px 12px;
  border-radius: var(--r-pill);
  background: rgba(255, 255, 255, 0.92);
  color: var(--pt-primary-dark);
  font-size: 12px;
  font-weight: 600;
  backdrop-filter: blur(2px);
}

/* ---- 头像 ---- */
.sitter-avatar {
  position: absolute;
  left: 24px;
  bottom: -30px;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 68px;
  height: 68px;
  border-radius: 50%;
  border: 3px solid #fff;
  background: var(--pt-primary-light);
  color: var(--pt-primary-dark);
  font-size: 26px;
  font-weight: 700;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(16, 32, 48, 0.14);
}
.sitter-avatar img { width: 100%; height: 100%; object-fit: cover; }

/* ---- 正文 ---- */
.sitter-body {
  display: flex;
  flex: 1;
  flex-direction: column;
  padding: 20px 24px 22px;
}
.sitter-head {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 12px;
  margin-bottom: 4px;
}
.sitter-name {
  flex: 1;
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: var(--pt-ink);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.sitter-rating {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  color: #d98324;
  font-size: 13px;
  font-weight: 600;
  white-space: nowrap;
}
.star { font-size: 12px; }

.sitter-region {
  margin: 0 0 8px;
  color: var(--pt-text-light);
  font-size: 13px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.sitter-bio {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  margin: 0 0 14px;
  color: var(--pt-text);
  font-size: 14px;
  line-height: 1.6;
  min-height: 44px;
}

.sitter-tags { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 16px; }

.sitter-foot {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
  margin-top: auto;
  padding-top: 14px;
  border-top: 1px dashed var(--pt-border);
}
.sitter-price { margin: 0; display: flex; align-items: baseline; gap: 2px; flex-wrap: wrap; }
.sitter-price .price { font-size: 20px; }
.sitter-link { color: var(--pt-text-light); font-size: 12px; transition: color 0.2s ease; }
.sitter-card:hover .sitter-link { color: var(--pt-primary); }

@media (max-width: 767px) {
  .sitter-body { padding: 16px; }
  .sitter-name { font-size: 16px; }
  .sitter-bio { font-size: 13px; min-height: 40px; }
  .sitter-price .price { font-size: 18px; }
}
</style>
