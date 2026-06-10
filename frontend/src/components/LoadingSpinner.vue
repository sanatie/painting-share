
<template>
  <div class="loading-spinner">
    <el-icon class="is-loading" :size="40">
      <Loading />
    </el-icon>
    <p class="loading-text">加载中...</p>
  </div>
</template>

<script setup>
</script>

<style scoped>
.loading-spinner {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  color: #909399;
}

.loading-text {
  margin-top: 16px;
  font-size: 14px;
}
</style>
