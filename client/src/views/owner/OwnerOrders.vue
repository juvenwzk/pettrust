<template>
  <div class="page">
    <div class="container">
      <div class="list-head">
        <div>
          <h1 class="page-title">我的订单</h1>
          <p class="page-sub">订单全流程留痕：下单 → 接单 → 打卡 → 评价</p>
        </div>
        <router-link class="btn btn-primary" to="/sitters">＋ 发起预约</router-link>
      </div>

      <div class="card filter-bar" v-if="!loading && total">
        <div class="filter-row">
          <span class="filter-label">订单状态</span>
          <button
            v-for="s in statusTabs"
            :key="s.key"
            class="filter-btn"
            :class="{ active: status === s.key }"
            @click="switchStatus(s.key)"
          >
            {{ s.label }}
          </button>
        </div>
      </div>

      <div class="alert alert-danger" v-if="loadError">{{ loadError }}</div>
      <div v-if="loading" class="list-loading">加载中…</div>

      <template v-else>
        <div v-if="list.length" class="grid grid-wide">
          <OrderCard v-for="o in list" :key="o.id" :order="o" role="owner" @open="goDetail" />
        </div>
        <div v-else class="card">
          <EmptyState icon="📦" title="暂无订单" hint="从「找宠托师」发起第一次预约，体验全流程留痕服务" />
        </div>

        <PagePagination
          :page="pagination.page"
          :total-pages="pagination.totalPages"
          :total="pagination.total"
          unit="单"
          @change="load"
        />
      </template>
    </div>
  </div>
</template>

<script>
import api from '../../api';
import OrderCard from '../../components/OrderCard.vue';
import EmptyState from '../../components/EmptyState.vue';
import PagePagination from '../../components/PagePagination.vue';

export default {
  name: 'OwnerOrders',
  components: { OrderCard, EmptyState, PagePagination },
  data() {
    return {
      list: [],
      pagination: { page: 1, totalPages: 1, total: 0 },
      status: '',
      loading: true,
      loadError: '',
      statusTabs: [
        { key: '', label: '全部' },
        { key: 'pending', label: '待接单' },
        { key: 'accepted', label: '已接单' },
        { key: 'servicing', label: '服务中' },
        { key: 'pending_review', label: '待评价' },
        { key: 'completed', label: '已完结' },
        { key: 'canceled', label: '已取消' },
      ],
    };
  },
  computed: {
    total() {
      return this.pagination.total;
    },
  },
  mounted() {
    this.load(1);
  },
  methods: {
    async load(page) {
      this.loading = true;
      this.loadError = '';
      try {
        const data = await api.get('/orders', { params: { status: this.status || undefined, page, pageSize: 6 } });
        this.list = data.list;
        this.pagination = data.pagination;
      } catch (e) {
        this.loadError = e.message || '订单加载失败';
      } finally {
        this.loading = false;
      }
    },
    switchStatus(key) {
      this.status = key;
      this.load(1);
    },
    goDetail(o) {
      this.$router.push(`/orders/${o.id}`);
    },
  },
};
</script>
