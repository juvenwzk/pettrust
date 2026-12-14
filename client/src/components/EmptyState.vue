<template>
  <div class="empty-state">
    <div class="empty-icon">{{ icon }}</div>
    <h3>{{ title }}</h3>
    <p><slot>{{ hint }}</slot></p>
  </div>
</template>

<script>
/**
 * 通用空状态组件（docs/03 组件清单）
 * 用法：<EmptyState icon="🐾" title="还没有宠物档案" hint="点击右上角添加" />
 */
export default {
  name: 'EmptyState',
  props: {
    icon: { type: String, default: '🐾' },
    title: { type: String, default: '暂无数据' },
    hint: { type: String, default: '' },
  },
};
</script>

<style scoped>
.empty-state { text-align: center; padding: 64px 20px; }
.empty-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 88px;
  height: 88px;
  margin: 0 auto 20px;
  border-radius: 50%;
  background: linear-gradient(150deg, #fff3e2, #ffe8cf);
  font-size: 40px;
  line-height: 1;
}
.empty-state h3 {
  margin: 0 0 8px;
  font-size: 18px;
  font-weight: 600;
  color: var(--pt-ink);
}
.empty-state p {
  margin: 0 auto;
  max-width: 420px;
  color: var(--pt-text-light);
  font-size: 14px;
  line-height: 1.7;
}
</style>

