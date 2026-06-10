<template>
  <div class="videos-page">
    <div class="page-header">
      <h1>展示视频</h1>
      <div class="header-tabs">
        <span
          v-for="tab in tabs"
          :key="tab.key"
          class="tab-item"
          :class="{ active: currentTab === tab.key }"
          @click="currentTab = tab.key"
        >
          {{ tab.label }}
        </span>
      </div>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading-state">
      <el-icon class="loading-icon"><Loading /></el-icon>
      <p>加载中...</p>
    </div>

    <!-- 空状态 -->
    <div v-else-if="videos.length === 0" class="empty-state">
      <el-icon :size="48"><VideoCamera /></el-icon>
      <p>暂无视频内容</p>
      <span>去发布第一个视频吧！</span>
    </div>

    <!-- 主视频区域 -->
    <div v-else class="featured-video" @click="playVideo(featuredVideo)">
      <div class="video-cover">
        <img :src="featuredVideo.cover" :alt="featuredVideo.title" />

        <!-- 收藏按钮 -->
        <button class="featured-fav-btn" :class="{ favorited: featuredFav }" @click.stop="toggleFeaturedFav" :title="featuredFav ? '取消收藏' : '收藏'">
          <svg viewBox="0 0 24 24" class="fav-icon" v-if="featuredFav">
            <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" fill="currentColor"/>
          </svg>
          <svg viewBox="0 0 24 24" class="fav-icon" v-else>
            <path d="M16.5 3c-1.74 0-3.41.81-4.5 2.09C10.91 3.81 9.24 3 7.5 3 4.42 3 2 5.42 2 8.5c0 3.78 3.4 6.86 8.55 11.54L12 21.35l1.45-1.32C18.6 15.36 22 12.28 22 8.5 22 5.42 19.58 3 16.5 3zm-4.4 15.55l-.1.1-.1-.1C7.14 14.24 4 11.39 4 8.5 4 6.5 5.5 5 7.5 5c1.54 0 3.04.99 3.57 2.36h1.87C13.46 5.99 14.96 5 16.5 5c2 0 3.5 1.5 3.5 3.5 0 2.89-3.14 5.74-7.9 10.05z" fill="currentColor"/>
          </svg>
        </button>

        <div class="video-overlay">
          <div class="play-btn-large">
            <svg viewBox="0 0 24 24" fill="currentColor">
              <path d="M8 5v14l11-7z"/>
            </svg>
          </div>
          <div class="video-duration">{{ featuredVideo.duration }}</div>
        </div>
        <div class="video-stats-overlay">
          <span class="stat-item">
            <el-icon><View /></el-icon>
            {{ formatNumber(featuredVideo.views) }}
          </span>
          <span class="stat-item">
            <el-icon><ChatDotRound /></el-icon>
            {{ featuredVideo.danmakuCount }}
          </span>
        </div>
      </div>
      <div class="video-info">
        <h2 class="video-title">{{ featuredVideo.title }}</h2>
        <div class="video-meta">
          <span class="author">
            <span class="avatar-wrap">
              <img v-if="featuredVideo.authorAvatar" :src="featuredVideo.authorAvatar" class="author-avatar" />
              <span v-else class="avatar-fallback">{{ featuredVideo.author?.charAt(0) }}</span>
            </span>
            <span class="author-name">{{ featuredVideo.author }}</span>
          </span>
          <span class="time">{{ featuredVideo.time }}</span>
          <span class="category-tag">{{ featuredVideo.category }}</span>
        </div>
        <p class="video-desc">{{ featuredVideo.description }}</p>
      </div>
    </div>

    <!-- 视频网格 -->
    <div v-if="!loading && videos.length > 0" class="video-grid">
      <div
        v-for="video in gridVideos"
        :key="video.id"
        class="grid-item"
        @click="playVideo(video)"
      >
        <div class="item-cover">
          <img :src="video.cover" :alt="video.title" />
          <div class="item-duration">{{ video.duration }}</div>

          <!-- 收藏按钮 -->
          <button class="video-fav-btn" :class="{ favorited: favStatus[video.id] }" @click.stop="toggleVideoFav(video)" :title="favStatus[video.id] ? '取消收藏' : '收藏'">
            <svg viewBox="0 0 24 24" class="fav-icon" v-if="favStatus[video.id]">
              <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" fill="currentColor"/>
            </svg>
            <svg viewBox="0 0 24 24" class="fav-icon" v-else>
              <path d="M16.5 3c-1.74 0-3.41.81-4.5 2.09C10.91 3.81 9.24 3 7.5 3 4.42 3 2 5.42 2 8.5c0 3.78 3.4 6.86 8.55 11.54L12 21.35l1.45-1.32C18.6 15.36 22 12.28 22 8.5 22 5.42 19.58 3 16.5 3zm-4.4 15.55l-.1.1-.1-.1C7.14 14.24 4 11.39 4 8.5 4 6.5 5.5 5 7.5 5c1.54 0 3.04.99 3.57 2.36h1.87C13.46 5.99 14.96 5 16.5 5c2 0 3.5 1.5 3.5 3.5 0 2.89-3.14 5.74-7.9 10.05z" fill="currentColor"/>
            </svg>
          </button>

          <div class="item-overlay">
            <div class="play-btn-small">
              <svg viewBox="0 0 24 24" fill="currentColor">
                <path d="M8 5v14l11-7z"/>
              </svg>
            </div>
          </div>
        </div>

        <div class="item-info">
          <h4 class="item-title">{{ video.title }}</h4>
          <div class="item-meta">
            <span class="item-author">
              <span class="avatar-wrap avatar-wrap-sm">
                <img v-if="video.authorAvatar" :src="video.authorAvatar" class="item-avatar" />
                <span v-else class="avatar-fallback avatar-fallback-sm">{{ video.author?.charAt(0) }}</span>
              </span>
              {{ video.author }}
            </span>
            <span class="item-views">
              <el-icon><View /></el-icon>
              {{ formatNumber(video.views) }}
            </span>
          </div>
        </div>
      </div>
    </div>

    <!-- 视频播放弹窗 - Switch游戏机风格 -->
    <el-dialog
      v-model="dialogVisible"
      width="1280px"
      :show-close="true"
      class="video-dialog switch-dialog"
      destroy-on-close
      @close="onDialogClose"
    >
      <template #header>
        <span class="dialog-title">{{ currentVideo?.title }}</span>
      </template>

      <!-- Switch 游戏机整体外壳 -->
      <div class="switch-device">
        <!-- 顶部状态栏 -->
        <div class="switch-top-bar">
          <div class="power-led"></div>
          <div class="device-logo">SWITCH</div>
          <div class="volume-btn"></div>
        </div>

        <!-- 主机身 -->
        <div class="switch-body">
          <!-- 左侧手柄 -->
          <div class="joycon joycon-left">
            <div class="joycon-btn minus">-</div>
            <div class="analog-stick"></div>
            <div class="dpad">
              <div class="dpad-btn up"></div>
              <div class="dpad-btn left"></div>
              <div class="dpad-btn right"></div>
              <div class="dpad-btn down"></div>
            </div>
            <div class="capture-btn"></div>
            <div class="joycon-label">L</div>
          </div>

          <!-- 中间屏幕区域 -->
          <div class="switch-screen-area">
            <!-- 屏幕 -->
            <div class="screen-bezel">
              <div class="video-player" ref="playerContainerRef">
                <video
                  v-if="currentVideo"
                  ref="videoRef"
                  :src="currentVideo.url"
                  controls
                  autoplay
                  class="player-video"
                  @timeupdate="onTimeUpdate"
                ></video>
                <div class="danmaku-layer" ref="danmakuLayerRef"></div>
              </div>
            </div>

            <!-- 屏幕下方信息面板 -->
            <div class="screen-info-panel">
              <div class="info-row">
                <div class="info-avatar">
                  <img v-if="currentVideo?.authorAvatar" :src="currentVideo.authorAvatar" />
                  <span v-else>{{ currentVideo?.author?.charAt(0) }}</span>
                </div>
                <div class="info-text">
                  <div class="info-author">{{ currentVideo?.author }}</div>
                  <div class="info-desc">{{ currentVideo?.description }}</div>
                </div>
              </div>
              <div class="info-stats">
                <span class="stat"><el-icon><View /></el-icon> {{ formatNumber(currentVideo?.views || 0) }}</span>
                <span class="stat"><el-icon><ChatDotRound /></el-icon> {{ allDanmaku.length }}</span>
              </div>
            </div>

            <!-- 屏幕下方弹幕发送 -->
            <div class="screen-danmaku-bar">
              <div class="danmaku-input-wrap">
                <input
                  v-model="danmakuInput"
                  placeholder="发送弹幕..."
                  maxlength="100"
                  class="game-input"
                  @keyup.enter="sendDanmaku"
                />
              </div>
              <div class="danmaku-colors">
                <span
                  v-for="c in danmakuColors"
                  :key="c"
                  class="color-dot"
                  :class="{ active: selectedColor === c }"
                  :style="{ background: c }"
                  @click="selectedColor = c"
                />
              </div>
              <button class="game-btn send-btn" @click="sendDanmaku">A</button>
            </div>
          </div>

          <!-- 右侧手柄 -->
          <div class="joycon joycon-right">
            <div class="joycon-btn plus">+</div>
            <div class="action-btns">
              <div class="action-btn x-btn">X</div>
              <div class="action-btn a-btn">A</div>
              <div class="action-btn b-btn">B</div>
              <div class="action-btn y-btn">Y</div>
            </div>
            <div class="analog-stick"></div>
            <div class="home-btn"></div>
            <div class="joycon-label">R</div>
          </div>
        </div>

        <!-- 底部 -->
        <div class="switch-bottom">
          <div class="speaker-grill">
            <span></span><span></span><span></span><span></span><span></span>
            <span></span><span></span><span></span><span></span><span></span>
          </div>
          <div class="usb-c">USB-C</div>
          <div class="speaker-grill">
            <span></span><span></span><span></span><span></span><span></span>
            <span></span><span></span><span></span><span></span><span></span>
          </div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch, onUnmounted, nextTick } from 'vue'
import { View, ChatDotRound, Star, Loading, VideoCamera } from '@element-plus/icons-vue'
import { videoApi } from '@/api'
import { favoriteApi } from '@/api'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import axios from 'axios'

const userStore = useUserStore()
const API_BASE = ''

const tabs = [
  { key: 'all', label: '全部' },
  { key: '教程', label: '教程' },
  { key: '展示', label: '展示' },
  { key: '评测', label: '评测' }
]

const currentTab = ref('all')
const dialogVisible = ref(false)
const currentVideo = ref(null)
const videoRef = ref(null)
const playerContainerRef = ref(null)
const danmakuLayerRef = ref(null)
const videos = ref([])
const loading = ref(false)

// 弹幕相关
const danmakuInput = ref('')
const selectedColor = ref('#FFFFFF')
const allDanmaku = ref([])
const visibleDanmaku = ref([])
const currentTime = ref(0)
let danmakuAnimFrame = null
const danmakuColors = ['#FFFFFF', '#FF0000', '#FFD700', '#00FF00', '#00BFFF', '#FF69B4', '#FFA500', '#87CEEB']

// 加载视频列表
async function loadVideos() {
  loading.value = true
  try {
    const params = {}
    if (currentTab.value !== 'all') {
      params.category = currentTab.value
    }
    const res = await videoApi.getList(params)
    videos.value = res || []
  } catch (error) {
    console.error('加载视频失败:', error)
    ElMessage.error('加载视频列表失败')
  } finally {
    loading.value = false
    // 加载后检查收藏状态
    checkFeaturedFav()
  }
}

onMounted(() => {
  loadVideos()
})

// ===== 视频收藏功能 =====
const favStatus = ref({})
const featuredFav = ref(false)

async function checkFeaturedFav() {
  if (!userStore.isAuthenticated || !featuredVideo.value?.id) return
  try {
    const res = await favoriteApi.check('video', featuredVideo.value.id)
    featuredFav.value = res.favorited
  } catch {}
}

async function checkVideoFav(videoId) {
  if (!userStore.isAuthenticated) return
  try {
    const res = await favoriteApi.check('video', videoId)
    favStatus.value[videoId] = res.favorited
  } catch {}
}

async function toggleVideoFav(video) {
  if (!userStore.isAuthenticated) {
    ElMessage.warning('请先登录')
    return
  }
  const vid = video.id
  try {
    if (favStatus.value[vid]) {
      await favoriteApi.remove('video', vid)
      favStatus.value[vid] = false
      ElMessage.success('已取消收藏')
    } else {
      await favoriteApi.add('video', vid)
      favStatus.value[vid] = true
      ElMessage.success('收藏成功')
    }
  } catch (e) {
    const msg = e?.response?.data?.detail
    if (msg === '已收藏' || msg === '未收藏') {
      favStatus.value[vid] = !favStatus.value[vid]
    }
    ElMessage.error(msg || '操作失败')
  }
}

async function toggleFeaturedFav() {
  if (!userStore.isAuthenticated || !featuredVideo.value?.id) return
  const vid = featuredVideo.value.id
  try {
    if (featuredFav.value) {
      await favoriteApi.remove('video', vid)
      featuredFav.value = false
      ElMessage.success('已取消收藏')
    } else {
      await favoriteApi.add('video', vid)
      featuredFav.value = true
      ElMessage.success('收藏成功')
    }
  } catch (e) {
    const msg = e?.response?.data?.detail
    if (msg === '已收藏' || msg === '未收藏') {
      featuredFav.value = !featuredFav.value
    }
    ElMessage.error(msg || '操作失败')
  }
}

// 加载视频后检查收藏状态
watch(videos, (newVids) => {
  if (userStore.isAuthenticated) {
    newVids.forEach(v => {
      favStatus.value[v.id] = false
      checkVideoFav(v.id)
    })
  }
})

watch(currentTab, () => {
  loadVideos()
})

const featuredVideo = computed(() => {
  const list = videos.value
  if (list.length === 0) return null
  return {
    id: list[0].id,
    title: list[0].title,
    cover: list[0].cover_url || '',
    url: list[0].video_url || '',
    duration: list[0].duration || '',
    views: list[0].view_count || 0,
    danmakuCount: list[0].danmaku_count || 0,
    likes: 0,
    author: list[0].owner?.username || '未知用户',
    authorAvatar: list[0].owner?.avatar_url || '',
    time: formatTime(list[0].created_at),
    description: list[0].description || '',
    category: list[0].category || '其他'
  }
})

const gridVideos = computed(() => {
  const list = videos.value
  return list.slice(1).map(v => ({
    id: v.id,
    title: v.title,
    cover: v.cover_url || '',
    url: v.video_url || '',
    duration: v.duration || '',
    views: v.view_count || 0,
    danmakuCount: v.danmaku_count || 0,
    likes: 0,
    author: v.owner?.username || '未知用户',
    authorAvatar: v.owner?.avatar_url || '',
    time: formatTime(v.created_at),
    description: v.description || '',
    category: v.category || '其他'
  }))
})

function formatTime(timeStr) {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  const now = new Date()
  const diff = now - date
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  if (days === 0) return '今天'
  if (days === 1) return '昨天'
  if (days < 7) return `${days}天前`
  if (days < 30) return `${Math.floor(days / 7)}周前`
  return `${Math.floor(days / 30)}月前`
}

function formatNumber(num) {
  if (num >= 10000) {
    return (num / 10000).toFixed(1) + '万'
  }
  return num.toString()
}

// 弹幕功能
async function loadDanmaku(videoId) {
  try {
    const res = await axios.get(`${API_BASE}/api/danmaku/video/${videoId}`)
    allDanmaku.value = res.data || []
  } catch (e) {
    allDanmaku.value = []
  }
}

function onTimeUpdate() {
  if (!videoRef.value) return
  currentTime.value = videoRef.value.currentTime
}

// 存储正在显示的弹幕DOM元素
const activeDanmakuEls = new Map()

function startDanmakuAnimation() {
  const layer = danmakuLayerRef.value
  if (!layer) return
  const layerWidth = layer.offsetWidth || 900

  // 分配弹幕轨道
  const trackHeight = 56
  const trackCount = Math.max(1, Math.floor((layer.offsetHeight - 16) / trackHeight))
  const trackLastX = new Array(trackCount).fill(Infinity)

  // 使用独立的时间戳控制动画
  let lastTimestamp = performance.now()
  // 记录已显示的弹幕ID，避免重复
  const shownIds = new Set()

  function update(timestamp) {
    const deltaTime = timestamp - lastTimestamp
    lastTimestamp = timestamp
    const speed = 2.5 * (deltaTime / 16.67)

    const time = currentTime.value

    // 1. 更新已显示弹幕位置
    activeDanmakuEls.forEach((el, id) => {
      const posX = parseFloat(el.dataset.posX) - speed
      el.dataset.posX = posX
      el.style.transform = 'translateX(' + posX + 'px)'

      // 当弹幕完全移出左边界时移除
      if (posX < -parseFloat(el.dataset.width) - 20) {
        el.remove()
        activeDanmakuEls.delete(id)
        shownIds.delete(id)
      }
    })

    // 2. 找出当前应该显示的新弹幕
    for (const d of allDanmaku.value) {
      // 避免重复显示
      if (shownIds.has(d.id)) continue

      // 弹幕在视频当前时间点前后0.5秒内出现
      if (d.time_position >= time - 0.5 && d.time_position <= time + 0.5) {
        // 分配轨道
        let bestTrack = 0
        let minRightEdge = Infinity
        for (let t = 0; t < trackCount; t++) {
          if (trackLastX[t] < minRightEdge) {
            minRightEdge = trackLastX[t]
            bestTrack = t
          }
        }

        // 创建弹幕DOM元素
        const el = document.createElement('div')
        el.className = 'danmaku-item'
        el.textContent = d.content
        el.style.color = d.color || '#FFFFFF'
        el.style.top = (bestTrack * trackHeight + 8) + 'px'

        const width = d.content.length * 32 + 40
        const startX = layerWidth + 10
        el.dataset.posX = startX
        el.dataset.width = width
        el.style.transform = 'translateX(' + startX + 'px)'

        layer.appendChild(el)
        activeDanmakuEls.set(d.id, el)
        shownIds.add(d.id)

        trackLastX[bestTrack] = startX + width
      }
    }

    // 更新轨道位置记录
    for (let t = 0; t < trackCount; t++) {
      trackLastX[t] = Infinity
    }
    activeDanmakuEls.forEach((el) => {
      const track = Math.floor((parseFloat(el.style.top) - 8) / trackHeight)
      const rightEdge = parseFloat(el.dataset.posX) + parseFloat(el.dataset.width)
      if (track >= 0 && track < trackCount && rightEdge < trackLastX[track]) {
        trackLastX[track] = rightEdge
      }
    })

    danmakuAnimFrame = requestAnimationFrame(update)
  }

  danmakuAnimFrame = requestAnimationFrame(update)
}

async function sendDanmaku() {
  if (!danmakuInput.value.trim()) {
    ElMessage.warning('请输入弹幕内容')
    return
  }
  if (!userStore.isAuthenticated) {
    ElMessage.warning('请先登录')
    return
  }

  try {
    const res = await axios.post(`${API_BASE}/api/danmaku/`, {
      video_id: currentVideo.value.id,
      content: danmakuInput.value.trim(),
      time_position: currentTime.value,
      color: selectedColor.value,
    }, {
      headers: { Authorization: `Bearer ${userStore.token}` }
    })
    allDanmaku.value.push(res.data)
    danmakuInput.value = ''
    ElMessage.success('弹幕发送成功')
  } catch (e) {
    ElMessage.error('发送弹幕失败')
  }
}

async function playVideo(video) {
  currentVideo.value = video
  dialogVisible.value = true
  visibleDanmaku.value = []

  // 调用观看量API记录观看
  try {
    const res = await axios.get(`/api/videos/${video.id}`)
    if (res.data && res.data.view_count !== undefined) {
      currentVideo.value.views = res.data.view_count
    }
  } catch (err) {
    console.error('记录观看量失败:', err)
  }

  nextTick(() => {
    loadDanmaku(video.id)
    startDanmakuAnimation()
  })
}

function onDialogClose() {
  if (danmakuAnimFrame) {
    cancelAnimationFrame(danmakuAnimFrame)
    danmakuAnimFrame = null
  }
  // 清理所有弹幕DOM元素
  activeDanmakuEls.forEach((el) => el.remove())
  activeDanmakuEls.clear()
  allDanmaku.value = []
  if (videoRef.value) {
    videoRef.value.pause()
  }
}

onUnmounted(() => {
  if (danmakuAnimFrame) {
    cancelAnimationFrame(danmakuAnimFrame)
  }
})
</script>

<style scoped>
.videos-page {
  padding: 20px 0;
  max-width: 1200px;
  margin: 0 auto;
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
  color: #87CEEB;
  text-shadow: 0 0 8px rgba(135, 206, 235, 0.5);
  letter-spacing: 2px;
  margin: 0;
}

.header-tabs {
  display: flex;
  gap: 8px;
}

.tab-item {
  padding: 8px 20px;
  font-size: 15px;
  color: #7a9ab8;
  cursor: pointer;
  border-radius: 8px;
  transition: all 0.2s;
  border: 1px solid transparent;
}

.tab-item:hover {
  color: #48dbfb;
  background: rgba(72, 219, 251, 0.08);
  border-color: rgba(72, 219, 251, 0.2);
}

.tab-item.active {
  color: #48dbfb;
  background: rgba(72, 219, 251, 0.15);
  border-color: rgba(72, 219, 251, 0.3);
}

/* 主视频 - 游戏机风格 */
.featured-video {
  display: flex;
  gap: 24px;
  margin-bottom: 32px;
  padding: 24px;
  background: linear-gradient(160deg, #1a0a2e 0%, #2d1b4e 50%, #1a0a2e 100%);
  border: 3px solid #4a3a6e;
  border-radius: 24px;
  cursor: pointer;
  transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 0 0 20px rgba(138, 43, 226, 0.3), inset 0 0 20px rgba(138, 43, 226, 0.1);
  position: relative;
}

.featured-video::before {
  content: '';
  position: absolute;
  top: -2px;
  left: -2px;
  right: -2px;
  bottom: -2px;
  background: linear-gradient(45deg, #ff00ff, #00ffff, #ff00ff);
  border-radius: 26px;
  z-index: -1;
  opacity: 0.5;
  filter: blur(8px);
}

.featured-video:hover {
  transform: translateY(-2px);
  box-shadow: 0 0 30px rgba(138, 43, 226, 0.5), inset 0 0 20px rgba(138, 43, 226, 0.2);
}

.video-cover {
  position: relative;
  width: 480px;
  height: 270px;
  border-radius: 16px;
  overflow: hidden;
  flex-shrink: 0;
  border: 2px solid #4a3a6e;
  box-shadow: 0 0 10px rgba(138, 43, 226, 0.3);
}

.video-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}

.featured-video:hover .video-cover img {
  transform: scale(1.05);
}

.video-overlay {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.3);
  opacity: 0;
  transition: opacity 0.35s cubic-bezier(0.4, 0, 0.2, 1);
}

.featured-video:hover .video-overlay {
  opacity: 1;
}

.play-btn-large {
  width: 72px;
  height: 72px;
  background: #FFB6C1;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #1a1a1a;
  transition: transform 0.1s;
  box-shadow: 4px 4px 0 #000, inset -2px -2px 0 rgba(0,0,0,0.2), inset 2px 2px 0 rgba(255,255,255,0.3);
  border: 3px solid #1a1a1a;
  image-rendering: pixelated;
}

.play-btn-large:hover {
  transform: translate(-2px, -2px);
  box-shadow: 6px 6px 0 #000, inset -2px -2px 0 rgba(0,0,0,0.2), inset 2px 2px 0 rgba(255,255,255,0.3);
}

.play-btn-large:active {
  transform: translate(2px, 2px);
  box-shadow: 2px 2px 0 #000, inset -2px -2px 0 rgba(0,0,0,0.2), inset 2px 2px 0 rgba(255,255,255,0.3);
}

.play-btn-large svg {
  width: 32px;
  height: 32px;
  margin-left: 4px;
}

.video-duration {
  position: absolute;
  bottom: 10px;
  right: 10px;
  padding: 4px 10px;
  background: rgba(0, 0, 0, 0.7);
  border-radius: 6px;
  font-size: 13px;
  color: #fff;
}

.video-stats-overlay {
  position: absolute;
  bottom: 10px;
  left: 10px;
  display: flex;
  gap: 16px;
  font-size: 13px;
  color: rgba(255, 255, 255, 0.9);
}

.video-stats-overlay .stat-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.video-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 8px 0;
}

/* 置顶视频收藏按钮 */
.featured-fav-btn {
  position: absolute;
  top: 12px;
  right: 12px;
  width: 44px;
  height: 44px;
  z-index: 10;
  background: rgba(0, 0, 0, 0.65);
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-radius: 10px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;
  backdrop-filter: blur(6px);
  transition: all 0.25s ease;
}

.featured-fav-btn:hover {
  border-color: rgba(255, 107, 157, 0.8);
  background: rgba(231, 76, 60, 0.3);
  box-shadow: 0 0 20px rgba(255, 107, 157, 0.5);
  transform: scale(1.1);
}

.featured-fav-btn.favorited {
  border-color: #ff6b9d;
  background: rgba(255, 107, 157, 0.25);
  box-shadow: 0 0 18px rgba(255, 107, 157, 0.4);
  animation: featuredFavPulse 2s ease-in-out infinite;
}

.featured-fav-btn.favorited .fav-icon {
  color: #ff6b9d;
  filter: drop-shadow(0 0 8px rgba(255, 107, 157, 0.6));
}

@keyframes featuredFavPulse {
  0%, 100% { box-shadow: 0 0 18px rgba(255, 107, 157, 0.4); }
  50% { box-shadow: 0 0 30px rgba(255, 107, 157, 0.7); }
}

.featured-fav-btn .fav-icon {
  width: 24px;
  height: 24px;
  color: rgba(255, 255, 255, 0.6);
  transition: all 0.25s ease;
}

.featured-fav-btn:hover .fav-icon {
  color: #ff6b9d;
  filter: drop-shadow(0 0 8px rgba(255, 107, 157, 0.6));
  transform: scale(1.15);
}

.featured-fav-btn:active {
  transform: scale(0.9);
}

.video-title {
  font-size: 22px;
  font-weight: 800;
  color: #ffffff;
  margin: 0 0 12px;
  line-height: 1.4;
  text-shadow: 0 0 10px rgba(138, 43, 226, 0.5);
}

.video-meta {
  display: flex;
  align-items: center;
  gap: 16px;
  font-size: 14px;
  color: #a080c0;
  margin-bottom: 12px;
  flex-wrap: wrap;
}

.author {
  display: flex;
  align-items: center;
  gap: 8px;
  max-width: 100%;
}

.author-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  border: 2px solid rgba(138, 43, 226, 0.5);
  flex-shrink: 0;
}

.avatar-wrap {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: 50%;
  border: 2px solid rgba(138, 43, 226, 0.5);
  background: rgba(138, 43, 226, 0.2);
  flex-shrink: 0;
  overflow: hidden;
}

.avatar-fallback {
  color: #c080ff;
  font-size: 14px;
  font-weight: bold;
  text-transform: uppercase;
}

.author-name {
  color: #c080ff;
  font-weight: 600;
}

.video-desc {
  font-size: 15px;
  color: #b0a0c0;
  line-height: 1.6;
  margin: 0;
}

.time {
  color: #8060a0;
  font-size: 13px;
}

.category-tag {
  padding: 2px 10px;
  background: rgba(138, 43, 226, 0.2);
  border: 1px solid rgba(138, 43, 226, 0.4);
  color: #c080ff;
  font-size: 12px;
  border-radius: 4px;
}

/* 视频网格 */
.video-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 24px;
}

.grid-item {
  cursor: pointer;
  border-radius: 16px;
  overflow: hidden;
  background: linear-gradient(160deg, #1a2a3a 0%, #2a3a4a 50%, #1a2a3a 100%);
  border: 2px solid #3a5a6a;
  transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.4), 0 0 15px rgba(0, 200, 200, 0.1);
  position: relative;
}

.grid-item::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: linear-gradient(90deg, transparent, #00e5ff, #76ff03, transparent);
  opacity: 0.6;
  z-index: 1;
}

.grid-item:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.5), 0 0 25px rgba(0, 200, 200, 0.2);
  border-color: #4a7a8a;
}

.item-cover {
  position: relative;
  width: 100%;
  aspect-ratio: 16/9;
  overflow: hidden;
  border-bottom: 2px solid #3a5a6a;
}

.item-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}

.grid-item:hover .item-cover img {
  transform: scale(1.05);
}

.item-duration {
  position: absolute;
  bottom: 8px;
  right: 8px;
  padding: 2px 8px;
  background: rgba(0, 0, 0, 0.8);
  border-radius: 4px;
  font-size: 12px;
  color: #00e5ff;
  border: 1px solid rgba(0, 229, 255, 0.3);
}

.item-overlay {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.4);
  opacity: 0;
  transition: opacity 0.35s cubic-bezier(0.4, 0, 0.2, 1);
}

.grid-item:hover .item-overlay {
  opacity: 1;
}

.play-btn-small {
  width: 44px;
  height: 44px;
  background: #FFB6C1;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #1a1a1a;
  box-shadow: 3px 3px 0 #000, inset -2px -2px 0 rgba(0,0,0,0.2), inset 2px 2px 0 rgba(255,255,255,0.3);
  border: 2px solid #1a1a1a;
  image-rendering: pixelated;
  transition: transform 0.1s;
}

.play-btn-small:hover {
  transform: translate(-1px, -1px);
  box-shadow: 4px 4px 0 #000, inset -2px -2px 0 rgba(0,0,0,0.2), inset 2px 2px 0 rgba(255,255,255,0.3);
}

.play-btn-small:active {
  transform: translate(1px, 1px);
  box-shadow: 2px 2px 0 #000, inset -2px -2px 0 rgba(0,0,0,0.2), inset 2px 2px 0 rgba(255,255,255,0.3);
}

.play-btn-small svg {
  width: 20px;
  height: 20px;
  margin-left: 2px;
}

.item-info {
  padding: 12px;
}

.item-title {
  font-size: 15px;
  font-weight: 700;
  color: #ffffff;
  margin: 0 0 10px;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  text-shadow: 0 0 8px rgba(0, 229, 255, 0.3);
}

.item-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 13px;
  color: #6a9aaa;
}

.item-author {
  display: flex;
  align-items: center;
  gap: 6px;
}

.item-avatar {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  border: 1px solid rgba(0, 229, 255, 0.3);
}

.avatar-wrap-sm {
  width: 20px;
  height: 20px;
  border-width: 1px;
  border-color: rgba(0, 229, 255, 0.3);
  background: rgba(0, 229, 255, 0.1);
}

.avatar-fallback-sm {
  font-size: 10px;
  color: #00e5ff;
}

.item-views {
  display: flex;
  align-items: center;
  gap: 3px;
  color: #00e5ff;
}

/* ===== 视频收藏按钮 ===== */
.video-fav-btn {
  position: absolute;
  top: 8px;
  right: 8px;
  width: 36px;
  height: 36px;
  z-index: 10;
  background: rgba(0, 0, 0, 0.65);
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;
  backdrop-filter: blur(6px);
  transition: all 0.25s ease;
  opacity: 1;
}

.video-fav-btn:hover {
  border-color: rgba(255, 107, 157, 0.8);
  background: rgba(231, 76, 60, 0.3);
  box-shadow: 0 0 16px rgba(255, 107, 157, 0.4);
  transform: scale(1.1);
}

.video-fav-btn.favorited {
  border-color: #ff6b9d;
  background: rgba(255, 107, 157, 0.25);
  box-shadow: 0 0 14px rgba(255, 107, 157, 0.35);
  animation: videoFavPulse 2s ease-in-out infinite;
}

.video-fav-btn.favorited .fav-icon {
  color: #ff6b9d;
  filter: drop-shadow(0 0 6px rgba(255, 107, 157, 0.6));
}

@keyframes videoFavPulse {
  0%, 100% { box-shadow: 0 0 14px rgba(255, 107, 157, 0.35); }
  50% { box-shadow: 0 0 24px rgba(255, 107, 157, 0.6); }
}

.fav-icon {
  width: 20px;
  height: 20px;
  color: rgba(255, 255, 255, 0.6);
  transition: all 0.25s ease;
}

.video-fav-btn:hover .fav-icon {
  color: #ff6b9d;
  filter: drop-shadow(0 0 6px rgba(255, 107, 157, 0.6));
  transform: scale(1.15);
}

.video-fav-btn:active {
  transform: scale(0.9);
}

/* 弹窗 */
:deep(.video-dialog .el-dialog) {
  background: rgba(12, 24, 50, 0.95);
  -webkit-backdrop-filter: blur(20px);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(100, 160, 220, 0.2);
  border-radius: 16px;
}

:deep(.video-dialog .el-dialog__header) {
  border-bottom: 1px solid rgba(100, 160, 220, 0.1);
  padding: 16px 24px;
  margin: 0;
}

:deep(.video-dialog .el-dialog__title),
.dialog-title {
  color: #ffffff;
  font-size: 16px;
  font-weight: 700;
}

:deep(.video-dialog .el-dialog__body) {
  padding: 0;
}

:deep(.video-dialog .el-dialog__headerbtn .el-dialog__close) {
  color: #7a9ab8;
}

:deep(.video-dialog .el-dialog__headerbtn:hover .el-dialog__close) {
  color: #48dbfb;
}

.video-player {
  position: relative;
  width: 100%;
  aspect-ratio: 16/9;
  background: #000;
  overflow: hidden;
}

.player-video {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

/* 弹幕层 */
.danmaku-layer {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
  overflow: hidden;
}

.danmaku-item {
  position: absolute;
  left: 0;
  white-space: nowrap;
  font-size: 32px;
  font-weight: bold;
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.9), -2px -2px 4px rgba(0, 0, 0, 0.9);
  line-height: 56px;
  will-change: transform;
  pointer-events: none;
}

/* ===== Switch 游戏机完整风格 ===== */

/* 弹窗背景 */
:deep(.switch-dialog .el-dialog) {
  background: #1e1e2e;
  border: 2px solid #333;
  border-radius: 16px;
  box-shadow: 0 20px 60px rgba(0,0,0,0.8);
  max-width: 96vw;
}

:deep(.switch-dialog .el-dialog__header) {
  background: #2a2a3e;
  border-bottom: 1px solid #444;
  padding: 12px 20px;
  margin: 0;
}

:deep(.switch-dialog .el-dialog__body) {
  padding: 0;
  background: #1e1e2e;
}

/* 游戏机整体 */
.switch-device {
  background: #2a2a3e;
  border-radius: 12px;
  padding: 10px;
  box-shadow: inset 0 0 20px rgba(0,0,0,0.5);
}

/* 顶部状态栏 */
.switch-top-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 4px 16px;
  background: #1a1a2e;
  border-radius: 8px 8px 0 0;
  border-bottom: 1px solid #333;
}

.power-led {
  width: 8px;
  height: 8px;
  background: #00ff00;
  border-radius: 50%;
  box-shadow: 0 0 4px #00ff00;
}

.device-logo {
  font-size: 10px;
  color: #666;
  letter-spacing: 2px;
  font-weight: bold;
}

.volume-btn {
  width: 20px;
  height: 4px;
  background: #444;
  border-radius: 2px;
}

/* 主机身 */
.switch-body {
  display: flex;
  align-items: stretch;
  background: #1e1e2e;
  padding: 8px 0;
}

/* 手柄基础样式 */
.joycon {
  width: 88px;
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 18px 10px;
  box-shadow: inset 0 0 10px rgba(0,0,0,0.2);
}

/* 左侧手柄 - 黄色 */
.joycon-left {
  background: #E8B923;
  border-radius: 30px 4px 4px 30px;
  border-right: 2px solid rgba(0,0,0,0.1);
}

/* 右侧手柄 - 蓝色 */
.joycon-right {
  background: #2D9CDB;
  border-radius: 4px 30px 30px 4px;
  border-left: 2px solid rgba(0,0,0,0.1);
}

/* 摇杆 */
.analog-stick {
  width: 32px;
  height: 32px;
  background: #1a1a1a;
  border-radius: 50%;
  border: 2px solid #333;
  box-shadow: inset 0 2px 4px rgba(0,0,0,0.5);
  margin: 6px 0;
  position: relative;
}

.analog-stick::after {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 24px;
  height: 24px;
  background: #2a2a2a;
  border-radius: 50%;
}

/* 方向键 */
.dpad {
  display: grid;
  grid-template-columns: repeat(3, 12px);
  grid-template-rows: repeat(3, 12px);
  gap: 2px;
  margin: 6px 0;
}

.dpad-btn {
  width: 12px;
  height: 12px;
  background: #1a1a1a;
  border-radius: 2px;
  box-shadow: 0 1px 2px rgba(0,0,0,0.3);
}

.dpad-btn.up { grid-column: 2; grid-row: 1; }
.dpad-btn.left { grid-column: 1; grid-row: 2; }
.dpad-btn.right { grid-column: 3; grid-row: 2; }
.dpad-btn.down { grid-column: 2; grid-row: 3; }

/* 功能按钮 */
.joycon-btn {
  font-size: 12px;
  color: #1a1a1a;
  font-weight: bold;
  margin: 4px 0;
}

/* 动作按钮 */
.action-btns {
  display: grid;
  grid-template-columns: repeat(3, 16px);
  grid-template-rows: repeat(3, 16px);
  gap: 3px;
  margin: 6px 0;
}

.action-btn {
  width: 16px;
  height: 16px;
  background: #1a1a1a;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 8px;
  color: #888;
  font-weight: bold;
}

.action-btn.x-btn { grid-column: 2; grid-row: 1; }
.action-btn.a-btn { grid-column: 3; grid-row: 2; }
.action-btn.b-btn { grid-column: 2; grid-row: 3; }
.action-btn.y-btn { grid-column: 1; grid-row: 2; }

/* 截图/Home按钮 */
.capture-btn,
.home-btn {
  width: 12px;
  height: 12px;
  background: #1a1a1a;
  border-radius: 2px;
  margin-top: auto;
}

.home-btn {
  border-radius: 50%;
}

/* L/R 标签 */
.joycon-label {
  font-size: 10px;
  color: rgba(0,0,0,0.3);
  font-weight: bold;
  margin-top: 4px;
}

/* 中间屏幕区域 */
.switch-screen-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #0a0a0a;
  padding: 12px;
  border-radius: 4px;
}

.screen-bezel {
  background: #000;
  border-radius: 2px;
  overflow: hidden;
  width: 100%;
  aspect-ratio: 16/9;
}

.screen-bezel .video-player {
  width: 100%;
  height: 100%;
}

/* 屏幕下方信息面板 */
.screen-info-panel {
  background: #1a1a2e;
  border: 1px solid #333;
  border-radius: 6px;
  padding: 8px 12px;
  margin-top: 8px;
}

.info-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}

.info-avatar {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  overflow: hidden;
  background: rgba(135, 206, 235, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  color: #87CEEB;
  font-weight: bold;
}

.info-avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.info-text {
  flex: 1;
  min-width: 0;
}

.info-author {
  font-size: 12px;
  color: #e0eaff;
  font-weight: 600;
}

.info-desc {
  font-size: 11px;
  color: #7a9ab8;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.info-stats {
  display: flex;
  gap: 12px;
  font-size: 11px;
  color: #5a7a98;
}

.info-stats .stat {
  display: flex;
  align-items: center;
  gap: 3px;
}

/* 弹幕发送栏 - 游戏机风格 */
.screen-danmaku-bar {
  display: flex;
  align-items: center;
  gap: 8px;
  background: #1a1a2e;
  border: 1px solid #333;
  border-radius: 6px;
  padding: 6px 10px;
  margin-top: 6px;
}

.danmaku-input-wrap {
  flex: 1;
}

.game-input {
  width: 100%;
  padding: 6px 10px;
  background: #0a0a1a;
  border: 1px solid #333;
  border-radius: 4px;
  color: #e0eaff;
  font-size: 12px;
  outline: none;
}

.game-input::placeholder {
  color: #5a7a98;
}

.game-input:focus {
  border-color: #87CEEB;
}

.danmaku-colors {
  display: flex;
  gap: 3px;
}

.color-dot {
  width: 16px;
  height: 16px;
  border-radius: 50%;
  cursor: pointer;
  border: 2px solid transparent;
  transition: all 0.15s;
}

.color-dot:hover {
  transform: scale(1.2);
}

.color-dot.active {
  border-color: #FFF;
  box-shadow: 0 0 4px rgba(255, 255, 255, 0.4);
}

/* 游戏按钮 */
.game-btn {
  width: 28px;
  height: 28px;
  background: #E8B923;
  border: none;
  border-radius: 50%;
  color: #1a1a1a;
  font-size: 12px;
  font-weight: bold;
  cursor: pointer;
  box-shadow: 0 2px 4px rgba(0,0,0,0.3);
  transition: all 0.1s;
}

.game-btn:hover {
  transform: scale(1.1);
  box-shadow: 0 3px 6px rgba(0,0,0,0.4);
}

.game-btn:active {
  transform: scale(0.95);
}

/* 底部 */
.switch-bottom {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  padding: 6px;
  background: #1a1a2e;
  border-radius: 0 0 8px 8px;
  border-top: 1px solid #333;
}

.speaker-grill {
  display: flex;
  gap: 3px;
}

.speaker-grill span {
  width: 3px;
  height: 8px;
  background: #444;
  border-radius: 1px;
}

.usb-c {
  font-size: 8px;
  color: #555;
  letter-spacing: 1px;
}

.loading-state,
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  color: #7a9ab8;
  gap: 12px;
}

.loading-icon {
  font-size: 32px;
  animation: rotate 1s linear infinite;
  color: #48dbfb;
}

@keyframes rotate {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.empty-state p {
  font-size: 18px;
  color: #a0c0e0;
  margin: 0;
}

.empty-state span {
  font-size: 14px;
  color: #5a7a98;
}

/* 响应式 */
@media (max-width: 768px) {
  .featured-video {
    flex-direction: column;
  }

  .video-cover {
    width: 100%;
    height: auto;
    aspect-ratio: 16/9;
  }

  .video-grid {
    grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  }
}
</style>
