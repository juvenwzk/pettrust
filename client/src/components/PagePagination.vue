<template>
  <div class="pagination" v-if="totalPages > 1 || total">
    <p class="pagination-info">共 {{ total }} {{ unit }} · 第 {{ page }} / {{ totalPages }} 页</p>

    <div class="pagination-controls">
      <button class="page-link" :disabled="page <= 1" @click="go(page - 1)">上一页</button>

      <div class="page-numbers">
        <template v-for="(p, i) in pageList">
          <span v-if="p === '...'" :key="'gap' + i" class="page-gap">…</span>
          <button
            v-else
            :key="p"
            class="page-number"
            :class="{ active: p === page }"
            :disabled="p === page"
            @click="go(p)"
          >
            {{ p }}
          </button>
        </template>
      </div>

      <button class="page-link" :disabled="page >= totalPages" @click="go(page + 1)">下一页</button>
    </div>
  </div>
</template>

<script>
/**
 * 数字分页组件（docs/03 组件清单：PagePagination）
 * 页码窗口：首页 + 末页常驻，中间保留当前页前后各 1 页，其余折叠为省略号
 */
export default {
  name: 'PagePagination',
  props: {
    page: { type: Number, default: 1 },
    totalPages: { type: Number, default: 1 },
    total: { type: Number, default: 0 },
    unit: { type: String, default: '条' },
  },
  computed: {
    pageList() {
      const { page, totalPages } = this;
      if (totalPages <= 7) {
        return Array.from({ length: totalPages }, (_, i) => i + 1);
      }
      const list = [1];
      const start = Math.max(2, page - 1);
      const end = Math.min(totalPages - 1, page + 1);
      if (start > 2) list.push('...');
      for (let i = start; i <= end; i += 1) list.push(i);
      if (end < totalPages - 1) list.push('...');
      list.push(totalPages);
      return list;
    },
  },
  methods: {
    go(p) {
      if (p < 1 || p > this.totalPages || p === this.page) return;
      this.$emit('change', p);
    },
  },
};
</script>

<style scoped>
.page-gap {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 24px;
  color: var(--pt-text-light);
  font-size: 14px;
}
</style>
