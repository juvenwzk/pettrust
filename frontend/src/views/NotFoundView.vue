<template>
  <div>
    <pt-page-head title="页面走丢了"
      sub="这个地址没有对应的页面，可能是旧链接或输错了路径。"
      :crumb="[{ label: '首页', to: '/' }, { label: '404' }]"></pt-page-head>
    <section class="section">
      <div class="container" style="max-width:760px">
        <div class="panel">
          <h2 style="margin-bottom:12px">404 · Not Found</h2>
          <p class="hint">可以回到首页，或直接查看服务项目与价格。</p>
          <div class="form-actions" style="margin-top:20px">
            <router-link class="btn btn--primary" to="/">返回首页</router-link>
            <router-link class="btn btn--line" to="/services">服务项目</router-link>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script>
export default { name: 'NotFoundView' }
</script>