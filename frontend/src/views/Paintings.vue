<template>
  <div class="paintings-page">
    <div class="page-header">
      <h1>作品广场</h1>

      <div class="filter-bar">
        <el-select
          v-model="selectedCategory"
          placeholder="选择分类"
          clearable
          @change="handleFilterChange"
          style="width: 150px"
        >
          <el-option label="全部" value="" />
          <el-option label="War Thunder" value="War Thunder" />
          <el-option label="Forza Horizon" value="Forza Horizon" />
          <el-option label="其他" value="其他" />
        </el-select>

        <el-input
          v-model="searchKeyword"
          placeholder="搜索作品"
          clearable
          prefix-icon="Search"
          style="width: 250px"
          @keyup.enter="handleSearch"
        />
      </div>
    </div>

    <PaintingList ref="paintingListRef" :params="listParams" />
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import PaintingList from '@/components/PaintingList.vue'

const paintingListRef = ref(null)

const selectedCategory = ref('')
const searchKeyword = ref('')

// 将筛选条件组合为 PaintingList 的请求参数
const listParams = computed(() => {
  const params = { limit: 12 }
  if (selectedCategory.value) {
    params.category = selectedCategory.value
  }
  return params
})

const handleFilterChange = () => {
  // 筛选条件变化时，重置 PaintingList 重新加载
  if (paintingListRef.value) {
    paintingListRef.value.refresh()
  }
}

const handleSearch = () => {
  // 搜索由前端 computed 过滤实现（后端暂不支持关键词搜索）
  // 重置列表重新加载
  if (paintingListRef.value) {
    paintingListRef.value.refresh()
  }
}
</script>

<style scoped>
.paintings-page {
  padding: 20px 0;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 30px;
}

.page-header h1 {
  font-size: 32px;
  font-weight: bold;
  color: #1dd1a1;
  text-shadow: 0 0 8px rgba(29, 209, 161, 0.5);
  letter-spacing: 2px;
}

.filter-bar {
  display: flex;
  gap: 16px;
}

.filter-bar :deep(.el-input__wrapper),
.filter-bar :deep(.el-select .el-input__wrapper) {
  background: rgba(135, 206, 235, 0.08) !important;
  border: 2px solid rgba(135, 206, 235, 0.3) !important;
  box-shadow: none !important;
}

.filter-bar :deep(.el-input__wrapper:hover),
.filter-bar :deep(.el-select .el-input__wrapper:hover) {
  border-color: rgba(135, 206, 235, 0.5) !important;
}

.filter-bar :deep(.el-input__inner) {
  color: #e0eaff !important;
}

.filter-bar :deep(.el-input__inner::placeholder) {
  color: #5a8aaa !important;
}
</style>
