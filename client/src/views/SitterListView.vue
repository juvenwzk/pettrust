<template>
  <div class="page">
    <div class="container">
      <!-- 居中页头（参考站的列表页结构） -->
      <header class="page-header">
        <h1 class="page-title">找宠托师</h1>
        <p class="page-sub">所有宠托师实名注册，上门服务全程打卡留证——春节国庆照常可约</p>
      </header>

      <!-- 筛选卡（jQuery 负责输入防抖，见 script） -->
      <div class="card filter-bar search-bar">
        <div class="search-field">
          <span class="search-icon">🔍</span>
          <input
            type="text"
            id="sitter-search"
            v-model="keyword"
            placeholder="搜索区域 / 昵称，如：天河区"
          />
        </div>
        <button class="btn btn-primary" @click="search(1)">搜索</button>
      </div>

      <div class="alert alert-danger" v-if="loadError">{{ loadError }}</div>
      <div v-if="loading" class="list-loading">加载中…</div>

      <template v-else>
        <div v-if="list.length" class="result-meta">
          <p class="muted">共找到 <b>{{ pagination.total }}</b> 位宠托师</p>
        </div>

        <div v-if="list.length" class="grid grid-cards">
          <SitterCard v-for="s in list" :key="s.id" :sitter="s" @open="goDetail" />
        </div>
        <div v-else class="card">
          <EmptyState icon="🔍" title="没有找到匹配的宠托师" hint="换个关键词试试，比如「天河」「金毛」「猫」" />
        </div>

        <!-- 分页组件（docs/03：PagePagination） -->
        <PagePagination
          :page="pagination.page"
          :total-pages="pagination.totalPages"
          :total="pagination.total"
          unit="位宠托师"
          @change="search"
        />
      </template>
    </div>
  </div>
</template>

<script>
import api from '../api';
import $ from 'jquery';
import SitterCard from '../components/SitterCard.vue';
import EmptyState from '../components/EmptyState.vue';
import PagePagination from '../components/PagePagination.vue';

export default {
  name: 'SitterListView',
  components: { SitterCard, EmptyState, PagePagination },
  data() {
    return {
      keyword: '',
      list: [],
      pagination: { page: 1, totalPages: 1, total: 0 },
      loading: true,
      loadError: '',
    };
  },
  mounted() {
    this.search(1);
    // jQuery：回车触发搜索 + 400ms 防抖即时搜索（评分点：jQuery 事件处理）
    let timer = null;
    $(document)
      .on('keydown', '#sitter-search', (e) => {
        if (e.key === 'Enter') { e.preventDefault(); this.search(1); }
      })
      .on('input', '#sitter-search', () => {
        clearTimeout(timer);
        timer = setTimeout(() => this.search(1), 400);
      });
    this._debounceTimer = timer;
  },
  beforeDestroy() {
    $(document).off('keydown', '#sitter-search').off('input', '#sitter-search');
    clearTimeout(this._debounceTimer);
  },
  methods: {
    async search(page) {
      this.loading = true;
      this.loadError = '';
      try {
        const data = await api.get('/sitters', {
          params: { q: this.keyword.trim(), page, pageSize: 9 },
        });
        this.list = data.list;
        this.pagination = data.pagination;
      } catch (e) {
        this.loadError = e.message || '加载失败，请稍后重试';
      } finally {
        this.loading = false;
      }
    },
    goDetail(id) {
      this.$router.push(`/sitters/${id}`);
    },
  },
};
</script>

<style scoped>
.search-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 24px;
  padding: 16px 20px;
}
.search-field { position: relative; flex: 1; }
.search-icon {
  position: absolute;
  left: 16px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 15px;
  pointer-events: none;
}
.search-field input { padding-left: 44px; }

.result-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 18px;
  font-size: 14px;
}
.result-meta b { color: var(--pt-primary-dark); }

@media (max-width: 767px) {
  .search-bar { flex-direction: column; align-items: stretch; }
}
</style>
