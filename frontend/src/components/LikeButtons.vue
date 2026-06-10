<template>
  <div class="like-buttons">
    <el-button
      :type="likedType === 'awesome' ? 'danger' : ''"
      :class="{ 'liked': likedType === 'awesome' }"
      @click="handleAwesome"
      :disabled="!!likedType"
      size="large"
    >
      <el-icon :size="20"><StarFilled /></el-icon>
      <span class="button-text">夯爆了</span>
      <span class="count">{{ stats.awesome_count }}</span>
    </el-button>

    <el-button
      :type="likedType === 'normal' ? 'primary' : ''"
      :class="{ 'liked': likedType === 'normal' }"
      @click="handleNormal"
      :disabled="!!likedType"
      size="large"
    >
      <el-icon :size="20"><Star /></el-icon>
      <span class="button-text">一般啊</span>
      <span class="count">{{ stats.normal_count }}</span>
    </el-button>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { usePaintingStore } from '@/stores/painting'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import { StarFilled, Star } from '@element-plus/icons-vue'

const props = defineProps({
  paintingId: {
    type: Number,
    required: true
  }
})

const paintingStore = usePaintingStore()
const userStore = useUserStore()

const stats = ref({
  awesome_count: 0,
  normal_count: 0,
  total_count: 0
})
const likedType = ref(null)

onMounted(async () => {
  await fetchStats()
  await checkUserLiked()
})

const fetchStats = async () => {
  stats.value = await paintingStore.fetchLikeStats(props.paintingId)
}

const checkUserLiked = async () => {
  if (!userStore.isAuthenticated) return

  try {
    const res = await paintingStore.checkUserLiked(props.paintingId)
    if (res && res.liked) {
      likedType.value = res.like_type
    }
  } catch (error) {
    console.error('检查点赞状态失败:', error)
  }
}

const handleAwesome = async () => {
  if (!userStore.isAuthenticated) {
    ElMessage.warning('请先登录')
    return
  }

  const result = await paintingStore.toggleLike(props.paintingId, 'awesome')
  if (result.success) {
    likedType.value = 'awesome'
    await fetchStats()
  }
}

const handleNormal = async () => {
  if (!userStore.isAuthenticated) {
    ElMessage.warning('请先登录')
    return
  }

  const result = await paintingStore.toggleLike(props.paintingId, 'normal')
  if (result.success) {
    likedType.value = 'normal'
    await fetchStats()
  }
}
</script>

<style scoped>
.like-buttons {
  display: flex;
  gap: 12px;
  margin: 20px 0;
}

.like-buttons .el-button {
  flex: 1;
  height: 48px;
  font-family: var(--font-pixel);
  font-size: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  border-radius: 4px !important;
  border: 2px solid rgba(100, 180, 255, 0.2) !important;
  background: rgba(15, 30, 60, 0.6) !important;
  color: #7ab8e0 !important;
  box-shadow:
    0 3px 0 rgba(0, 40, 80, 0.4),
    0 4px 8px rgba(0, 0, 0, 0.2);
  transition: all 0.15s;
  letter-spacing: 1px;
  image-rendering: pixelated;
}

.like-buttons .el-button:hover:not(:disabled) {
  border-color: rgba(100, 200, 255, 0.35) !important;
  background: rgba(20, 45, 80, 0.7) !important;
  color: #a0d4ff !important;
  transform: translateY(-1px);
  box-shadow:
    0 4px 0 rgba(0, 40, 80, 0.4),
    0 6px 12px rgba(0, 0, 0, 0.25);
}

.like-buttons .el-button:active:not(:disabled) {
  transform: translateY(2px);
  box-shadow:
    0 1px 0 rgba(0, 40, 80, 0.4),
    0 2px 4px rgba(0, 0, 0, 0.2);
}

.like-buttons .el-button .button-text {
  font-weight: 600;
}

.like-buttons .el-button .count {
  background: rgba(100, 180, 255, 0.1);
  padding: 2px 8px;
  border-radius: 2px;
  font-size: 13px;
  min-width: 30px;
  text-align: center;
  border: 1px solid rgba(100, 180, 255, 0.15);
}

.like-buttons .el-button:not(.liked) .count {
  background: rgba(100, 180, 255, 0.06);
  border-color: rgba(100, 180, 255, 0.1);
}

/* 夯爆了 - 选中态（淡蓝偏亮） */
.like-buttons .el-button.liked[type='danger'] {
  background: linear-gradient(135deg, rgba(60, 140, 220, 0.5) 0%, rgba(40, 100, 180, 0.5) 100%) !important;
  border-color: rgba(100, 190, 255, 0.5) !important;
  color: #c8eaff !important;
  box-shadow:
    0 3px 0 rgba(30, 80, 140, 0.5),
    0 4px 12px rgba(60, 140, 220, 0.2);
  text-shadow: 0 0 6px rgba(100, 190, 255, 0.3);
}

/* 一般啊 - 选中态（淡蓝偏暗） */
.like-buttons .el-button.liked[type='primary'] {
  background: linear-gradient(135deg, rgba(50, 120, 200, 0.45) 0%, rgba(35, 85, 160, 0.45) 100%) !important;
  border-color: rgba(80, 160, 230, 0.45) !important;
  color: #b0d8f0 !important;
  box-shadow:
    0 3px 0 rgba(25, 65, 120, 0.5),
    0 4px 12px rgba(50, 120, 200, 0.2);
  text-shadow: 0 0 6px rgba(80, 160, 230, 0.3);
}

.like-buttons .el-button.liked {
  transform: scale(1.02);
}

.like-buttons .el-button:disabled {
  opacity: 0.45;
  cursor: not-allowed;
  filter: saturate(0.5);
}

/* 图标像素化 */
.like-buttons .el-button :deep(.el-icon) {
  filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.3));
}
</style>
