
<template>
  <div class="painting-list">
    <div v-if="loading" class="loading-container">
      <LoadingSpinner />
    </div>

    <div v-else-if="displayPaintings.length === 0" class="empty-state">
      <el-empty description="暂无作品" />
    </div>

    <div v-else class="painting-grid">
      <PaintingCard
        v-for="painting in displayPaintings"
        :key="painting.id"
        :painting="painting"
      />
    </div>

    <div v-if="hasMore && !loading" class="load-more">
      <el-button type="primary" @click="handleLoadMore" :loading="loadingMore">
        加载更多
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import PaintingCard from './PaintingCard.vue'
import LoadingSpinner from './LoadingSpinner.vue'
import { paintingApi } from '@/api'

const props = defineProps({
  // 外部传入的作品数据（传入此 prop 时，组件不再自行加载，由父组件控制数据）
  paintings: {
    type: Array,
    default: null
  },
  // 外部传入的加载状态
  loading: {
    type: Boolean,
    default: false
  },
  // 自动加载模式下的请求参数
  params: {
    type: Object,
    default: () => ({})
  }
})

const emit = defineEmits(['load'])

// 内部维护的作品列表（仅在自动加载模式下使用）
const internalPaintings = ref([])
const internalLoading = ref(false)
const loadingMore = ref(false)
const currentPage = ref(1)
const pageSize = ref(12)
const hasMore = ref(true)

// 是否为自动加载模式（没有外部传入 paintings 时）
const isAutoMode = computed(() => props.paintings === null)

// 实际展示的数据
const displayPaintings = computed(() => {
  return isAutoMode.value ? internalPaintings.value : props.paintings
})

// 实际的加载状态
const isLoading = computed(() => {
  return isAutoMode.value ? internalLoading.value : props.loading
})

async function loadPaintings(isLoadMore = false) {
  if (!isAutoMode.value) return

  if (isLoadMore) {
    loadingMore.value = true
  } else {
    internalLoading.value = true
  }

  try {
    const params = {
      ...props.params,
      skip: (currentPage.value - 1) * pageSize.value,
      limit: pageSize.value
    }

    const res = await paintingApi.getList(params)

    if (Array.isArray(res)) {
      if (isLoadMore) {
        internalPaintings.value = [...internalPaintings.value, ...res]
      } else {
        internalPaintings.value = res
      }

      hasMore.value = res.length >= pageSize.value
      currentPage.value++
    } else {
      hasMore.value = false
    }

    emit('load', internalPaintings.value)
  } catch (error) {
    console.error('加载作品失败:', error)
  } finally {
    internalLoading.value = false
    loadingMore.value = false
  }
}

function handleLoadMore() {
  loadPaintings(true)
}

function refresh() {
  currentPage.value = 1
  internalPaintings.value = []
  hasMore.value = true
  loadPaintings()
}

onMounted(() => {
  if (isAutoMode.value) {
    loadPaintings()
  }
})

defineExpose({
  refresh
})
</script>

<style scoped>
.painting-list {
  min-height: 400px;
}

.loading-container {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 60px 0;
}

.empty-state {
  padding: 60px 0;
}

.painting-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 24px;
  padding: 20px 0;
}

.load-more {
  display: flex;
  justify-content: center;
  padding: 30px 0;
}
</style>
