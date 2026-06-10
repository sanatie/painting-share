<template>
  <div class="support-admin">
    <!-- 左侧 Sidebar -->
    <div class="conversation-sidebar">
      <!-- Tab 切换 -->
      <div class="sidebar-tabs">
        <div
          :class="['sidebar-tab', { active: activeTab === 'chat' }]"
          @click="activeTab = 'chat'"
        >
          <el-icon><ChatDotRound /></el-icon>
          客服对话
        </div>
        <div
          :class="['sidebar-tab', { active: activeTab === 'review' }]"
          @click="activeTab = 'review'"
        >
          <el-icon><View /></el-icon>
          内容审核
        </div>
      </div>

      <!-- ===== 客服对话面板 ===== -->
      <template v-if="activeTab === 'chat'">
        <div class="sidebar-header">
          <h2>客服工作台</h2>
          <div class="header-stats">
            <span class="stat-item">
              <el-icon><ChatDotRound /></el-icon>
              {{ conversations.length }} 个对话
            </span>
          </div>
        </div>

        <div class="search-box">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索用户..."
            prefix-icon="Search"
            clearable
          />
        </div>

        <div class="conversation-list" v-loading="loadingConversations">
          <div
            v-for="conv in filteredConversations"
            :key="conv.user_id"
            :class="['conversation-item', { active: selectedUserId === conv.user_id }]"
            @click="selectConversation(conv)"
          >
            <div class="conv-avatar">
              {{ conv.username?.charAt(0)?.toUpperCase() || 'U' }}
            </div>
            <div class="conv-info">
              <div class="conv-name">{{ conv.username }}</div>
              <div class="conv-email">{{ conv.email }}</div>
              <div class="conv-meta">
                <span class="conv-time">{{ formatTime(conv.last_message_time) }}</span>
                <span class="conv-count">{{ conv.message_count }} 条消息</span>
              </div>
            </div>
            <div class="conv-badge" v-if="conv.unread_count > 0">
              {{ conv.unread_count }}
            </div>
          </div>

          <div v-if="filteredConversations.length === 0" class="empty-list">
            <el-icon><ChatLineRound /></el-icon>
            <p>暂无对话</p>
          </div>
        </div>
      </template>

      <!-- ===== 内容审核面板 ===== -->
      <template v-if="activeTab === 'review'">
        <div class="review-sidebar-header">
          <h2>内容审核</h2>
        </div>

        <!-- 内容类型切换 -->
        <div class="review-type-tabs">
          <div
            :class="['review-type-tab', { active: reviewType === 'video' }]"
            @click="switchReviewType('video')"
          >
            <el-icon><VideoCamera /></el-icon>
            视频
          </div>
          <div
            :class="['review-type-tab', { active: reviewType === 'painting' }]"
            @click="switchReviewType('painting')"
          >
            <el-icon><Picture /></el-icon>
            画作
          </div>
        </div>

        <!-- 状态筛选 -->
        <div class="review-status-filter">
          <div
            v-for="status in reviewStatuses"
            :key="status.value"
            :class="['review-status-btn', { active: reviewStatus === status.value }]"
            @click="switchReviewStatus(status.value)"
          >
            <span class="status-dot" :style="{ background: status.color }"></span>
            {{ status.label }}
            <span v-if="statusCounts[status.value] !== undefined" class="status-count">
              {{ statusCounts[status.value] }}
            </span>
          </div>
        </div>

        <!-- 审核列表 -->
        <div class="review-list" v-loading="loadingReview">
          <div
            v-for="item in reviewList"
            :key="item.id"
            :class="['review-item', { active: selectedReviewId === item.id }]"
            @click="selectReviewItem(item)"
          >
            <div class="review-cover">
              <img
                :src="getImageUrl(item.cover_url || item.image_url)"
                alt="cover"
                @error="$event.target.src = '/default-cover.svg'"
              />
              <div v-if="reviewType === 'video'" class="video-icon">
                <el-icon><VideoPlay /></el-icon>
              </div>
            </div>
            <div class="review-info">
              <div class="review-title">{{ item.title || '未命名' }}</div>
              <div class="review-author">@{{ item.author_name || item.owner_name || item.owner?.username || item.user?.username || item.author?.username || '未知用户' }}</div>
              <div class="review-meta">
                <el-tag
                  :type="getStatusType(item.status)"
                  size="small"
                  class="review-status-tag"
                  effect="dark"
                >
                  {{ getStatusLabel(item.status) }}
                </el-tag>
                <span class="review-time">{{ formatTime(item.created_at) }}</span>
              </div>
            </div>
        </div>

          <div v-if="reviewList.length === 0 && !loadingReview" class="empty-list">
            <el-icon><View /></el-icon>
            <p>暂无{{ getReviewTypeLabel() }}内容</p>
          </div>
        </div>
      </template>
    </div>

    <!-- 右侧区域 -->
    <div class="chat-area" v-if="activeTab === 'chat' && selectedUserId">
      <!-- 原有聊天区域 -->
      <div class="chat-header">
        <div class="header-user">
          <div class="header-avatar">
            {{ selectedUser?.username?.charAt(0)?.toUpperCase() || 'U' }}
          </div>
          <div class="header-info">
            <h3>{{ selectedUser?.username }}</h3>
            <span class="header-email">{{ selectedUser?.email }}</span>
          </div>
        </div>
        <div class="header-actions">
          <el-button text @click="refreshMessages" aria-label="刷新消息" title="刷新消息">
            <el-icon><Refresh /></el-icon>
          </el-button>
        </div>
      </div>

      <div class="chat-messages" ref="messagesContainer" @scroll="handleScroll">
        <div v-if="loadingMessages" class="loading-messages">
          <el-icon class="loading-icon"><Loading /></el-icon>
          加载消息中...
        </div>

        <div
          v-for="(group, index) in messageGroups"
          :key="index"
          class="message-group"
        >
          <div class="time-divider">
            <span>{{ group.time }}</span>
          </div>

          <div
            v-for="message in group.messages"
            :key="message.id"
            :class="['message-item', message.sender]"
          >
            <!-- 用户消息（左侧） -->
            <template v-if="message.sender === 'user'">
              <div class="avatar user-avatar">
                {{ selectedUser?.username?.charAt(0)?.toUpperCase() || 'U' }}
              </div>
              <div class="message-content">
                <div class="message-bubble user-bubble">
                  <div v-if="message.message_type === 'emoji'" class="emoji-message">
                    {{ message.message_content }}
                  </div>
                  <div v-else class="text-message" v-html="formatMessage(message.message_content)"></div>
                </div>
              </div>
            </template>

            <!-- 客服消息（右侧） -->
            <template v-else>
              <div class="message-content support-content">
                <div class="message-status">
                  <span v-if="message.sending" class="sending-icon">
                    <el-icon><Loading /></el-icon>
                  </span>
                  <span v-else class="read-status">已发送</span>
                </div>
                <div class="message-bubble support-bubble">
                  <div v-if="message.message_type === 'emoji'" class="emoji-message">
                    {{ message.message_content }}
                  </div>
                  <div v-else class="text-message" v-html="formatMessage(message.message_content)"></div>
                </div>
              </div>
              <div class="avatar support-avatar">
                <el-icon><Service /></el-icon>
              </div>
            </template>
          </div>
        </div>

        <div v-if="showNewMessageTip" class="new-message-tip" @click="scrollToBottom">
          <el-icon><ArrowDown /></el-icon>
          新消息
        </div>
      </div>

      <!-- 快捷回复栏 -->
      <div class="quick-reply-bar">
        <div
          v-for="reply in quickReplies.slice(0, 5)"
          :key="reply.id"
          class="quick-reply-chip"
          @click="sendQuickReply(reply)"
        >
          {{ reply.content }}
        </div>
      </div>

      <!-- 输入区域 -->
      <div class="chat-input-area">
        <div class="input-toolbar">
          <el-popover placement="top" :width="280" trigger="click">
            <template #reference>
              <el-button text class="tool-btn" aria-label="表情" title="表情">
                <el-icon><ChatLineRound /></el-icon>
              </el-button>
            </template>
            <div class="emoji-picker">
              <div
                v-for="emoji in emojis"
                :key="emoji.id"
                class="emoji-item"
                @click="sendEmoji(emoji)"
                :title="emoji.name"
              >
                {{ emoji.emoji }}
              </div>
            </div>
          </el-popover>
        </div>

        <div class="input-box">
          <el-input
            v-model="newMessage"
            type="textarea"
            :rows="2"
            placeholder="输入消息..."
            resize="none"
            @keydown.enter.exact.prevent="sendMessage"
            :disabled="sending"
            ref="inputRef"
          />
          <el-button
            type="primary"
            class="send-btn"
            @click="sendMessage"
            :loading="sending"
            :disabled="!newMessage.trim()"
            aria-label="发送消息"
            title="发送消息"
          >
            <el-icon><Promotion /></el-icon>
          </el-button>
        </div>
      </div>
    </div>

    <!-- 审核详情区域 -->
    <div class="chat-area review-detail-area" v-else-if="activeTab === 'review' && selectedReviewItem">
      <div class="review-detail-header">
        <h3>{{ selectedReviewItem.title || '未命名' }}</h3>
        <el-tag
          :type="getStatusType(selectedReviewItem.status)"
          size="small"
          effect="dark"
        >
          {{ getStatusLabel(selectedReviewItem.status) }}
        </el-tag>
      </div>

      <div class="review-detail-content">
        <!-- 封面/视频预览 -->
        <div class="review-media" @click="handleMediaClick">
          <img
            :src="getImageUrl(selectedReviewItem.cover_url || selectedReviewItem.image_url)"
            alt="cover"
            @error="$event.target.src = '/default-cover.svg'"
          />
          <div v-if="reviewType === 'video'" class="play-overlay">
            <el-icon><VideoPlay /></el-icon>
            <span>点击预览视频</span>
          </div>
        </div>

        <!-- 快捷审核操作栏 -->
        <div class="quick-review-bar" v-if="selectedReviewItem && selectedReviewItem.status === 'pending'">
          <div class="quick-bar-label">审核操作</div>
          <button
            class="quick-review-approve"
            :disabled="reviewActionLoading"
            @click="handleReviewAction('active')"
          >
            <el-icon><Check /></el-icon>
            <span>通过审核</span>
          </button>
          <button
            class="quick-review-reject"
            :disabled="reviewActionLoading"
            @click="handleReviewAction('banned')"
          >
            <el-icon><CircleClose /></el-icon>
            <span>拒绝并封禁</span>
          </button>
        </div>

        <!-- 信息卡片 -->
        <div class="review-info-cards">
          <div class="info-card">
            <div class="info-label">作者</div>
            <div class="info-value">@{{ selectedReviewItem.author_name || selectedReviewItem.owner_name || selectedReviewItem.owner?.username || selectedReviewItem.user?.username || selectedReviewItem.author?.username || '未知用户' }}</div>
          </div>
          <div class="info-card">
            <div class="info-label">提交时间</div>
            <div class="info-value">{{ formatTime(selectedReviewItem.created_at) }}</div>
          </div>
          <div class="info-card">
            <div class="info-label">内容类型</div>
            <div class="info-value">{{ reviewType === 'video' ? '视频' : '画作' }}</div>
          </div>
          <div class="info-card" v-if="selectedReviewItem.description">
            <div class="info-label">描述</div>
            <div class="info-value description">{{ selectedReviewItem.description }}</div>
          </div>
        </div>

        <!-- 操作按钮 -->
        <div class="review-actions" v-if="selectedReviewItem && selectedReviewItem.status === 'pending'">
          <el-button
            type="success"
            class="pixel-btn approve-btn"
            @click="handleReviewAction('active')"
            :loading="reviewActionLoading"
          >
            <el-icon><Check /></el-icon>
            通过审核
          </el-button>
          <el-button
            type="danger"
            class="pixel-btn ban-btn"
            @click="handleReviewAction('banned')"
            :loading="reviewActionLoading"
          >
            <el-icon><CircleClose /></el-icon>
            封禁内容
          </el-button>
        </div>

        <div class="review-actions" v-else-if="selectedReviewItem">
          <el-button
            v-if="selectedReviewItem.status === 'banned'"
            type="success"
            class="pixel-btn approve-btn"
            @click="handleReviewAction('active')"
            :loading="reviewActionLoading"
          >
            <el-icon><Check /></el-icon>
            解除封禁
          </el-button>
          <el-button
            v-if="selectedReviewItem.status === 'active'"
            type="warning"
            class="pixel-btn ban-btn"
            @click="handleReviewAction('banned')"
            :loading="reviewActionLoading"
          >
            <el-icon><CircleClose /></el-icon>
            改为封禁
          </el-button>
        </div>

        <!-- 管理员删除按钮 -->
        <div class="review-admin-actions" v-if="isAdmin">
          <el-divider content-position="center">
            <span class="admin-divider-text">管理员操作</span>
          </el-divider>
          <el-button
            type="danger"
            plain
            class="pixel-btn delete-btn"
            @click="handleDeleteItem"
            :loading="deleteLoading"
          >
            <el-icon><Delete /></el-icon>
            删除内容
          </el-button>
        </div>
      </div>
    </div>

    <!-- 空状态 -->
    <div class="chat-area empty" v-else>
      <div class="empty-state">
        <el-icon v-if="activeTab === 'chat'"><ChatDotRound /></el-icon>
        <el-icon v-else><View /></el-icon>
        <h3>{{ activeTab === 'chat' ? '选择左侧对话开始聊天' : '选择左侧内容进行审核' }}</h3>
        <p>{{ activeTab === 'chat' ? '点击用户头像查看对话记录并回复' : '点击列表中的内容查看详情并执行操作' }}</p>
      </div>
    </div>

    <!-- 视频预览弹窗 -->
    <el-dialog
      v-model="videoPreviewVisible"
      title="视频预览"
      width="800px"
      class="video-preview-dialog"
      destroy-on-close
    >
      <div class="video-preview-container">
        <video
          v-if="selectedReviewItem?.video_url"
          :src="selectedReviewItem.video_url"
          controls
          class="preview-video"
        ></video>
        <div v-else class="video-preview-empty">
          <el-icon><VideoCamera /></el-icon>
          <p>暂无视频地址</p>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'
import {
  ChatDotRound, ChatLineRound, Service, Loading, ArrowDown,
  Promotion, Refresh, Search, View, VideoCamera, Picture,
  VideoPlay, Check, CircleClose, Delete
} from '@element-plus/icons-vue'
import { supportAdminApi, getQuickReplies, getEmojis, reviewApi } from '@/api'
import { useUserStore } from '@/stores/user'
import { ElMessage, ElMessageBox } from 'element-plus'

const userStore = useUserStore()
const isAdmin = computed(() => userStore.user?.role === 'admin')

// ========== Tab 切换 ==========
const activeTab = ref('chat')

// ========== 客服对话相关（原有） ==========
const conversations = ref([])
const selectedUserId = ref(null)
const selectedUser = ref(null)
const messages = ref([])
const newMessage = ref('')
const sending = ref(false)
const loadingConversations = ref(false)
const loadingMessages = ref(false)
const messagesContainer = ref(null)
const inputRef = ref(null)
const quickReplies = ref([])
const emojis = ref([])
const searchKeyword = ref('')
const showNewMessageTip = ref(false)
const isNearBottom = ref(true)
let pollTimer = null

const filteredConversations = computed(() => {
  if (!searchKeyword.value) return conversations.value
  const keyword = searchKeyword.value.toLowerCase()
  return conversations.value.filter(conv =>
    conv.username?.toLowerCase().includes(keyword) ||
    conv.email?.toLowerCase().includes(keyword)
  )
})

const messageGroups = computed(() => {
  const groups = []
  let currentGroup = null

  messages.value.forEach((msg) => {
    const msgTime = new Date(msg.created_at)
    const timeStr = formatTime(msgTime)

    if (!currentGroup || currentGroup.time !== timeStr) {
      currentGroup = { time: timeStr, messages: [] }
      groups.push(currentGroup)
    }
    currentGroup.messages.push(msg)
  })

  return groups
})

const formatTime = (date) => {
  if (!date) return ''
  const d = new Date(date)
  const now = new Date()
  const diff = now - d
  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)

  if (minutes < 1) return '刚刚'
  if (minutes < 60) return `${minutes}分钟前`
  if (hours < 24) return `${hours}小时前`
  if (days < 7) return `${days}天前`

  const month = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  const hour = String(d.getHours()).padStart(2, '0')
  const minute = String(d.getMinutes()).padStart(2, '0')
  return `${month}-${day} ${hour}:${minute}`
}

const formatMessage = (content) => {
  if (!content) return ''
  return content
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/\n/g, '<br>')
    .replace(/(https?:\/\/[^\s]+)/g, '<a href="$1" target="_blank" class="msg-link">$1</a>')
}

const scrollToBottom = async (smooth = false) => {
  await nextTick()
  if (messagesContainer.value) {
    messagesContainer.value.scrollTo({
      top: messagesContainer.value.scrollHeight,
      behavior: smooth ? 'smooth' : 'auto'
    })
  }
}

const checkNearBottom = () => {
  if (!messagesContainer.value) return true
  const container = messagesContainer.value
  const threshold = 100
  isNearBottom.value = container.scrollHeight - container.scrollTop - container.clientHeight < threshold
  return isNearBottom.value
}

const handleScroll = () => {
  checkNearBottom()
  if (isNearBottom.value) {
    showNewMessageTip.value = false
  }
}

const loadConversations = async () => {
  loadingConversations.value = true
  try {
    const response = await supportAdminApi.getConversations()
    conversations.value = response || []
  } catch (error) {
    console.error('加载对话列表失败:', error)
    if (error.response?.status === 403) {
      ElMessage.error('无权访问客服管理')
    } else {
      ElMessage.error('加载对话列表失败')
    }
  } finally {
    loadingConversations.value = false
  }
}

const selectConversation = async (conv) => {
  selectedUserId.value = conv.user_id
  selectedUser.value = conv
  await loadMessages()

  nextTick(() => {
    inputRef.value?.focus()
  })
}

const loadMessages = async () => {
  if (!selectedUserId.value) return
  loadingMessages.value = true
  try {
    const response = await supportAdminApi.getUserMessages(selectedUserId.value)
    messages.value = response || []
    await scrollToBottom()
  } catch (error) {
    console.error('加载消息失败:', error)
    ElMessage.error('加载消息失败')
  } finally {
    loadingMessages.value = false
  }
}

const refreshMessages = async () => {
  await loadMessages()
  ElMessage.success('已刷新')
}

const sendMessage = async () => {
  if (!newMessage.value.trim() || sending.value || !selectedUserId.value) return

  const messageContent = newMessage.value.trim()
  newMessage.value = ''

  const tempId = Date.now()
  const tempMessage = {
    id: tempId,
    message_content: messageContent,
    message_type: 'text',
    sender: 'support',
    created_at: new Date().toISOString(),
    sending: true
  }
  messages.value.push(tempMessage)
  await scrollToBottom(true)

  try {
    sending.value = true
    await supportAdminApi.sendMessageToUser(selectedUserId.value, {
      message_content: messageContent,
      message_type: 'text'
    })

    const idx = messages.value.findIndex(m => m.id === tempId)
    if (idx !== -1) {
      messages.value[idx].sending = false
    }

    await new Promise(resolve => setTimeout(resolve, 300))
    await loadMessages()
  } catch (error) {
    console.error('发送消息失败:', error)
    const idx = messages.value.findIndex(m => m.id === tempId)
    if (idx !== -1) {
      messages.value[idx].sending = false
      messages.value[idx].failed = true
    }
    ElMessage.error('发送消息失败')
  } finally {
    sending.value = false
  }
}

const sendQuickReply = async (reply) => {
  if (sending.value || !selectedUserId.value) return

  const tempId = Date.now()
  messages.value.push({
    id: tempId,
    message_content: reply.content,
    message_type: 'text',
    sender: 'support',
    created_at: new Date().toISOString(),
    sending: true
  })
  await scrollToBottom(true)

  try {
    sending.value = true
    await supportAdminApi.sendMessageToUser(selectedUserId.value, {
      message_content: reply.content,
      message_type: 'text'
    })

    const idx = messages.value.findIndex(m => m.id === tempId)
    if (idx !== -1) messages.value[idx].sending = false

    await new Promise(resolve => setTimeout(resolve, 300))
    await loadMessages()
  } catch (error) {
    const idx = messages.value.findIndex(m => m.id === tempId)
    if (idx !== -1) {
      messages.value[idx].sending = false
      messages.value[idx].failed = true
    }
    ElMessage.error('发送失败')
  } finally {
    sending.value = false
  }
}

const sendEmoji = async (emoji) => {
  if (sending.value || !selectedUserId.value) return

  const tempId = Date.now()
  messages.value.push({
    id: tempId,
    message_content: emoji.emoji,
    message_type: 'emoji',
    sender: 'support',
    created_at: new Date().toISOString(),
    sending: true
  })
  await scrollToBottom(true)

  try {
    sending.value = true
    await supportAdminApi.sendMessageToUser(selectedUserId.value, {
      message_content: emoji.emoji,
      message_type: 'emoji'
    })

    const idx = messages.value.findIndex(m => m.id === tempId)
    if (idx !== -1) messages.value[idx].sending = false

    await new Promise(resolve => setTimeout(resolve, 300))
    await loadMessages()
  } catch (error) {
    const idx = messages.value.findIndex(m => m.id === tempId)
    if (idx !== -1) {
      messages.value[idx].sending = false
      messages.value[idx].failed = true
    }
    ElMessage.error('发送表情失败')
  } finally {
    sending.value = false
  }
}

const startPolling = () => {
  pollTimer = setInterval(async () => {
    if (activeTab.value !== 'chat') return
    if (!selectedUserId.value) {
      await loadConversations()
    } else {
      try {
        const response = await supportAdminApi.getUserMessages(selectedUserId.value)
        const newMessages = response || []
        if (newMessages.length > messages.value.length) {
          messages.value = newMessages
          if (isNearBottom.value) {
            await scrollToBottom(true)
          } else {
            showNewMessageTip.value = true
          }
        }
      } catch (error) {
        console.error('轮询消息失败:', error)
      }
    }
  }, 3000)
}

const stopPolling = () => {
  if (pollTimer) {
    clearInterval(pollTimer)
    pollTimer = null
  }
}

const loadTools = async () => {
  try {
    quickReplies.value = await getQuickReplies()
  } catch (error) {
    console.error('加载快捷回复失败:', error)
  }
  try {
    emojis.value = await getEmojis()
  } catch (error) {
    console.error('加载表情失败:', error)
  }
}

// ========== 审核面板相关 ==========
const reviewType = ref('video')
const reviewStatus = ref('pending')
const reviewList = ref([])
const loadingReview = ref(false)
const selectedReviewId = ref(null)
const selectedReviewItem = ref(null)
const reviewActionLoading = ref(false)
const deleteLoading = ref(false)
const videoPreviewVisible = ref(false)
const statusCounts = ref({})

const reviewStatuses = [
  { value: 'pending', label: '待审核', color: '#feca57' },
  { value: 'active', label: '已通过', color: '#1dd1a1' },
  { value: 'banned', label: '已封禁', color: '#ff6b6b' }
]

const getStatusType = (status) => {
  const map = { pending: 'warning', active: 'success', banned: 'danger' }
  return map[status] || 'info'
}

const getStatusLabel = (status) => {
  const map = { pending: '待审核', active: '已通过', banned: '已封禁' }
  return map[status] || status
}

const getReviewTypeLabel = () => {
  return reviewType.value === 'video' ? '视频' : '画作'
}

const loadReviewList = async () => {
  loadingReview.value = true
  try {
    let response
    if (reviewType.value === 'video') {
      response = await reviewApi.getVideoReviewList(reviewStatus.value, { limit: 100 })
    } else {
      response = await reviewApi.getPaintingReviewList(reviewStatus.value, { limit: 100 })
    }
    reviewList.value = response?.items || response || []

    // 更新数量统计
    await loadStatusCounts()
  } catch (error) {
    console.error('加载审核列表失败:', error)
    ElMessage.error('加载审核列表失败')
  } finally {
    loadingReview.value = false
  }
}

const loadStatusCounts = async () => {
  try {
    const counts = {}
    for (const status of reviewStatuses) {
      let response
      if (reviewType.value === 'video') {
        response = await reviewApi.getVideoReviewList(status.value, { limit: 1 })
      } else {
        response = await reviewApi.getPaintingReviewList(status.value, { limit: 1 })
      }
      const items = response?.items || response || []
      const total = response?.total !== undefined ? response.total : items.length
      counts[status.value] = total
    }
    statusCounts.value = counts
  } catch (error) {
    console.error('加载统计失败:', error)
  }
}

const switchReviewType = (type) => {
  reviewType.value = type
  selectedReviewId.value = null
  selectedReviewItem.value = null
  loadReviewList()
}

const switchReviewStatus = (status) => {
  reviewStatus.value = status
  selectedReviewId.value = null
  selectedReviewItem.value = null
  loadReviewList()
}

const selectReviewItem = (item) => {
  selectedReviewId.value = item.id
  selectedReviewItem.value = item
}

const handleReviewAction = async (newStatus) => {
  if (!selectedReviewItem.value || reviewActionLoading.value) return

  const actionText = newStatus === 'active' ? '通过审核' : '封禁'
  try {
    await ElMessageBox.confirm(
      `确定要${actionText}该${getReviewTypeLabel()}吗？`,
      '确认操作',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }
    )
  } catch {
    return
  }

  reviewActionLoading.value = true
  try {
    if (reviewType.value === 'video') {
      await reviewApi.reviewVideo(selectedReviewItem.value.id, newStatus)
    } else {
      await reviewApi.reviewPainting(selectedReviewItem.value.id, newStatus)
    }
    ElMessage.success(`已${actionText}`)
    selectedReviewItem.value.status = newStatus
    await loadReviewList()
  } catch (error) {
    console.error('审核操作失败:', error)
    ElMessage.error('审核操作失败')
  } finally {
    reviewActionLoading.value = false
  }
}

const handleDeleteItem = async () => {
  if (!selectedReviewItem.value || deleteLoading.value) return

  try {
    await ElMessageBox.confirm(
      `确定要删除该${getReviewTypeLabel()}吗？此操作不可恢复！`,
      '危险操作',
      { confirmButtonText: '确定删除', cancelButtonText: '取消', type: 'danger' }
    )
  } catch {
    return
  }

  deleteLoading.value = true
  try {
    const { paintingApi, videoApi } = await import('@/api')
    if (reviewType.value === 'painting') {
      await paintingApi.delete(selectedReviewItem.value.id)
    } else {
      await videoApi.delete(selectedReviewItem.value.id)
    }
    ElMessage.success('已删除')
    selectedReviewId.value = null
    selectedReviewItem.value = null
    await loadReviewList()
  } catch (error) {
    console.error('删除失败:', error)
    ElMessage.error('删除失败')
  } finally {
    deleteLoading.value = false
  }
}

const handleMediaClick = () => {
  if (reviewType.value === 'video') {
    videoPreviewVisible.value = true
  }
}

// ========== 图片URL处理 ==========
const DEFAULT_COVER = '/default-cover.svg'
const getImageUrl = (url) => {
  if (!url) return DEFAULT_COVER
  if (url.startsWith('http://') || url.startsWith('https://')) return url
  // 前端本地默认图片，不拼接后端地址
  if (url.startsWith('/default-')) return url
  // 相对路径拼接后端地址
  return `http://localhost:8000${url}`
}

// ========== 生命周期 ==========
onMounted(() => {
  loadConversations()
  loadTools()
  startPolling()
})

onUnmounted(() => {
  stopPolling()
})

watch(selectedUserId, () => {
  showNewMessageTip.value = false
})

watch(activeTab, (tab) => {
  if (tab === 'review') {
    loadReviewList()
  }
})
</script>

<style scoped>
.support-admin {
  display: flex;
  height: calc(100vh - 60px);
  background: #0a0e1a;
}

/* ========== 左侧 Sidebar ========== */
.conversation-sidebar {
  width: 320px;
  background: #0f1525;
  border-right: 2px solid #1a2332;
  display: flex;
  flex-direction: column;
}

/* Tab 切换 */
.sidebar-tabs {
  display: flex;
  background: #0a0e1a;
  border-bottom: 2px solid #1a2332;
}

.sidebar-tab {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 14px 0;
  font-size: 14px;
  font-weight: 600;
  color: rgba(255, 255, 255, 0.5);
  cursor: pointer;
  transition: all 0.2s;
  position: relative;
}

.sidebar-tab:hover {
  color: rgba(255, 255, 255, 0.8);
  background: rgba(0, 229, 255, 0.05);
}

.sidebar-tab.active {
  color: #00e5ff;
  background: rgba(0, 229, 255, 0.1);
}

.sidebar-tab.active::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 20%;
  right: 20%;
  height: 3px;
  background: #00e5ff;
  box-shadow: 0 0 8px rgba(0, 229, 255, 0.6);
}

/* 原有客服样式 */
.sidebar-header {
  padding: 20px;
  border-bottom: 1px solid #1a2332;
  background: linear-gradient(135deg, #0f1525 0%, #1a2332 100%);
  color: white;
}

.sidebar-header h2 {
  margin: 0 0 8px 0;
  font-size: 18px;
  font-weight: 600;
  color: #00e5ff;
}

.header-stats {
  display: flex;
  gap: 12px;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: rgba(255, 255, 255, 0.6);
}

.search-box {
  padding: 12px;
  border-bottom: 1px solid #1a2332;
}

.search-box :deep(.el-input__wrapper) {
  background: #1a2332;
  box-shadow: inset 0 0 0 1px #2a3a4a;
}

.search-box :deep(.el-input__inner) {
  color: #fff;
}

.search-box :deep(.el-input__inner::placeholder) {
  color: rgba(255, 255, 255, 0.3);
}

.conversation-list {
  flex: 1;
  overflow-y: auto;
}

.conversation-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  cursor: pointer;
  transition: background 0.2s;
  border-bottom: 1px solid #1a2332;
}

.conversation-item:hover {
  background: rgba(0, 229, 255, 0.05);
}

.conversation-item.active {
  background: rgba(0, 229, 255, 0.1);
  border-left: 3px solid #00e5ff;
}

.conv-avatar {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background: linear-gradient(135deg, #feca57 0%, #ff9f43 100%);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  font-weight: bold;
  flex-shrink: 0;
}

.conv-info {
  flex: 1;
  min-width: 0;
}

.conv-name {
  font-size: 14px;
  font-weight: 600;
  color: #fff;
  margin-bottom: 2px;
}

.conv-email {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.4);
  margin-bottom: 4px;
}

.conv-meta {
  display: flex;
  justify-content: space-between;
  font-size: 11px;
  color: rgba(255, 255, 255, 0.4);
}

.conv-badge {
  min-width: 20px;
  height: 20px;
  border-radius: 10px;
  background: #ff6b6b;
  color: white;
  font-size: 12px;
  font-weight: bold;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 6px;
}

.empty-list {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
  color: rgba(255, 255, 255, 0.3);
}

.empty-list .el-icon {
  font-size: 48px;
  margin-bottom: 12px;
}

/* ========== 审核面板样式 ========== */
.review-sidebar-header {
  padding: 20px;
  border-bottom: 1px solid #1a2332;
  background: linear-gradient(135deg, #0f1525 0%, #1a2332 100%);
}

.review-sidebar-header h2 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #00e5ff;
}

.review-type-tabs {
  display: flex;
  background: #0a0e1a;
  border-bottom: 1px solid #1a2332;
}

.review-type-tab {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 12px 0;
  font-size: 13px;
  font-weight: 600;
  color: rgba(255, 255, 255, 0.5);
  cursor: pointer;
  transition: all 0.2s;
}

.review-type-tab:hover {
  color: rgba(255, 255, 255, 0.8);
  background: rgba(255, 107, 107, 0.05);
}

.review-type-tab.active {
  color: #ff6b6b;
  background: rgba(255, 107, 107, 0.1);
}

.review-status-filter {
  display: flex;
  padding: 12px;
  gap: 8px;
  border-bottom: 1px solid #1a2332;
  overflow-x: auto;
}

.review-status-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 6px 12px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
  color: rgba(255, 255, 255, 0.6);
  background: #1a2332;
  cursor: pointer;
  transition: all 0.2s;
  white-space: nowrap;
  border: 1px solid transparent;
}

.review-status-btn:hover {
  background: #2a3a4a;
}

.review-status-btn.active {
  background: rgba(0, 229, 255, 0.15);
  color: #00e5ff;
  border-color: rgba(0, 229, 255, 0.3);
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.status-count {
  margin-left: 2px;
  padding: 1px 6px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.1);
  font-size: 11px;
}

.review-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
}

.review-item {
  display: flex;
  gap: 12px;
  padding: 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  margin-bottom: 8px;
  background: #141d2b;
  border: 1px solid transparent;
}

.review-item:hover {
  background: #1a2332;
  border-color: rgba(0, 229, 255, 0.2);
}

.review-item.active {
  background: rgba(0, 229, 255, 0.1);
  border-color: #00e5ff;
  box-shadow: 0 0 12px rgba(0, 229, 255, 0.15);
}

/* 快捷审核操作栏 */
.quick-review-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 20px;
  margin-bottom: 16px;
  background: rgba(0, 229, 255, 0.05);
  border: 2px solid rgba(0, 229, 255, 0.15);
  border-radius: 12px;
}

.quick-bar-label {
  font-size: 14px;
  font-weight: 700;
  color: #00e5ff;
  letter-spacing: 2px;
  text-transform: uppercase;
}

.quick-review-approve,
.quick-review-reject {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  font-size: 15px;
  font-weight: 700;
  border-radius: 10px;
  cursor: pointer;
  border: none;
  flex: 1;
  justify-content: center;
  transition: all 0.2s;
}

.quick-review-approve {
  background: linear-gradient(135deg, #10b981, #059669);
  color: #fff;
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}

.quick-review-approve:hover:not(:disabled) {
  background: linear-gradient(135deg, #34d399, #10b981);
  box-shadow: 0 0 20px rgba(16, 185, 129, 0.5);
  transform: translateY(-2px);
}

.quick-review-reject {
  background: linear-gradient(135deg, #ef4444, #dc2626);
  color: #fff;
  box-shadow: 0 4px 12px rgba(239, 68, 68, 0.3);
}

.quick-review-reject:hover:not(:disabled) {
  background: linear-gradient(135deg, #f87171, #ef4444);
  box-shadow: 0 0 20px rgba(239, 68, 68, 0.5);
  transform: translateY(-2px);
}

.quick-review-approve:disabled,
.quick-review-reject:disabled {
  opacity: 0.4;
  cursor: not-allowed;
  transform: none;
}

.quick-review-approve:active,
.quick-review-reject:active {
  transform: translateY(0);
}

.review-cover {
  width: 64px;
  height: 64px;
  border-radius: 6px;
  overflow: hidden;
  flex-shrink: 0;
  position: relative;
  background: #1a2332;
}

.review-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.video-icon {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  color: rgba(255, 255, 255, 0.9);
  font-size: 20px;
  background: rgba(0, 0, 0, 0.5);
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.review-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.review-title {
  font-size: 14px;
  font-weight: 600;
  color: #fff;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.review-author {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.5);
}

.review-meta {
  display: flex;
  align-items: center;
  gap: 8px;
}

.review-status-tag {
  font-size: 11px;
  border: none;
}

.review-time {
  font-size: 11px;
  color: rgba(255, 255, 255, 0.3);
}

/* ========== 右侧聊天区域（原有） ========== */
.chat-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #0a0e1a;
}

.chat-area.empty {
  align-items: center;
  justify-content: center;
}

.empty-state {
  text-align: center;
  color: rgba(255, 255, 255, 0.3);
}

.empty-state .el-icon {
  font-size: 64px;
  margin-bottom: 16px;
}

.empty-state h3 {
  font-size: 18px;
  color: rgba(255, 255, 255, 0.6);
  margin-bottom: 8px;
}

.empty-state p {
  font-size: 14px;
}

.chat-header {
  background: #0f1525;
  padding: 12px 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid #1a2332;
}

.header-user {
  display: flex;
  align-items: center;
  gap: 12px;
}

.header-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #feca57 0%, #ff9f43 100%);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  font-weight: bold;
}

.header-info h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #fff;
}

.header-email {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.4);
}

/* 消息区域 */
.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  position: relative;
}

.loading-messages {
  text-align: center;
  padding: 20px;
  color: rgba(255, 255, 255, 0.4);
}

.loading-icon {
  animation: rotate 1s linear infinite;
  margin-right: 8px;
}

/* 时间分割线 */
.time-divider {
  text-align: center;
  margin: 16px 0;
}

.time-divider span {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.4);
  background: #1a2332;
  padding: 2px 12px;
  border-radius: 10px;
}

/* 消息项 */
.message-item {
  display: flex;
  margin-bottom: 12px;
  gap: 8px;
  align-items: flex-start;
}

.message-item.support {
  flex-direction: row-reverse;
}

/* 头像 */
.avatar {
  flex-shrink: 0;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  font-weight: bold;
}

.user-avatar {
  background: linear-gradient(135deg, #feca57 0%, #ff9f43 100%);
  color: white;
}

.support-avatar {
  background: linear-gradient(135deg, #1dd1a1 0%, #0abde3 100%);
  color: white;
}

/* 消息内容 */
.message-content {
  display: flex;
  flex-direction: column;
  max-width: 70%;
}

.support-content {
  align-items: flex-end;
}

/* 消息气泡 */
.message-bubble {
  padding: 10px 14px;
  border-radius: 12px;
  word-wrap: break-word;
  word-break: break-all;
}

.user-bubble {
  background: #1a2332;
  color: #fff;
  border-top-left-radius: 4px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.3);
}

.support-bubble {
  background: linear-gradient(135deg, #1dd1a1 0%, #0abde3 100%);
  color: white;
  border-top-right-radius: 4px;
}

/* 文本消息 */
.text-message {
  font-size: 14px;
  line-height: 1.5;
}

.text-message :deep(.msg-link) {
  color: #0abde3;
  text-decoration: underline;
}

.support-bubble .text-message :deep(.msg-link) {
  color: rgba(255, 255, 255, 0.9);
}

/* 表情消息 */
.emoji-message {
  font-size: 32px;
  line-height: 1;
}

/* 消息状态 */
.message-status {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-bottom: 2px;
  font-size: 11px;
  color: rgba(255, 255, 255, 0.3);
}

.read-status {
  font-size: 11px;
}

.sending-icon {
  animation: rotate 1s linear infinite;
}

@keyframes rotate {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* 新消息提示 */
.new-message-tip {
  position: absolute;
  bottom: 16px;
  left: 50%;
  transform: translateX(-50%);
  background: linear-gradient(135deg, #1dd1a1 0%, #0abde3 100%);
  color: white;
  padding: 6px 16px;
  border-radius: 16px;
  font-size: 13px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 4px;
  box-shadow: 0 2px 8px rgba(29, 209, 161, 0.4);
  animation: bounce 0.5s ease;
}

@keyframes bounce {
  0% { transform: translateX(-50%) translateY(10px); opacity: 0; }
  100% { transform: translateX(-50%) translateY(0); opacity: 1; }
}

/* 快捷回复栏 */
.quick-reply-bar {
  display: flex;
  gap: 8px;
  padding: 8px 16px;
  background: #0f1525;
  border-top: 1px solid #1a2332;
  overflow-x: auto;
  scrollbar-width: none;
}

.quick-reply-bar::-webkit-scrollbar {
  display: none;
}

.quick-reply-chip {
  flex-shrink: 0;
  padding: 6px 14px;
  background: #1a2332;
  border-radius: 16px;
  font-size: 13px;
  color: rgba(255, 255, 255, 0.6);
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.2s;
  border: 1px solid transparent;
}

.quick-reply-chip:hover {
  background: rgba(0, 229, 255, 0.15);
  color: #00e5ff;
  border-color: rgba(0, 229, 255, 0.3);
}

/* 输入区域 */
.chat-input-area {
  background: #0f1525;
  border-top: 1px solid #1a2332;
  padding: 8px 12px;
}

.input-toolbar {
  display: flex;
  gap: 4px;
  margin-bottom: 4px;
}

.tool-btn {
  padding: 4px 8px;
  color: rgba(255, 255, 255, 0.4);
}

.tool-btn:hover {
  color: #00e5ff;
}

.input-box {
  display: flex;
  gap: 8px;
  align-items: flex-end;
}

.input-box :deep(.el-textarea__inner) {
  border-radius: 8px;
  resize: none;
  padding: 8px 12px;
  background: #1a2332;
  border: 1px solid #2a3a4a;
  color: #fff;
}

.input-box :deep(.el-textarea__inner::placeholder) {
  color: rgba(255, 255, 255, 0.3);
}

.send-btn {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  padding: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #1dd1a1 0%, #0abde3 100%);
  border: none;
}

.send-btn:hover {
  box-shadow: 0 2px 8px rgba(29, 209, 161, 0.4);
}

.send-btn:disabled {
  background: #333;
}

/* 表情选择器 */
.emoji-picker {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 4px;
  max-height: 200px;
  overflow-y: auto;
}

.emoji-item {
  font-size: 24px;
  padding: 8px;
  cursor: pointer;
  text-align: center;
  border-radius: 4px;
  transition: background 0.2s;
}

.emoji-item:hover {
  background: #1a2332;
}

/* ========== 审核详情区域 ========== */
.review-detail-area {
  overflow-y: auto;
}

.review-detail-header {
  background: #0f1525;
  padding: 16px 24px;
  border-bottom: 1px solid #1a2332;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.review-detail-header h3 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #fff;
}

.review-detail-content {
  padding: 32px;
  max-width: 960px;
  margin: 0 auto;
}

.review-media {
  width: 100%;
  max-height: 500px;
  border-radius: 16px;
  overflow: hidden;
  background: #141d2b;
  border: 2px solid #1a2332;
  position: relative;
  cursor: pointer;
  margin-bottom: 24px;
}

.review-media img {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
  background: #000;
}

.play-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #fff;
  gap: 8px;
  transition: background 0.2s;
}

.play-overlay:hover {
  background: rgba(0, 0, 0, 0.4);
}

.play-overlay .el-icon {
  font-size: 48px;
}

.play-overlay span {
  font-size: 14px;
}

.review-info-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 24px;
}

.info-card {
  background: #141d2b;
  border: 1px solid #1a2332;
  border-radius: 12px;
  padding: 20px 24px;
}

.info-label {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.4);
  margin-bottom: 8px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.info-value {
  font-size: 16px;
  color: #fff;
  font-weight: 500;
  word-break: break-word;
}

.info-value.description {
  font-size: 15px;
  color: rgba(255, 255, 255, 0.7);
  line-height: 1.6;
}

.review-actions {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
}

.pixel-btn {
  flex: 1;
  height: 44px;
  font-size: 14px;
  font-weight: 600;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  border: none;
  position: relative;
  overflow: hidden;
}

.approve-btn {
  background: linear-gradient(135deg, #1dd1a1 0%, #0abde3 100%);
  color: white;
}

.approve-btn:hover {
  box-shadow: 0 4px 16px rgba(29, 209, 161, 0.4);
}

.ban-btn {
  background: linear-gradient(135deg, #ff6b6b 0%, #ee5a5a 100%);
  color: white;
}

.ban-btn:hover {
  box-shadow: 0 4px 16px rgba(255, 107, 107, 0.4);
}

.delete-btn {
  width: 100%;
  background: transparent;
  border: 1px solid #ff6b6b;
  color: #ff6b6b;
}

.delete-btn:hover {
  background: rgba(255, 107, 107, 0.1);
  color: #ff6b6b;
}

.review-admin-actions {
  margin-top: 16px;
}

.admin-divider-text {
  color: rgba(255, 255, 255, 0.4);
  font-size: 12px;
}

/* 视频预览弹窗 */
.video-preview-dialog :deep(.el-dialog) {
  background: #0f1525;
  border: 1px solid #1a2332;
}

.video-preview-dialog :deep(.el-dialog__title) {
  color: #fff;
}

.video-preview-container {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 300px;
}

.preview-video {
  width: 100%;
  max-height: 500px;
  border-radius: 8px;
}

.video-preview-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  color: rgba(255, 255, 255, 0.3);
  gap: 12px;
}

.video-preview-empty .el-icon {
  font-size: 48px;
}
</style>
