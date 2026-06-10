<template>
  <div class="my-paintings">
    <div class="page-header">
      <h1>我的作品</h1>
      <div class="header-actions">
        <el-button type="primary" @click="goToCreateVideo" aria-label="发布新视频">
          <el-icon><VideoCamera /></el-icon>
          发布视频
        </el-button>
        <el-button type="primary" @click="goToCreate" aria-label="创建新作品">
          <el-icon><Plus /></el-icon>
          发布作品
        </el-button>
      </div>
    </div>

    <!-- 切换标签 -->
    <div class="tab-bar">
      <div
        class="tab-item"
        :class="{ active: activeTab === 'paintings' }"
        @click="activeTab = 'paintings'"
      >
        <el-icon><Picture /></el-icon>
        <span>作品 ({{ myPaintings.length }})</span>
      </div>
      <div
        class="tab-item"
        :class="{ active: activeTab === 'videos' }"
        @click="activeTab = 'videos'"
      >
        <el-icon><VideoPlay /></el-icon>
        <span>视频 ({{ myVideos.length }})</span>
      </div>
    </div>

    <!-- 作品列表 -->
    <div v-if="activeTab === 'paintings'" class="content-area">
      <PaintingList
        v-if="loading || myPaintings.length > 0"
        :paintings="myPaintings"
        :loading="loading"
      />
      <el-empty v-if="!loading && myPaintings.length === 0" description="暂无作品" />
    </div>

    <!-- 视频列表 -->
    <div v-else class="content-area">
      <div v-if="loadingVideos" class="loading-wrap">
        <el-skeleton :rows="3" animated />
      </div>
      <div v-else-if="myVideos.length === 0" class="empty-wrap">
        <el-empty description="暂无视频" />
      </div>
      <div v-else class="video-list">
        <div
          v-for="video in myVideos"
          :key="video.id"
          class="video-card"
          @click="playVideo(video)"
        >
          <div class="video-cover">
            <img v-if="video.cover_url" :src="video.cover_url" :alt="video.title" />
            <div v-else class="cover-placeholder">
              <el-icon><VideoPlay /></el-icon>
            </div>
            <div class="video-duration">{{ video.duration || '00:00' }}</div>
            <div class="video-status" :class="video.status">
              {{ statusText(video.status) }}
            </div>
          </div>
          <div class="video-info">
            <h3 class="video-title">{{ video.title }}</h3>
            <p class="video-desc">{{ video.description || '暂无描述' }}</p>
            <div class="video-meta">
              <span><el-icon><View /></el-icon> {{ video.view_count || 0 }}</span>
              <span><el-icon><Timer /></el-icon> {{ formatDate(video.created_at) }}</span>
            </div>
          </div>
          <div class="video-actions">
            <el-button type="primary" size="small" @click.stop="editVideo(video)">
              <el-icon><Edit /></el-icon>
            </el-button>
            <el-button type="danger" size="small" @click.stop="deleteVideo(video)">
              <el-icon><Delete /></el-icon>
            </el-button>
          </div>
        </div>
      </div>
    </div>

    <!-- 视频播放弹窗 -->
    <el-dialog
      v-model="videoDialogVisible"
      width="800px"
      class="video-play-dialog"
      destroy-on-close
    >
      <video
        v-if="currentVideo"
        :src="currentVideo.video_url"
        controls
        autoplay
        class="play-video"
      ></video>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { usePaintingStore } from '@/stores/painting'
import { videoApi } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'
import PaintingList from '@/components/PaintingList.vue'
import {
  Plus, VideoCamera, Picture, VideoPlay,
  View, Timer, Edit, Delete
} from '@element-plus/icons-vue'

const router = useRouter()
const paintingStore = usePaintingStore()

const activeTab = ref('paintings')
const myPaintings = computed(() => paintingStore.myPaintings)
const loading = computed(() => paintingStore.loading)

const myVideos = ref([])
const loadingVideos = ref(false)
const videoDialogVisible = ref(false)
const currentVideo = ref(null)

onMounted(() => {
  paintingStore.fetchMyPaintings()
  fetchMyVideos()
})

const fetchMyVideos = async () => {
  loadingVideos.value = true
  try {
    const res = await videoApi.getMyVideos()
    myVideos.value = res || []
  } catch (error) {
    ElMessage.error('获取我的视频失败')
  } finally {
    loadingVideos.value = false
  }
}

const goToCreate = () => {
  router.push('/create')
}

const goToCreateVideo = () => {
  router.push('/create-video')
}

const playVideo = (video) => {
  currentVideo.value = video
  videoDialogVisible.value = true
}

const editVideo = (video) => {
  router.push(`/edit-video/${video.id}`)
}

const deleteVideo = async (video) => {
  try {
    await ElMessageBox.confirm('确定要删除这个视频吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await videoApi.delete(video.id)
    ElMessage.success('视频删除成功')
    fetchMyVideos()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const statusText = (status) => {
  const map = {
    pending: '审核中',
    active: '已通过',
    banned: '已封禁'
  }
  return map[status] || status
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN')
}
</script>

<style scoped>
.my-paintings {
  padding: 20px 0;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 24px;
}

.page-header h1 {
  font-size: 28px;
  font-weight: 700;
  color: #ffffff;
}

.header-actions {
  display: flex;
  gap: 12px;
}

/* 切换标签 */
.tab-bar {
  display: flex;
  gap: 8px;
  margin-bottom: 24px;
  background: rgba(30, 40, 60, 0.6);
  border-radius: 12px;
  padding: 6px;
  border: 1px solid rgba(100, 150, 255, 0.1);
}

.tab-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  color: rgba(150, 180, 220, 0.7);
  font-size: 14px;
}

.tab-item:hover {
  background: rgba(100, 150, 255, 0.1);
  color: rgba(200, 220, 240, 0.9);
}

.tab-item.active {
  background: rgba(100, 150, 255, 0.2);
  color: #6b9eff;
  font-weight: 600;
}

/* 视频列表 */
.video-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.video-card {
  background: linear-gradient(160deg, #1a1f2e 0%, #252a3e 50%, #1a1f2e 100%);
  border-radius: 16px;
  overflow: hidden;
  border: 1px solid rgba(100, 150, 255, 0.1);
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.video-card:hover {
  transform: translateY(-4px);
  border-color: rgba(100, 150, 255, 0.2);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
}

.video-cover {
  position: relative;
  width: 100%;
  aspect-ratio: 16/9;
  overflow: hidden;
}

.video-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.cover-placeholder {
  width: 100%;
  height: 100%;
  background: rgba(30, 40, 60, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 48px;
  color: rgba(100, 150, 255, 0.3);
}

.video-duration {
  position: absolute;
  bottom: 8px;
  right: 8px;
  padding: 2px 8px;
  background: rgba(0, 0, 0, 0.8);
  border-radius: 4px;
  font-size: 12px;
  color: #00e5ff;
}

.video-status {
  position: absolute;
  top: 8px;
  left: 8px;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 600;
}

.video-status.pending {
  background: rgba(255, 193, 7, 0.2);
  color: #ffc107;
}

.video-status.active {
  background: rgba(40, 167, 69, 0.2);
  color: #28a745;
}

.video-status.banned {
  background: rgba(220, 53, 69, 0.2);
  color: #dc3545;
}

.video-info {
  padding: 12px;
}

.video-title {
  font-size: 15px;
  font-weight: 600;
  color: #ffffff;
  margin: 0 0 6px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.video-desc {
  font-size: 13px;
  color: rgba(150, 180, 220, 0.6);
  margin: 0 0 8px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.video-meta {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: rgba(150, 180, 220, 0.5);
}

.video-meta span {
  display: flex;
  align-items: center;
  gap: 4px;
}

.video-actions {
  display: flex;
  gap: 8px;
  padding: 0 12px 12px;
}

.loading-wrap,
.empty-wrap {
  padding: 40px;
}

/* 弹窗 */
:deep(.video-play-dialog .el-dialog) {
  background: #0a0a0a;
  border-radius: 12px;
}

:deep(.video-play-dialog .el-dialog__header) {
  display: none;
}

:deep(.video-play-dialog .el-dialog__body) {
  padding: 0;
}

.play-video {
  width: 100%;
  aspect-ratio: 16/9;
  border-radius: 8px;
}
</style>
