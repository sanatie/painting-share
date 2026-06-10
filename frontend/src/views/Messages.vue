<template>
  <div class="messages-page">
    <div class="page-header">
      <h1>消息通知</h1>
      <el-button v-if="unreadCount > 0" type="primary" plain size="small" @click="markAllRead">全部已读</el-button>
    </div>
    <div v-if="loading" class="loading-wrap"><el-icon class="is-loading"><Loading /></el-icon> 加载中...</div>
    <el-empty v-else-if="!items.length" description="暂无消息" />
    <div v-else class="msg-list">
      <div v-for="msg in items" :key="msg.id" class="msg-item" :class="{ unread: !msg.is_read }" @click="goTarget(msg)">
        <div class="msg-avatar">
          <img v-if="msg.from_user?.avatar_url" :src="msg.from_user.avatar_url" />
          <span v-else class="avatar-text">{{ msg.from_user?.username?.charAt(0)?.toUpperCase() || '?' }}</span>
        </div>
        <div class="msg-body">
          <div class="msg-top">
            <span class="msg-user">{{ msg.from_user?.username || '系统' }}</span>
            <span class="msg-time">{{ formatDate(msg.created_at) }}</span>
          </div>
          <div class="msg-text">
            <span v-if="msg.type==='comment'">评论了你的作品《{{ msg.target_title }}》</span>
            <span v-else-if="msg.type==='like'">赞了你的作品《{{ msg.target_title }}》</span>
            <span v-else-if="msg.type==='favorite'">收藏了你的作品《{{ msg.target_title }}》</span>
            <span v-else>{{ msg.content }}</span>
          </div>
          <div v-if="msg.content && msg.type==='comment'" class="msg-preview">"{{ msg.content }}"</div>
        </div>
        <div v-if="!msg.is_read" class="msg-dot"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import request from '@/api/request'
import { ElMessage } from 'element-plus'
import { Loading } from '@element-plus/icons-vue'

const router = useRouter()
const items = ref([])
const loading = ref(false)
const unreadCount = ref(0)

function formatDate(d) {
  if (!d) return ''
  const dt = new Date(d), now = new Date(), diff = now - dt
  if (diff < 6e4) return '刚刚'
  if (diff < 36e5) return Math.floor(diff/6e4)+'分钟前'
  if (diff < 864e5) return Math.floor(diff/36e5)+'小时前'
  if (diff < 6048e5) return Math.floor(diff/864e5)+'天前'
  return dt.toLocaleDateString()
}

const fetchData = async () => {
  loading.value = true
  try {
    const [list, count] = await Promise.all([
      request.get('/notifications/list'),
      request.get('/notifications/unread-count')
    ])
    items.value = list || []
    unreadCount.value = count?.count || 0
  } catch { ElMessage.error('加载失败') }
  finally { loading.value = false }
}

const markAllRead = async () => {
  try {
    await request.put('/notifications/read-all')
    items.value.forEach(m => m.is_read = true)
    unreadCount.value = 0
    ElMessage.success('已全部标为已读')
  } catch {}
}

const goTarget = async (msg) => {
  if (!msg.is_read) {
    try { await request.put(`/notifications/${msg.id}/read`); msg.is_read = true; unreadCount.value = Math.max(0, unreadCount.value-1) } catch {}
  }
  if (msg.target_type==='painting' && msg.target_id) router.push(`/paintings/${msg.target_id}`)
  else if (msg.target_type==='video' && msg.target_id) router.push(`/videos/${msg.target_id}`)
}

onMounted(fetchData)
</script>

<style scoped>
.messages-page { max-width: 700px; margin: 0 auto; padding: 24px; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 28px; }
.page-header h1 { font-size: 36px; font-weight: 800; color: #fff; text-shadow: 0 0 20px rgba(138,43,226,0.5); }
.msg-list { display: flex; flex-direction: column; gap: 8px; }
.msg-item { display: flex; align-items: flex-start; gap: 12px; padding: 14px 16px; background: rgba(26,26,46,0.85); border: 1px solid #2a2a45; border-radius: 10px; cursor: pointer; transition: all 0.2s; }
.msg-item:hover { border-color: #5a4a8a; background: rgba(42,31,74,0.7); }
.msg-item.unread { border-left: 3px solid #8b5cf6; background: rgba(42,31,74,0.6); }
.msg-avatar { width: 40px; height: 40px; border-radius: 50%; background: #2a2a45; flex-shrink: 0; display: flex; align-items: center; justify-content: center; border: 2px solid #3a3a55; overflow: hidden; }
.msg-avatar img { width: 100%; height: 100%; object-fit: cover; }
.avatar-text { color: #c8b8ff; font-weight: 700; font-size: 16px; }
.msg-body { flex: 1; min-width: 0; }
.msg-top { display: flex; justify-content: space-between; margin-bottom: 4px; }
.msg-user { font-weight: 700; color: #c8b8ff; font-size: 14px; }
.msg-time { font-size: 12px; color: #5a6a88; }
.msg-text { font-size: 13px; color: #8a9ab8; }
.msg-preview { font-size: 13px; color: #6a7a98; font-style: italic; margin-top: 4px; padding-left: 8px; border-left: 2px solid #3a3a55; }
.msg-dot { width: 8px; height: 8px; border-radius: 50%; background: #8b5cf6; flex-shrink: 0; margin-top: 16px; box-shadow: 0 0 8px rgba(139,92,246,0.5); }
.loading-wrap { text-align: center; padding: 60px 0; color: #999; }
</style>