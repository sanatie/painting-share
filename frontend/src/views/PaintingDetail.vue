<template>
  <div class="painting-detail" v-if="painting">
    <canvas ref="starCanvas" class="star-canvas"></canvas>
    <div class="detail-content-wrapper">
    <el-card class="detail-card">
      <div class="detail-header">
        <h1>{{ painting.title }}</h1>
        <div class="action-buttons">
          <el-button v-if="canEdit" @click="handleEdit" aria-label="编辑作品">
            <el-icon><Edit /></el-icon>
            编辑
          </el-button>

          <el-button v-if="canEdit" type="danger" @click="handleDelete" aria-label="删除作品">
            <el-icon><Delete /></el-icon>
            删除
          </el-button>
        </div>
      </div>

      <div class="detail-content">
        <div class="image-section">
          <img :src="painting.image_url" :alt="painting.title" />
        </div>

        <div class="info-section">
          <div class="meta-info">
            <el-tag type="info">{{ painting.category }}</el-tag>
            <span class="view-count">
              <el-icon><View /></el-icon>
              {{ painting.view_count }} 次浏览
            </span>
            <span class="create-time">
              发布于 {{ formatDate(painting.created_at) }}
            </span>
          </div>

          <LikeButtons :painting-id="painting.id" />

          <div class="description">
            <h3>作品描述</h3>
            <p>{{ painting.description || '暂无描述' }}</p>
          </div>

          <div class="tags" v-if="painting.tags && painting.tags.length > 0">
            <h3>标签</h3>
            <el-tag
              v-for="tag in painting.tags"
              :key="tag"
              size="small"
              style="margin-right: 8px"
            >
              {{ tag }}
            </el-tag>
          </div>

          <div class="netdisk-info" v-if="painting.netdisk_url">
            <h3>网盘下载</h3>
            <div class="netdisk-card">
              <div class="netdisk-link">
                <el-icon><Link /></el-icon>
                <a :href="painting.netdisk_url" target="_blank" rel="noopener noreferrer">
                  {{ painting.netdisk_url.length > 50 ? painting.netdisk_url.substring(0, 50) + '...' : painting.netdisk_url }}
                </a>
              </div>
              <div class="netdisk-key" v-if="painting.netdisk_key">
                <span class="key-label">提取码：</span>
                <el-tag type="warning" size="small" class="key-tag">{{ painting.netdisk_key }}</el-tag>
                <el-button
                  type="primary"
                  size="small"
                  text
                  @click="copyKey(painting.netdisk_key)"
                  aria-label="复制提取码"
                >
                  <el-icon><CopyDocument /></el-icon>
                  复制
                </el-button>
              </div>
            </div>
          </div>


          <div class="author-info">
            <h3>作者信息</h3>
            <div class="author-card">
              <el-avatar :size="50" :src="painting.owner?.avatar_url">
                {{ painting.owner?.username?.charAt(0)?.toUpperCase() }}
              </el-avatar>
              <div class="author-details">
                <span class="author-name">{{ painting.owner?.username || '匿名用户' }}</span>
                <span class="author-bio">{{ painting.owner?.bio || '这家伙很懒，什么都没留下' }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </el-card>

    <el-card class="comments-section">
      <h3>评论 ({{ comments.length }})</h3>

      <div class="comment-form" v-if="isAuthenticated">
        <el-input
          v-model="newComment"
          type="textarea"
          :rows="3"
          placeholder="写下你的评论..."
        />
        <el-button
          type="primary"
          @click="submitComment"
          :loading="submitting"
          style="margin-top: 10px"
        >
          发表评论
        </el-button>
      </div>

      <div v-else class="login-tip">
        <el-alert
          title="登录后才能发表评论"
          type="info"
          :closable="false"
          show-icon
        />
        <router-link to="/login">
          <el-button type="primary" style="margin-top: 10px">去登录</el-button>
        </router-link>
      </div>

      <div class="comments-list">
        <div v-for="comment in comments" :key="comment.id" class="comment-item">
          <el-avatar :size="48" :src="comment.author?.avatar_url">
            {{ comment.author?.username?.charAt(0)?.toUpperCase() }}
          </el-avatar>
          <div class="comment-content">
            <div class="comment-header">
              <div class="comment-author-info">
                <span class="comment-author">{{ comment.author?.username || '匿名用户' }}</span>
                <el-tag
                  v-if="comment.author?.role && comment.author.role !== 'user'"
                  :type="comment.author.role === 'admin' ? 'danger' : 'success'"
                  size="small"
                  class="role-tag"
                >
                  {{ comment.author.role === 'admin' ? '管理员' : '客服' }}
                </el-tag>
              </div>
              <div class="comment-meta">
                <span class="comment-time">{{ formatDate(comment.created_at) }}</span>
                <el-button
                  v-if="canDeleteComment(comment)"
                  type="danger"
                  link
                  size="small"
                  @click="handleDeleteComment(comment.id)"
                  aria-label="删除评论"
                >
                  <el-icon><Delete /></el-icon>
                  删除
                </el-button>
              </div>
            </div>
            <p class="comment-text">{{ comment.content }}</p>
            <p v-if="comment.author?.bio" class="comment-author-bio">
              {{ comment.author.bio }}
            </p>

            <!-- 评论操作栏 -->
            <div class="comment-actions">
              <el-button
                link
                size="small"
                :type="comment.is_liked ? 'primary' : ''"
                @click="handleCommentLike(comment)"
                aria-label="点赞评论"
              >
                <el-icon><Pointer /></el-icon>
                {{ comment.is_liked ? '已赞' : '点赞' }}
                <span v-if="comment.like_count > 0">({{ comment.like_count }})</span>
              </el-button>
              <el-button
                link
                size="small"
                @click="showReplyForm(comment.id)"
                aria-label="回复评论"
              >
                <el-icon><ChatDotRound /></el-icon>
                回复
                <span v-if="comment.replies?.length > 0">({{ comment.replies.length }})</span>
              </el-button>
            </div>

            <!-- 追评输入框 -->
            <div v-if="replyFormVisible[comment.id]" class="reply-form">
              <el-input
                v-model="replyContent[comment.id]"
                type="textarea"
                :rows="2"
                placeholder="写下你的回复..."
              />
              <div class="reply-form-actions">
                <el-button size="small" @click="hideReplyForm(comment.id)">取消</el-button>
                <el-button
                  type="primary"
                  size="small"
                  :loading="submittingReply[comment.id]"
                  @click="submitReply(comment.id)"
                >
                  发送回复
                </el-button>
              </div>
            </div>

            <!-- 追评列表 -->
            <div v-if="comment.replies?.length > 0" class="replies-list">
              <div v-for="reply in comment.replies" :key="reply.id" class="reply-item">
                <el-avatar :size="32" :src="reply.author?.avatar_url">
                  {{ reply.author?.username?.charAt(0)?.toUpperCase() }}
                </el-avatar>
                <div class="reply-content">
                  <div class="reply-header">
                    <span class="reply-author">{{ reply.author?.username || '匿名用户' }}</span>
                    <el-tag
                      v-if="reply.author?.role && reply.author.role !== 'user'"
                      :type="reply.author.role === 'admin' ? 'danger' : 'success'"
                      size="small"
                      class="role-tag"
                    >
                      {{ reply.author.role === 'admin' ? '管理员' : '客服' }}
                    </el-tag>
                    <span class="reply-time">{{ formatDate(reply.created_at) }}</span>
                  </div>
                  <p class="reply-text">{{ reply.content }}</p>
                  <el-button
                    v-if="canDeleteReply(reply)"
                    type="danger"
                    link
                    size="small"
                    @click="handleDeleteReply(reply.id, comment.id)"
                    aria-label="删除追评"
                  >
                    <el-icon><Delete /></el-icon>
                    删除
                  </el-button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </el-card>
    </div>
  </div>

  <LoadingSpinner v-else />
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { usePaintingStore } from '@/stores/painting'
import { useUserStore } from '@/stores/user'
import { commentApi, commentReplyApi, commentLikeApi } from '@/api'
import { formatDate } from '@/utils/format'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import LikeButtons from '@/components/LikeButtons.vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const route = useRoute()
const paintingStore = usePaintingStore()
const userStore = useUserStore()

const painting = computed(() => paintingStore.currentPainting)
const isAuthenticated = computed(() => userStore.isAuthenticated)
const canEdit = computed(() => {
  return isAuthenticated.value && painting.value?.owner_id === userStore.user?.id
})

const comments = ref([])
const newComment = ref('')
const submitting = ref(false)
const replyFormVisible = ref({})
const replyContent = ref({})
const submittingReply = ref({})

onMounted(async () => {
  const id = parseInt(route.params.id)
  await paintingStore.fetchPaintingById(id)
  await fetchComments(id)
})

const fetchComments = async (paintingId) => {
  try {
    const res = await commentApi.getList(paintingId)
    comments.value = res
  } catch (error) {
    console.error('获取评论失败:', error)
  }
}

const handleEdit = () => {
  router.push(`/paintings/${painting.value.id}/edit`)
}

const handleDelete = async () => {
  try {
    await ElMessageBox.confirm('确定要删除这个作品吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    const result = await paintingStore.deletePainting(painting.value.id)
    if (result.success) {
      router.push('/my-paintings')
    }
  } catch (error) {
    // 用户取消操作
  }
}

const submitComment = async () => {
  if (!newComment.value.trim()) {
    ElMessage.warning('评论内容不能为空')
    return
  }

  submitting.value = true
  try {
    await commentApi.create(painting.value.id, { content: newComment.value })
    ElMessage.success('评论成功')
    newComment.value = ''
    await fetchComments(painting.value.id)
  } catch (error) {
    ElMessage.error('评论失败')
  } finally {
    submitting.value = false
  }
}

const copyKey = async (key) => {
  try {
    await navigator.clipboard.writeText(key)
    ElMessage.success('提取码已复制到剪贴板')
  } catch {
    ElMessage.error('复制失败，请手动复制')
  }
}

const canDeleteComment = (comment) => {
  return isAuthenticated.value && (
    comment.author_id === userStore.user?.id ||
    userStore.user?.role === 'admin'
  )
}

const handleDeleteComment = async (commentId) => {
  try {
    await ElMessageBox.confirm('确定要删除这条评论吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await commentApi.delete(commentId)
    ElMessage.success('评论已删除')
    await fetchComments(painting.value.id)
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const showReplyForm = (commentId) => {
  replyFormVisible.value[commentId] = true
}

const hideReplyForm = (commentId) => {
  replyFormVisible.value[commentId] = false
  replyContent.value[commentId] = ''
}

const submitReply = async (commentId) => {
  if (!replyContent.value[commentId]?.trim()) {
    ElMessage.warning('回复内容不能为空')
    return
  }

  submittingReply.value[commentId] = true
  try {
    await commentReplyApi.create(commentId, replyContent.value[commentId])
    ElMessage.success('回复成功')
    replyContent.value[commentId] = ''
    replyFormVisible.value[commentId] = false
    await fetchComments(painting.value.id)
  } catch (error) {
    ElMessage.error('回复失败')
  } finally {
    submittingReply.value[commentId] = false
  }
}

const canDeleteReply = (reply) => {
  return isAuthenticated.value && (
    reply.author_id === userStore.user?.id ||
    userStore.user?.role === 'admin'
  )
}

const handleDeleteReply = async (replyId, commentId) => {
  try {
    await ElMessageBox.confirm('确定要删除这条回复吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await commentReplyApi.delete(replyId)
    ElMessage.success('回复已删除')
    await fetchComments(painting.value.id)
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const handleCommentLike = async (comment) => {
  if (!isAuthenticated.value) {
    ElMessage.warning('请先登录')
    return
  }

  try {
    if (comment.is_liked) {
      await commentLikeApi.unlike(comment.id)
      comment.is_liked = false
      comment.like_count--
    } else {
      await commentLikeApi.like(comment.id)
      comment.is_liked = true
      comment.like_count++
    }
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

// ====== 动态星空背景 ======
const starCanvas = ref(null)
let starAnimId = null
let starCtx = null
let stars = []
let shootingStars = []

function initStars() {
  const canvas = starCanvas.value
  if (!canvas) return
  const rect = canvas.parentElement.getBoundingClientRect()
  canvas.width = rect.width
  canvas.height = rect.height

  starCtx = canvas.getContext('2d')
  stars = []

  const count = Math.floor((canvas.width * canvas.height) / 3000)
  for (let i = 0; i < count; i++) {
    stars.push({
      x: Math.random() * canvas.width,
      y: Math.random() * canvas.height,
      radius: Math.random() * 1.8 + 0.3,
      alpha: Math.random() * 0.8 + 0.2,
      twinkleSpeed: Math.random() * 0.02 + 0.005,
      twinklePhase: Math.random() * Math.PI * 2,
      color: Math.random() < 0.7 ? '#c8e6ff' : (Math.random() < 0.5 ? '#e0f0ff' : '#a0d4ff')
    })
  }
}

function spawnShootingStar() {
  const canvas = starCanvas.value
  if (!canvas) return
  shootingStars.push({
    x: Math.random() * canvas.width * 0.8,
    y: Math.random() * canvas.height * 0.3,
    length: Math.random() * 80 + 40,
    speed: Math.random() * 4 + 3,
    angle: Math.PI / 4 + (Math.random() - 0.5) * 0.3,
    alpha: 1,
    life: 0
  })
}

function drawStars(time) {
  if (!starCtx || !starCanvas.value) return
  const canvas = starCanvas.value
  const w = canvas.width
  const h = canvas.height

  // 浅蓝色渐变背景
  const grad = starCtx.createLinearGradient(0, 0, 0, h)
  grad.addColorStop(0, '#0b1a2e')
  grad.addColorStop(0.4, '#0f2847')
  grad.addColorStop(0.7, '#132f52')
  grad.addColorStop(1, '#0a1628')
  starCtx.fillStyle = grad
  starCtx.fillRect(0, 0, w, h)

  // 绘制星星
  stars.forEach(star => {
    const twinkle = Math.sin(time * star.twinkleSpeed + star.twinklePhase)
    const alpha = star.alpha * (0.6 + 0.4 * twinkle)
    starCtx.beginPath()
    starCtx.arc(star.x, star.y, star.radius, 0, Math.PI * 2)
    starCtx.fillStyle = star.color
    starCtx.globalAlpha = Math.max(0, alpha)
    starCtx.fill()

    // 较大星星加光晕
    if (star.radius > 1.2) {
      starCtx.beginPath()
      starCtx.arc(star.x, star.y, star.radius * 3, 0, Math.PI * 2)
      starCtx.fillStyle = star.color
      starCtx.globalAlpha = Math.max(0, alpha * 0.1)
      starCtx.fill()
    }
  })
  starCtx.globalAlpha = 1.0

  // 绘制流星
  shootingStars.forEach((ss, idx) => {
    ss.x += Math.cos(ss.angle) * ss.speed
    ss.y += Math.sin(ss.angle) * ss.speed
    ss.life++
    ss.alpha = Math.max(0, 1 - ss.life / 60)

    if (ss.alpha <= 0) {
      shootingStars.splice(idx, 1)
      return
    }

    const tailX = ss.x - Math.cos(ss.angle) * ss.length
    const tailY = ss.y - Math.sin(ss.angle) * ss.length

    const gradient = starCtx.createLinearGradient(tailX, tailY, ss.x, ss.y)
    gradient.addColorStop(0, 'rgba(200, 230, 255, 0)')
    gradient.addColorStop(1, `rgba(200, 230, 255, ${ss.alpha})`)

    starCtx.beginPath()
    starCtx.moveTo(tailX, tailY)
    starCtx.lineTo(ss.x, ss.y)
    starCtx.strokeStyle = gradient
    starCtx.lineWidth = 1.5
    starCtx.stroke()

    // 流星头部光点
    starCtx.beginPath()
    starCtx.arc(ss.x, ss.y, 2, 0, Math.PI * 2)
    starCtx.fillStyle = `rgba(220, 240, 255, ${ss.alpha})`
    starCtx.fill()
  })

  // 随机生成流星
  if (Math.random() < 0.008) {
    spawnShootingStar()
  }

  starAnimId = requestAnimationFrame(() => drawStars(time + 1))
}

onMounted(() => {
  initStars()
  drawStars(0)
  window.addEventListener('resize', initStars)
})

onBeforeUnmount(() => {
  if (starAnimId) cancelAnimationFrame(starAnimId)
  window.removeEventListener('resize', initStars)
})
</script>

<style scoped>
.painting-detail {
  padding: 20px 0;
  position: relative;
  border-radius: 16px;
  overflow: hidden;
  min-height: 80vh;
}

.star-canvas {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 0;
  pointer-events: none;
}

.detail-content-wrapper {
  position: relative;
  z-index: 1;
}

.detail-card {
  margin-bottom: 20px;
  background: rgba(15, 30, 60, 0.75) !important;
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid rgba(100, 160, 220, 0.2) !important;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.05);
  color: #e0eaff;
}

.detail-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.detail-header h1 {
  font-size: 28px;
  color: #e8f4ff;
}

.action-buttons {
  display: flex;
  gap: 10px;
}

.detail-content {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 30px;
}

.image-section img {
  width: 100%;
  border-radius: 8px;
}

.info-section {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.meta-info {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.view-count, .create-time {
  display: flex;
  align-items: center;
  gap: 4px;
  color: #7a9ab8;
  font-size: 14px;
}

.description h3, .tags h3, .author-info h3, .netdisk-info h3 {
  font-size: 18px;
  color: #c8ddef;
  margin-bottom: 12px;
}

.description p {
  line-height: 1.8;
  color: #a0c0e0;
}

.author-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  background: rgba(20, 40, 70, 0.5);
  border-radius: 8px;
}

.author-details {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.author-name {
  font-weight: 600;
  color: #c8ddef;
}

.author-bio {
  font-size: 14px;
  color: #7a9ab8;
}

.netdisk-card {
  padding: 16px;
  background: #f0f9eb;
  border-radius: 8px;
  border: 1px solid #e1f3d8;
}

.netdisk-link {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.netdisk-link a {
  color: #409eff;
  word-break: break-all;
  text-decoration: none;
}

.netdisk-link a:hover {
  text-decoration: underline;
}

.netdisk-key {
  display: flex;
  align-items: center;
  gap: 8px;
}

.key-label {
  font-size: 14px;
  color: #a0c0e0;
}

.key-tag {
  font-weight: 600;
  letter-spacing: 2px;
}

.comments-section {
  padding: 24px;
  background: rgba(10, 18, 40, 0.85) !important;
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 2px solid rgba(100, 180, 255, 0.15) !important;
  border-radius: 4px !important;
  box-shadow:
    0 4px 0 rgba(0, 0, 0, 0.4),
    0 6px 20px rgba(0, 0, 0, 0.3),
    inset 0 1px 0 rgba(140, 200, 255, 0.08);
  color: #e0eaff;
  position: relative;
}

/* 评论区像素装饰角 */
.comments-section::before {
  content: '';
  position: absolute;
  top: -1px;
  left: -1px;
  width: 12px;
  height: 12px;
  border-top: 3px solid #00d2ff;
  border-left: 3px solid #00d2ff;
  pointer-events: none;
  image-rendering: pixelated;
}

.comments-section::after {
  content: '';
  position: absolute;
  bottom: -1px;
  right: -1px;
  width: 12px;
  height: 12px;
  border-bottom: 3px solid #8b5cf6;
  border-right: 3px solid #8b5cf6;
  pointer-events: none;
  image-rendering: pixelated;
}

.comments-section h3 {
  margin-bottom: 20px;
  font-size: 20px;
  color: #e8f4ff;
  text-shadow: 0 0 8px rgba(0, 210, 255, 0.3);
  letter-spacing: 2px;
  padding-bottom: 12px;
  border-bottom: 2px solid rgba(0, 210, 255, 0.15);
  position: relative;
}

.comments-section h3::after {
  content: '◆';
  position: absolute;
  right: 0;
  top: 50%;
  transform: translateY(-50%);
  font-size: 10px;
  color: rgba(0, 210, 255, 0.3);
}

/* 评论输入框区域 */
.comment-form {
  margin-bottom: 30px;
  padding: 16px;
  background: rgba(8, 16, 36, 0.6);
  border: 2px solid rgba(0, 210, 255, 0.1);
  border-radius: 4px;
  position: relative;
}

.comment-form::before {
  content: '▼ INPUT';
  position: absolute;
  top: -10px;
  left: 12px;
  font-family: var(--font-pixel);
  font-size: 10px;
  color: rgba(0, 210, 255, 0.5);
  background: rgba(10, 18, 40, 0.9);
  padding: 0 6px;
  letter-spacing: 1px;
}

/* 评论输入框样式覆盖 */
.comment-form :deep(.el-textarea__inner) {
  background: rgba(5, 12, 30, 0.8) !important;
  border: 2px solid rgba(100, 180, 255, 0.15) !important;
  border-radius: 4px !important;
  color: #c8e6ff !important;
  font-family: var(--font-pixel) !important;
  font-size: 14px !important;
  letter-spacing: 0.5px;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.3);
  transition: border-color 0.2s, box-shadow 0.2s;
}

.comment-form :deep(.el-textarea__inner):focus {
  border-color: rgba(0, 210, 255, 0.4) !important;
  box-shadow:
    inset 0 2px 4px rgba(0, 0, 0, 0.3),
    0 0 8px rgba(0, 210, 255, 0.15) !important;
}

.comment-form :deep(.el-textarea__inner::placeholder) {
  color: rgba(100, 160, 220, 0.4) !important;
}

/* 发表按钮 */
.comment-form :deep(.el-button--primary) {
  background: linear-gradient(135deg, #8b5cf6, #6d28d9) !important;
  border: 2px solid rgba(139, 92, 246, 0.5) !important;
  border-radius: 4px !important;
  font-family: var(--font-pixel) !important;
  letter-spacing: 1px;
  box-shadow: 0 3px 0 rgba(80, 30, 160, 0.5);
  transition: all 0.15s;
}

.comment-form :deep(.el-button--primary:hover) {
  background: linear-gradient(135deg, #7c3aed, #5b21b6) !important;
  box-shadow: 0 1px 0 rgba(80, 30, 160, 0.5);
  transform: translateY(2px);
}

.comment-form :deep(.el-button--primary:active) {
  transform: translateY(3px);
  box-shadow: 0 0px 0 rgba(80, 30, 160, 0.5);
}

/* 登录提示 */
.login-tip {
  margin-bottom: 30px;
  padding: 16px;
  background: rgba(8, 16, 36, 0.6);
  border: 2px dashed rgba(100, 180, 255, 0.15);
  border-radius: 4px;
  text-align: center;
}

.login-tip :deep(.el-alert) {
  background: transparent !important;
  border: none !important;
}

.login-tip :deep(.el-alert__title) {
  font-family: var(--font-pixel);
  color: #5a7a98;
  letter-spacing: 1px;
}

/* 评论列表 */
.comments-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* 单条评论 - 像素对话框风格 */
.comment-item {
  display: flex;
  gap: 12px;
  padding: 16px;
  background: rgba(12, 24, 50, 0.6);
  border: 2px solid rgba(100, 180, 255, 0.08);
  border-radius: 4px;
  position: relative;
  transition: border-color 0.2s, background 0.2s;
}

.comment-item:hover {
  border-color: rgba(0, 210, 255, 0.2);
  background: rgba(15, 30, 60, 0.7);
}

/* 评论头像 - 像素风 */
.comment-item :deep(.el-avatar) {
  border: 2px solid rgba(0, 210, 255, 0.3);
  border-radius: 4px !important;
  background: rgba(10, 20, 45, 0.8);
  image-rendering: pixelated;
  box-shadow: 0 2px 0 rgba(0, 0, 0, 0.3);
  flex-shrink: 0;
}

.comment-content {
  flex: 1;
  min-width: 0;
}

.comment-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}

.comment-author-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.comment-author {
  font-weight: 600;
  color: #e8f4ff;
  text-shadow: 0 0 4px rgba(0, 210, 255, 0.2);
  letter-spacing: 1px;
}

.role-tag {
  font-size: 10px;
  border-radius: 2px !important;
  letter-spacing: 1px;
}

.comment-meta {
  display: flex;
  align-items: center;
  gap: 12px;
}

.comment-time {
  font-size: 11px;
  color: #4a6a88;
  letter-spacing: 0.5px;
}

/* 评论正文 */
.comment-text {
  line-height: 1.7;
  color: #a0c8e8;
  margin-bottom: 4px;
  letter-spacing: 0.5px;
}

.comment-author-bio {
  font-size: 11px;
  color: #4a6a88;
  line-height: 1.4;
  margin-top: 4px;
  font-style: italic;
}

/* 评论操作栏 - 像素按钮组 */
.comment-actions {
  display: flex;
  gap: 4px;
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px solid rgba(0, 210, 255, 0.1);
}

.comment-actions :deep(.el-button) {
  font-family: var(--font-pixel) !important;
  font-size: 12px !important;
  color: #5a8aaa !important;
  padding: 4px 10px !important;
  border-radius: 2px !important;
  transition: all 0.15s;
  letter-spacing: 0.5px;
}

.comment-actions :deep(.el-button:hover) {
  color: #00d2ff !important;
  background: rgba(0, 210, 255, 0.08) !important;
}

.comment-actions :deep(.el-button.is-link.is-liked),
.comment-actions :deep(.el-button--primary) {
  color: #8b5cf6 !important;
}

/* 追评输入框 */
.reply-form {
  margin-top: 12px;
  padding: 12px;
  background: rgba(8, 16, 36, 0.7);
  border-radius: 4px;
  border: 2px solid rgba(139, 92, 246, 0.15);
  position: relative;
}

.reply-form::before {
  content: '► REPLY';
  position: absolute;
  top: -9px;
  left: 10px;
  font-family: var(--font-pixel);
  font-size: 9px;
  color: rgba(139, 92, 246, 0.5);
  background: rgba(12, 24, 50, 0.9);
  padding: 0 4px;
  letter-spacing: 1px;
}

.reply-form :deep(.el-textarea__inner) {
  background: rgba(5, 12, 30, 0.8) !important;
  border: 2px solid rgba(139, 92, 246, 0.12) !important;
  border-radius: 4px !important;
  color: #c8e6ff !important;
  font-family: var(--font-pixel) !important;
  font-size: 13px !important;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.3);
}

.reply-form :deep(.el-textarea__inner):focus {
  border-color: rgba(139, 92, 246, 0.35) !important;
  box-shadow:
    inset 0 2px 4px rgba(0, 0, 0, 0.3),
    0 0 8px rgba(139, 92, 246, 0.12) !important;
}

.reply-form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 8px;
}

.reply-form-actions :deep(.el-button--primary) {
  background: linear-gradient(135deg, #8b5cf6, #6d28d9) !important;
  border: 2px solid rgba(139, 92, 246, 0.4) !important;
  border-radius: 4px !important;
  font-family: var(--font-pixel) !important;
  box-shadow: 0 2px 0 rgba(80, 30, 160, 0.4);
  letter-spacing: 1px;
}

.reply-form-actions :deep(.el-button:not(.el-button--primary)) {
  background: rgba(20, 40, 70, 0.5) !important;
  border: 2px solid rgba(100, 180, 255, 0.12) !important;
  border-radius: 4px !important;
  color: #5a8aaa !important;
  font-family: var(--font-pixel) !important;
  box-shadow: 0 2px 0 rgba(0, 0, 0, 0.2);
}

/* 追评列表 */
.replies-list {
  margin-top: 12px;
  padding-left: 16px;
  border-left: 3px solid rgba(0, 210, 255, 0.15);
}

.reply-item {
  display: flex;
  gap: 8px;
  padding: 10px 0;
  border-bottom: 1px solid rgba(100, 180, 255, 0.08);
}

.reply-item:last-child {
  border-bottom: none;
}

/* 追评头像 */
.reply-item :deep(.el-avatar) {
  border: 2px solid rgba(139, 92, 246, 0.25);
  border-radius: 4px !important;
  background: rgba(10, 20, 45, 0.8);
  image-rendering: pixelated;
  flex-shrink: 0;
}

.reply-content {
  flex: 1;
  min-width: 0;
}

.reply-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
  flex-wrap: wrap;
}

.reply-author {
  font-weight: 600;
  font-size: 13px;
  color: #c8ddef;
  letter-spacing: 0.5px;
}

.reply-time {
  font-size: 10px;
  color: #4a6a88;
  letter-spacing: 0.5px;
}

.reply-text {
  font-size: 13px;
  line-height: 1.6;
  color: #90b8d8;
  letter-spacing: 0.5px;
}
</style>
