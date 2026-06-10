<template>
  <div class="video-detail-page">
    <div v-if="loading" class="loading-state">
      <el-icon class="loading-icon"><Loading /></el-icon>
      <p>加载中...</p>
    </div>

    <div v-else-if="!video" class="empty-state">
      <el-icon :size="48"><VideoCamera /></el-icon>
      <p>视频不存在</p>
      <span>该视频可能已被删除或不存在</span>
    </div>

    <template v-else>
      <!-- 返回按钮 -->
      <div class="back-bar">
        <button class="back-btn" @click="$router.back()">
          <el-icon><ArrowLeft /></el-icon>
          <span>返回</span>
        </button>
        <div class="back-title">{{ video.title }}</div>
      </div>

      <!-- Switch 游戏机风格播放器 -->
      <div class="switch-device">
        <div class="switch-top-bar">
          <div class="power-led"></div>
          <div class="device-logo">SWITCH</div>
          <div class="volume-btn"></div>
        </div>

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

          <!-- 屏幕区域 -->
          <div class="switch-screen-area">
            <div class="screen-bezel">
              <div class="video-player" ref="playerContainerRef">
                <video
                  ref="videoRef"
                  :src="video.video_url"
                  controls
                  autoplay
                  class="player-video"
                  @timeupdate="onTimeUpdate"
                ></video>
                <div class="danmaku-layer" ref="danmakuLayerRef"></div>
              </div>
            </div>

            <!-- 弹幕发送 -->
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

      <!-- 视频信息区 -->
      <div class="video-info-section">
        <div class="info-header">
          <h1 class="info-title">{{ video.title }}</h1>
          <div class="info-stats-row">
            <span class="stat"><el-icon><View /></el-icon> {{ formatNumber(video.view_count || 0) }} 播放</span>
            <span class="stat"><el-icon><ChatDotRound /></el-icon> {{ allDanmaku.length }} 弹幕</span>
            <span class="stat category-tag">{{ video.category || '其他' }}</span>
          </div>
        </div>

        <div class="info-author-row">
          <div class="author-avatar-wrap">
            <img v-if="video.owner?.avatar_url" :src="video.owner.avatar_url" />
            <span v-else>{{ video.owner?.username?.charAt(0)?.toUpperCase() }}</span>
          </div>
          <div class="author-detail">
            <div class="author-name">{{ video.owner?.username || '未知用户' }}</div>
            <div class="author-time">{{ formatTime(video.created_at) }}</div>
          </div>
          <!-- 收藏按钮 -->
          <button class="fav-btn" :class="{ favorited }" @click="toggleFav">
            <el-icon><StarFilled v-if="favorited" /><Star v-else /></el-icon>
            <span>{{ favorited ? '已收藏' : '收藏' }}</span>
          </button>
        </div>

        <div class="info-desc" v-if="video.description">
          <p>{{ video.description }}</p>
        </div>

        <div class="info-tags" v-if="video.tags">
          <span v-for="tag in video.tags.split(',').filter(Boolean)" :key="tag" class="tag-item">{{ tag.trim() }}</span>
        </div>
      </div>

    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import { videoApi, favoriteApi } from '@/api'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import { Loading, VideoCamera, ArrowLeft, View, ChatDotRound, Star, StarFilled } from '@element-plus/icons-vue'
import axios from 'axios'

const route = useRoute()
const userStore = useUserStore()
const API_BASE = ''

const videoId = computed(() => Number(route.params.id))

const loading = ref(true)
const video = ref(null)
const videoRef = ref(null)
const playerContainerRef = ref(null)
const danmakuLayerRef = ref(null)

// 弹幕
const danmakuInput = ref('')
const selectedColor = ref('#FFFFFF')
const allDanmaku = ref([])
const currentTime = ref(0)
let danmakuAnimFrame = null
const activeDanmakuEls = new Map()
const danmakuColors = ['#FFFFFF', '#FF0000', '#FFD700', '#00FF00', '#00BFFF', '#FF69B4', '#FFA500', '#87CEEB']

// 收藏
const favorited = ref(false)

onMounted(async () => {
  await loadVideo()
  await checkFav()
  nextTick(() => {
    loadDanmaku(videoId.value)
    startDanmakuAnimation()
  })
})

onUnmounted(() => {
  if (danmakuAnimFrame) {
    cancelAnimationFrame(danmakuAnimFrame)
  }
  activeDanmakuEls.forEach(el => el.remove())
  activeDanmakuEls.clear()
})

async function loadVideo() {
  loading.value = true
  try {
    const res = await videoApi.getById(videoId.value)
    video.value = res
  } catch (e) {
    console.error('加载视频失败:', e)
    video.value = null
  } finally {
    loading.value = false
  }
}

async function checkFav() {
  if (!userStore.isAuthenticated) return
  try {
    const res = await favoriteApi.check('video', videoId.value)
    favorited.value = res.favorited
  } catch {}
}

async function toggleFav() {
  if (!userStore.isAuthenticated) {
    ElMessage.warning('请先登录')
    return
  }
  try {
    if (favorited.value) {
      await favoriteApi.remove('video', videoId.value)
      favorited.value = false
      ElMessage.success('已取消收藏')
    } else {
      await favoriteApi.add('video', videoId.value)
      favorited.value = true
      ElMessage.success('收藏成功')
    }
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '操作失败')
  }
}

// 弹幕
async function loadDanmaku(vid) {
  try {
    const res = await axios.get(`${API_BASE}/api/danmaku/video/${vid}`)
    allDanmaku.value = res.data || []
  } catch { allDanmaku.value = [] }
}

function onTimeUpdate() {
  if (!videoRef.value) return
  currentTime.value = videoRef.value.currentTime
}

function startDanmakuAnimation() {
  const layer = danmakuLayerRef.value
  if (!layer) return
  const layerWidth = layer.offsetWidth || 900
  const trackHeight = 56
  const trackCount = Math.max(1, Math.floor((layer.offsetHeight - 16) / trackHeight))
  const trackLastX = new Array(trackCount).fill(Infinity)
  const shownIds = new Set()
  let lastTimestamp = performance.now()

  function update(timestamp) {
    const deltaTime = timestamp - lastTimestamp
    lastTimestamp = timestamp
    const speed = 2.5 * (deltaTime / 16.67)
    const time = currentTime.value

    activeDanmakuEls.forEach((el, id) => {
      const posX = parseFloat(el.dataset.posX) - speed
      el.dataset.posX = posX
      el.style.transform = 'translateX(' + posX + 'px)'
      if (posX < -parseFloat(el.dataset.width) - 20) {
        el.remove()
        activeDanmakuEls.delete(id)
        shownIds.delete(id)
      }
    })

    for (const d of allDanmaku.value) {
      if (shownIds.has(d.id)) continue
      if (d.time_position >= time - 0.5 && d.time_position <= time + 0.5) {
        let bestTrack = 0
        let minRightEdge = Infinity
        for (let t = 0; t < trackCount; t++) {
          if (trackLastX[t] < minRightEdge) {
            minRightEdge = trackLastX[t]
            bestTrack = t
          }
        }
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

    for (let t = 0; t < trackCount; t++) trackLastX[t] = Infinity
    activeDanmakuEls.forEach(el => {
      const track = Math.floor((parseFloat(el.style.top) - 8) / trackHeight)
      const rightEdge = parseFloat(el.dataset.posX) + parseFloat(el.dataset.width)
      if (track >= 0 && track < trackCount && rightEdge < trackLastX[track])
        trackLastX[track] = rightEdge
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
      video_id: videoId.value,
      content: danmakuInput.value.trim(),
      time_position: currentTime.value,
      color: selectedColor.value,
    }, { headers: { Authorization: `Bearer ${userStore.token}` } })
    allDanmaku.value.push(res.data)
    danmakuInput.value = ''
    ElMessage.success('弹幕发送成功')
  } catch { ElMessage.error('发送弹幕失败') }
}

function formatNumber(num) {
  if (num >= 10000) return (num / 10000).toFixed(1) + '万'
  return String(num)
}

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
</script>

<style scoped>
.video-detail-page {
  max-width: 1280px;
  margin: 0 auto;
  padding: 20px 16px;
}

/* 返回栏 */
.back-bar {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 20px;
}

.back-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 18px;
  background: #1a1a2e;
  border: 2px solid #444;
  color: #c8c8d8;
  font-size: 13px;
  font-weight: bold;
  letter-spacing: 2px;
  cursor: pointer;
  border-radius: 4px;
  box-shadow: 3px 3px 0 #000;
  transition: all 0.08s steps(2);
  font-family: 'Courier New', 'Consolas', monospace;
}

.back-btn:hover {
  color: #fff;
  border-color: #87CEEB;
  background: #2a2a4e;
  transform: translate(-1px, -1px);
  box-shadow: 4px 4px 0 #000;
}

.back-btn:active {
  transform: translate(2px, 2px);
  box-shadow: 1px 1px 0 #000;
}

.back-title {
  font-size: 16px;
  color: #a0c0e0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
}

/* Switch 游戏机风格 */
.switch-device {
  background: #2a2a3e;
  border-radius: 12px;
  padding: 10px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5), inset 0 0 20px rgba(0, 0, 0, 0.3);
  margin-bottom: 24px;
}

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
  width: 8px; height: 8px;
  background: #00ff00;
  border-radius: 50%;
  box-shadow: 0 0 4px #00ff00;
}

.device-logo {
  font-size: 10px; color: #666;
  letter-spacing: 2px; font-weight: bold;
}

.volume-btn {
  width: 20px; height: 4px;
  background: #444; border-radius: 2px;
}

.switch-body {
  display: flex;
  align-items: stretch;
  background: #1e1e2e;
  padding: 8px 0;
}

/* 手柄 */
.joycon {
  width: 88px;
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 18px 10px;
  box-shadow: inset 0 0 10px rgba(0, 0, 0, 0.2);
}

.joycon-left {
  background: #E8B923;
  border-radius: 30px 4px 4px 30px;
  border-right: 2px solid rgba(0, 0, 0, 0.1);
}

.joycon-right {
  background: #2D9CDB;
  border-radius: 4px 30px 30px 4px;
  border-left: 2px solid rgba(0, 0, 0, 0.1);
}

.analog-stick {
  width: 32px; height: 32px;
  background: #1a1a1a;
  border-radius: 50%;
  border: 2px solid #333;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.5);
  margin: 6px 0;
  position: relative;
}

.analog-stick::after {
  content: '';
  position: absolute;
  top: 50%; left: 50%;
  transform: translate(-50%, -50%);
  width: 24px; height: 24px;
  background: #2a2a2a;
  border-radius: 50%;
}

.dpad {
  display: grid;
  grid-template-columns: repeat(3, 12px);
  grid-template-rows: repeat(3, 12px);
  gap: 2px;
  margin: 6px 0;
}

.dpad-btn {
  width: 12px; height: 12px;
  background: #1a1a1a;
  border-radius: 2px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.3);
}

.dpad-btn.up { grid-column: 2; grid-row: 1; }
.dpad-btn.left { grid-column: 1; grid-row: 2; }
.dpad-btn.right { grid-column: 3; grid-row: 2; }
.dpad-btn.down { grid-column: 2; grid-row: 3; }

.joycon-btn {
  font-size: 12px; color: #1a1a1a;
  font-weight: bold; margin: 4px 0;
}

.action-btns {
  display: grid;
  grid-template-columns: repeat(3, 16px);
  grid-template-rows: repeat(3, 16px);
  gap: 3px;
  margin: 6px 0;
}

.action-btn {
  width: 16px; height: 16px;
  background: #1a1a1a;
  border-radius: 50%;
  display: flex;
  align-items: center; justify-content: center;
  font-size: 8px; color: #888; font-weight: bold;
}

.action-btn.x-btn { grid-column: 2; grid-row: 1; }
.action-btn.a-btn { grid-column: 3; grid-row: 2; }
.action-btn.b-btn { grid-column: 2; grid-row: 3; }
.action-btn.y-btn { grid-column: 1; grid-row: 2; }

.capture-btn, .home-btn {
  width: 12px; height: 12px;
  background: #1a1a1a;
  border-radius: 2px;
  margin-top: auto;
}

.home-btn { border-radius: 50%; }

.joycon-label {
  font-size: 10px; color: rgba(0, 0, 0, 0.3);
  font-weight: bold; margin-top: 4px;
}

/* 屏幕区域 */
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

.video-player {
  position: relative;
  width: 100%;
  height: 100%;
}

.player-video {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.danmaku-layer {
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 0;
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
}

/* 弹幕发送栏 */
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

.danmaku-input-wrap { flex: 1; }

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

.game-input::placeholder { color: #5a7a98; }
.game-input:focus { border-color: #87CEEB; }

.danmaku-colors { display: flex; gap: 3px; }

.color-dot {
  width: 16px; height: 16px;
  border-radius: 50%;
  cursor: pointer;
  border: 2px solid transparent;
  transition: all 0.15s;
}

.color-dot:hover { transform: scale(1.2); }
.color-dot.active { border-color: #FFF; box-shadow: 0 0 4px rgba(255, 255, 255, 0.4); }

.game-btn {
  width: 28px; height: 28px;
  background: #E8B923;
  border: none;
  border-radius: 50%;
  color: #1a1a1a;
  font-size: 12px; font-weight: bold;
  cursor: pointer;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
  transition: all 0.1s;
}

.game-btn:hover { transform: scale(1.1); box-shadow: 0 3px 6px rgba(0, 0, 0, 0.4); }
.game-btn:active { transform: scale(0.95); }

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

.speaker-grill { display: flex; gap: 3px; }
.speaker-grill span {
  width: 3px; height: 8px;
  background: #444; border-radius: 1px;
}

.usb-c {
  font-size: 8px; color: #555;
  letter-spacing: 1px;
}

/* 视频信息区 */
.video-info-section {
  background: linear-gradient(160deg, #1a1f2e 0%, #252a3e 50%, #1a1f2e 100%);
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 24px;
  border: 1px solid rgba(100, 150, 255, 0.1);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4);
}

.info-header {
  margin-bottom: 16px;
}

.info-title {
  font-size: 24px;
  font-weight: 800;
  color: #fff;
  margin: 0 0 12px;
  line-height: 1.4;
}

.info-stats-row {
  display: flex;
  align-items: center;
  gap: 16px;
  font-size: 14px;
  color: #7a9ab8;
}

.info-stats-row .stat {
  display: flex;
  align-items: center;
  gap: 4px;
}

.category-tag {
  padding: 2px 10px;
  background: rgba(135, 206, 235, 0.15);
  border: 1px solid rgba(135, 206, 235, 0.3);
  border-radius: 4px;
  color: #87CEEB;
}

.info-author-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
  padding-bottom: 16px;
  border-bottom: 1px solid rgba(100, 150, 255, 0.1);
}

.author-avatar-wrap {
  width: 44px; height: 44px;
  border-radius: 50%;
  overflow: hidden;
  background: rgba(135, 206, 235, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  color: #87CEEB;
  font-weight: bold;
  border: 2px solid rgba(135, 206, 235, 0.3);
}

.author-avatar-wrap img {
  width: 100%; height: 100%;
  object-fit: cover;
}

.author-detail { flex: 1; }

.author-name {
  font-size: 15px;
  font-weight: 600;
  color: #e0eaff;
}

.author-time {
  font-size: 12px;
  color: #5a7a98;
  margin-top: 2px;
}

.fav-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 18px;
  background: #1a1a2e;
  border: 2px solid #444;
  color: #c8c8d8;
  font-size: 13px;
  font-weight: bold;
  cursor: pointer;
  border-radius: 6px;
  transition: all 0.2s;
  font-family: 'Courier New', 'Consolas', monospace;
}

.fav-btn:hover {
  border-color: #ff6b9d;
  color: #ff6b9d;
  background: rgba(255, 107, 157, 0.1);
}

.fav-btn.favorited {
  border-color: #ff6b9d;
  color: #ff6b9d;
  background: rgba(255, 107, 157, 0.15);
  box-shadow: 0 0 12px rgba(255, 107, 157, 0.3);
}

.info-desc {
  color: #a0c0e0;
  font-size: 15px;
  line-height: 1.7;
  margin-bottom: 12px;
}

.info-desc p { margin: 0; }

.info-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.tag-item {
  padding: 4px 12px;
  background: rgba(135, 206, 235, 0.08);
  border: 1px solid rgba(135, 206, 235, 0.2);
  border-radius: 4px;
  font-size: 12px;
  color: #87CEEB;
}

/* 评论区 */
.comments-section {
  background: linear-gradient(160deg, #1a1f2e 0%, #252a3e 50%, #1a1f2e 100%);
  border-radius: 16px;
  padding: 24px;
  border: 1px solid rgba(100, 150, 255, 0.1);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4);
}

.section-title {
  font-size: 18px;
  font-weight: 700;
  color: #fff;
  margin: 0 0 20px;
}

.comment-input-area {
  margin-bottom: 24px;
}

.comment-input-area :deep(.el-textarea__inner) {
  background: rgba(30, 40, 60, 0.8);
  border: 1px solid rgba(100, 150, 255, 0.15);
  color: #e0e6f0;
  resize: none;
}

.comment-submit-btn {
  margin-top: 10px;
  padding: 8px 24px;
  background: linear-gradient(135deg, #87CEEB, #2D9CDB);
  border: none;
  color: #0a0a1a;
  font-size: 14px;
  font-weight: bold;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
}

.comment-submit-btn:hover { opacity: 0.9; transform: translateY(-1px); }
.comment-submit-btn:disabled { opacity: 0.5; cursor: not-allowed; transform: none; }

.comment-login-tip {
  text-align: center;
  padding: 20px;
  color: #5a7a98;
  font-size: 14px;
}

.comment-login-tip a {
  color: #87CEEB;
  text-decoration: none;
}

.comment-login-tip a:hover { text-decoration: underline; }

.comment-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.comment-item {
  display: flex;
  gap: 12px;
  padding: 16px 0;
  border-bottom: 1px solid rgba(100, 150, 255, 0.08);
}

.comment-item:last-child { border-bottom: none; }

.comment-avatar {
  width: 36px; height: 36px;
  border-radius: 50%;
  overflow: hidden;
  background: rgba(135, 206, 235, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  color: #87CEEB;
  font-weight: bold;
  flex-shrink: 0;
}

.comment-avatar img {
  width: 100%; height: 100%;
  object-fit: cover;
}

.comment-body { flex: 1; min-width: 0; }

.comment-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 6px;
}

.comment-author-name {
  font-size: 13px;
  font-weight: 600;
  color: #e0eaff;
}

.comment-time {
  font-size: 12px;
  color: #5a7a98;
}

.comment-text {
  font-size: 14px;
  color: #c0d0e0;
  line-height: 1.6;
  margin: 0;
  word-break: break-word;
}

.loading-state,
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 120px 20px;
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

.empty-state p { font-size: 18px; color: #a0c0e0; margin: 0; }
.empty-state span { font-size: 14px; color: #5a7a98; }

.loading-comments { padding: 20px 0; }
.empty-comments { padding: 20px 0; }

/* 响应式 */
@media (max-width: 768px) {
  .joycon { display: none; }
  .switch-body { padding: 0; }
  .video-detail-page { padding: 12px 8px; }
  .info-title { font-size: 18px; }
}
</style>
