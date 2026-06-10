<template>
  <div class="customer-service">
    <!-- 客服按钮 -->
    <el-button
      class="service-button"
      @click="toggleChat"
      aria-label="客服"
      title="客服"
    >
      <el-icon><ChatDotRound /></el-icon>
      <span v-if="unreadCount > 0" class="unread-badge">{{ unreadCount }}</span>
    </el-button>

    <!-- 聊天窗口 -->
    <transition name="chat-slide">
      <div v-if="showChat" class="chat-window">
        <!-- 头部 -->
        <div class="chat-header">
          <div class="header-left">
            <div class="header-avatar">
              <el-icon><Service /></el-icon>
            </div>
            <div class="header-info">
              <h3>客服小助手</h3>
              <span class="header-status">
                <span class="status-dot"></span>
                在线
              </span>
            </div>
          </div>
          <el-button text class="close-btn" @click="toggleChat" aria-label="关闭" title="关闭">
            <el-icon><Close /></el-icon>
          </el-button>
        </div>

        <!-- 消息区域 -->
        <div class="chat-messages" ref="messagesContainer" @scroll="handleScroll">
          <!-- 加载更多 -->
          <div v-if="loadingMore" class="load-more-tip">
            <el-icon class="loading-icon"><Loading /></el-icon>
            加载中...
          </div>

          <!-- 时间分割线 -->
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
              <!-- 客服消息 -->
              <template v-if="message.sender === 'support'">
                <div class="avatar support-avatar">
                  <el-icon><Service /></el-icon>
                </div>
                <div class="message-content">
                  <div class="message-bubble support-bubble">
                    <div v-if="message.message_type === 'emoji'" class="emoji-message">
                      {{ message.message_content }}
                    </div>
                    <div v-else class="text-message" v-html="formatMessage(message.message_content)"></div>
                  </div>
                </div>
              </template>

              <!-- 用户消息 -->
              <template v-else>
                <div class="message-content user-content">
                  <div class="message-status">
                    <span v-if="message.sending" class="sending-icon">
                      <el-icon><Loading /></el-icon>
                    </span>
                    <span v-else-if="message.failed" class="failed-icon" @click="resendMessage(message)">
                      <el-icon><Warning /></el-icon>
                    </span>
                    <span v-else class="read-status">{{ message.is_read ? '已读' : '已发送' }}</span>
                  </div>
                  <div class="message-bubble user-bubble">
                    <div v-if="message.message_type === 'emoji'" class="emoji-message">
                      {{ message.message_content }}
                    </div>
                    <div v-else class="text-message" v-html="formatMessage(message.message_content)"></div>
                  </div>
                </div>
                <div class="avatar user-avatar">
                  {{ userStore.user?.username?.charAt(0)?.toUpperCase() || 'U' }}
                </div>
              </template>
            </div>
          </div>

          <!-- 客服正在输入 -->
          <div v-if="loading" class="typing-indicator">
            <div class="avatar support-avatar">
              <el-icon><Service /></el-icon>
            </div>
            <div class="typing-bubble">
              <div class="typing-dot"></div>
              <div class="typing-dot"></div>
              <div class="typing-dot"></div>
            </div>
          </div>

          <!-- 新消息提示 -->
          <div v-if="showNewMessageTip" class="new-message-tip" @click="scrollToBottom">
            <el-icon><ArrowDown /></el-icon>
            新消息
          </div>
        </div>

        <!-- 快捷回复栏 -->
        <div v-if="quickReplies.length > 0" class="quick-reply-bar">
          <div
            v-for="reply in quickReplies.slice(0, 4)"
            :key="reply.id"
            class="quick-reply-chip"
            @click="selectQuickReply(reply)"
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
                  @click="selectEmoji(emoji)"
                  :title="emoji.name"
                >
                  {{ emoji.emoji }}
                </div>
              </div>
            </el-popover>

            <el-popover placement="top" :width="220" trigger="click">
              <template #reference>
                <el-button text class="tool-btn" aria-label="快捷回复" title="快捷回复">
                  <el-icon><Collection /></el-icon>
                </el-button>
              </template>
              <div class="quick-reply-list">
                <div
                  v-for="reply in quickReplies"
                  :key="reply.id"
                  class="quick-reply-item"
                  @click="selectQuickReply(reply)"
                >
                  {{ reply.content }}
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
    </transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { ChatDotRound, Close, ChatLineRound, Service, Loading, Warning, ArrowDown, Promotion, Collection } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { getSupportMessages, sendSupportMessage, getQuickReplies, getEmojis } from '@/api'
import { ElMessage } from 'element-plus'

const userStore = useUserStore()
const showChat = ref(false)
const messages = ref([])
const newMessage = ref('')
const sending = ref(false)
const loading = ref(false)
const loadingMore = ref(false)
const messagesContainer = ref(null)
const inputRef = ref(null)
const quickReplies = ref([])
const emojis = ref([])
const unreadCount = ref(0)
const showNewMessageTip = ref(false)
const isNearBottom = ref(true)
let pollTimer = null
let lastMessageId = 0

const isAuthenticated = computed(() => userStore.isAuthenticated)

// 按时间分组消息
const messageGroups = computed(() => {
  const groups = []
  let currentGroup = null

  messages.value.forEach((msg, index) => {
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

// 格式化时间显示
const formatTime = (date) => {
  const now = new Date()
  const diff = now - date
  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)

  if (minutes < 1) return '刚刚'
  if (minutes < 60) return `${minutes}分钟前`
  if (hours < 24) return `${hours}小时前`
  if (days < 7) return `${days}天前`

  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const hour = String(date.getHours()).padStart(2, '0')
  const minute = String(date.getMinutes()).padStart(2, '0')
  return `${month}-${day} ${hour}:${minute}`
}

// 格式化消息内容（支持换行和链接）
const formatMessage = (content) => {
  if (!content) return ''
  return content
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/\n/g, '<br>')
    .replace(/(https?:\/\/[^\s]+)/g, '<a href="$1" target="_blank" class="msg-link">$1</a>')
}

// 滚动到底部
const scrollToBottom = async (smooth = false) => {
  await nextTick()
  if (messagesContainer.value) {
    messagesContainer.value.scrollTo({
      top: messagesContainer.value.scrollHeight,
      behavior: smooth ? 'smooth' : 'auto'
    })
  }
}

// 检查是否在底部附近
const checkNearBottom = () => {
  if (!messagesContainer.value) return true
  const container = messagesContainer.value
  const threshold = 100
  isNearBottom.value = container.scrollHeight - container.scrollTop - container.clientHeight < threshold
  return isNearBottom.value
}

// 滚动事件处理
const handleScroll = () => {
  const wasNearBottom = isNearBottom.value
  checkNearBottom()
  if (isNearBottom.value) {
    showNewMessageTip.value = false
  }
}

// 加载消息
const loadMessages = async (showLoading = true) => {
  if (showLoading) loading.value = true
  try {
    const response = await getSupportMessages()
    const newMessages = response || []

    // 检测新消息
    if (messages.value.length > 0 && newMessages.length > messages.value.length) {
      const hasNewSupportMsg = newMessages.slice(messages.value.length).some(m => m.sender === 'support')
      if (hasNewSupportMsg && !showChat.value) {
        unreadCount.value += newMessages.length - messages.value.length
      }
      if (hasNewSupportMsg && showChat.value && !isNearBottom.value) {
        showNewMessageTip.value = true
      }
    }

    messages.value = newMessages
    if (newMessages.length > 0) {
      lastMessageId = newMessages[newMessages.length - 1].id
    }

    if (isNearBottom.value || showLoading) {
      await scrollToBottom(!showLoading)
    }
  } catch (error) {
    console.error('加载消息失败:', error)
  } finally {
    if (showLoading) loading.value = false
  }
}

// 轮询新消息
const startPolling = () => {
  if (pollTimer) return // 避免重复启动
  pollTimer = setInterval(async () => {
    if (!isAuthenticated.value) return
    try {
      const response = await getSupportMessages()
      const newMessages = response || []
      if (newMessages.length > messages.value.length) {
        const oldLength = messages.value.length
        messages.value = newMessages
        const newSupportMsgs = newMessages.slice(oldLength).filter(m => m.sender === 'support')
        if (newSupportMsgs.length > 0) {
          if (!showChat.value) {
            unreadCount.value += newSupportMsgs.length
          } else if (!isNearBottom.value) {
            showNewMessageTip.value = true
          } else {
            await scrollToBottom(true)
          }
        }
      }
    } catch (error) {
      console.error('轮询消息失败:', error)
    }
  }, 3000)
}

const stopPolling = () => {
  if (pollTimer) {
    clearInterval(pollTimer)
    pollTimer = null
  }
}

// 加载快捷回复
const loadQuickReplies = async () => {
  try {
    quickReplies.value = await getQuickReplies()
  } catch (error) {
    console.error('加载快捷回复失败:', error)
  }
}

// 加载表情
const loadEmojis = async () => {
  try {
    emojis.value = await getEmojis()
  } catch (error) {
    console.error('加载表情失败:', error)
  }
}

// 切换聊天窗口
const toggleChat = () => {
  showChat.value = !showChat.value

  if (showChat.value) {
    if (!isAuthenticated.value) {
      ElMessage.warning('请先登录')
      showChat.value = false
      return
    }

    unreadCount.value = 0
    loadMessages()
    loadQuickReplies()
    loadEmojis()
    startPolling()

    nextTick(() => {
      inputRef.value?.focus()
    })
  } else {
    stopPolling()
  }
}

// 发送消息
const sendMessage = async () => {
  if (!newMessage.value.trim() || sending.value) return

  const messageContent = newMessage.value.trim()
  newMessage.value = ''

  // 乐观更新：立即显示消息
  const tempId = Date.now()
  const tempMessage = {
    id: tempId,
    message_content: messageContent,
    message_type: 'text',
    sender: 'user',
    created_at: new Date().toISOString(),
    sending: true,
    is_read: false
  }
  messages.value.push(tempMessage)
  await scrollToBottom(true)

  try {
    sending.value = true
    loading.value = true

    await sendSupportMessage({
      message_content: messageContent,
      message_type: 'text'
    })

    // 标记发送成功
    const idx = messages.value.findIndex(m => m.id === tempId)
    if (idx !== -1) {
      messages.value[idx].sending = false
    }

    // 等待后端处理并刷新
    await new Promise(resolve => setTimeout(resolve, 600))
    await loadMessages(false)
  } catch (error) {
    console.error('发送消息错误:', error)
    const idx = messages.value.findIndex(m => m.id === tempId)
    if (idx !== -1) {
      messages.value[idx].sending = false
      messages.value[idx].failed = true
    }
    ElMessage.error(error.response?.data?.detail || '发送消息失败')
  } finally {
    sending.value = false
    loading.value = false
  }
}

// 重发消息
const resendMessage = async (message) => {
  message.failed = false
  message.sending = true
  try {
    await sendSupportMessage({
      message_content: message.message_content,
      message_type: message.message_type
    })
    message.sending = false
    await new Promise(resolve => setTimeout(resolve, 600))
    await loadMessages(false)
  } catch (error) {
    message.sending = false
    message.failed = true
    ElMessage.error('重发失败')
  }
}

// 选择表情
const selectEmoji = async (emoji) => {
  const tempId = Date.now()
  messages.value.push({
    id: tempId,
    message_content: emoji.emoji,
    message_type: 'emoji',
    sender: 'user',
    created_at: new Date().toISOString(),
    sending: true,
    is_read: false
  })
  await scrollToBottom(true)

  try {
    sending.value = true
    loading.value = true
    await sendSupportMessage({
      message_content: emoji.emoji,
      message_type: 'emoji'
    })
    const idx = messages.value.findIndex(m => m.id === tempId)
    if (idx !== -1) messages.value[idx].sending = false
    await new Promise(resolve => setTimeout(resolve, 600))
    await loadMessages(false)
  } catch (error) {
    const idx = messages.value.findIndex(m => m.id === tempId)
    if (idx !== -1) {
      messages.value[idx].sending = false
      messages.value[idx].failed = true
    }
    ElMessage.error('发送表情失败')
  } finally {
    sending.value = false
    loading.value = false
  }
}

// 选择快捷回复
const selectQuickReply = async (reply) => {
  const tempId = Date.now()
  messages.value.push({
    id: tempId,
    message_content: reply.content,
    message_type: 'quick_reply',
    sender: 'user',
    created_at: new Date().toISOString(),
    sending: true,
    is_read: false
  })
  await scrollToBottom(true)

  try {
    sending.value = true
    loading.value = true
    await sendSupportMessage({
      message_content: reply.content,
      message_type: 'quick_reply'
    })
    const idx = messages.value.findIndex(m => m.id === tempId)
    if (idx !== -1) messages.value[idx].sending = false
    await new Promise(resolve => setTimeout(resolve, 600))
    await loadMessages(false)
  } catch (error) {
    const idx = messages.value.findIndex(m => m.id === tempId)
    if (idx !== -1) {
      messages.value[idx].sending = false
      messages.value[idx].failed = true
    }
    ElMessage.error('发送失败')
  } finally {
    sending.value = false
    loading.value = false
  }
}

onMounted(() => {
  if (isAuthenticated.value) {
    startPolling()
  }
})

onUnmounted(() => {
  stopPolling()
})

watch(() => isAuthenticated.value, (newVal) => {
  if (newVal) {
    startPolling()
  } else {
    stopPolling()
    showChat.value = false
  }
})
</script>

<style scoped>
.customer-service {
  position: fixed;
  bottom: 30px;
  right: 30px;
  z-index: 1000;
}

.service-button {
  width: 56px;
  height: 44px;
  font-size: 20px;
  background: #87CEEB;
  border: 2px solid #1a1a1a;
  border-radius: 8px;
  box-shadow: 3px 3px 0 #000, inset -2px -2px 0 rgba(0,0,0,0.15), inset 2px 2px 0 rgba(255,255,255,0.4);
  position: relative;
  color: #1a1a1a;
  image-rendering: pixelated;
  transition: all 0.1s;
}

.service-button:hover {
  transform: translate(-1px, -1px);
  box-shadow: 4px 4px 0 #000, inset -2px -2px 0 rgba(0,0,0,0.15), inset 2px 2px 0 rgba(255,255,255,0.4);
}

.service-button:active {
  transform: translate(2px, 2px);
  box-shadow: 1px 1px 0 #000, inset -2px -2px 0 rgba(0,0,0,0.15), inset 2px 2px 0 rgba(255,255,255,0.4);
}

.unread-badge {
  position: absolute;
  top: -4px;
  right: -4px;
  background: #ff6b6b;
  color: white;
  font-size: 12px;
  font-weight: bold;
  min-width: 20px;
  height: 20px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 6px;
}

/* 聊天窗口 - 游戏机风格 */
.chat-window {
  position: absolute;
  bottom: 72px;
  right: 0;
  width: 420px;
  height: 620px;
  background: #1a1a2e;
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  image-rendering: pixelated;
  /* 游戏机外壳厚度感 */
  border: 6px solid #2a2a45;
  box-shadow:
    /* 外壳厚度 */
    0 0 0 3px #16162a,
    0 0 0 5px #0f0f20,
    0 0 0 8px #0a0a18,
    /* 外发光 */
    0 0 20px rgba(138, 86, 226, 0.15),
    0 8px 32px rgba(0, 0, 0, 0.6);
  position: relative;
}

/* 外壳纹理 */
.chat-window::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 0;
  background:
    repeating-linear-gradient(
      0deg,
      transparent,
      transparent 3px,
      rgba(255,255,255,0.008) 3px,
      rgba(255,255,255,0.008) 6px
    );
  pointer-events: none;
  z-index: 10;
  border-radius: 6px;
}

/* 头部 */
.chat-header {
  background: linear-gradient(180deg, #1a1a2e 0%, #14192a 100%);
  color: #e0e6f0;
  padding: 12px 14px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 3px solid #2a2a45;
  position: relative;
  z-index: 2;
}

.chat-header::after {
  content: '';
  position: absolute;
  bottom: -3px;
  left: 0;
  right: 0;
  height: 1px;
  background: rgba(138, 86, 226, 0.3);
  pointer-events: none;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.header-avatar {
  width: 34px;
  height: 34px;
  border-radius: 6px;
  background: linear-gradient(135deg, #2d1f4a 0%, #3a2a5e 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  border: 2px solid #5a4a8a;
  box-shadow: inset 0 0 6px rgba(138, 86, 226, 0.2);
}

.header-info h3 {
  margin: 0;
  font-size: 14px;
  font-weight: 700;
  color: #c8b8ff;
  font-family: 'Press Start 2P', monospace;
  text-transform: uppercase;
  letter-spacing: 1px;
  text-shadow: 0 0 8px rgba(138, 86, 226, 0.4);
}

.header-status {
  font-size: 10px;
  color: #1dd1a1;
  display: flex;
  align-items: center;
  gap: 4px;
  font-family: 'Press Start 2P', monospace;
}

.status-dot {
  width: 6px;
  height: 6px;
  background: #4a9eff;
  border-radius: 50%;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.close-btn {
  color: #7a6aaa;
  font-size: 18px;
}

.close-btn:hover {
  color: #ff6b9d;
  background: rgba(255, 107, 157, 0.1);
}

/* 消息区域 - CRT 屏幕 */
.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 12px;
  position: relative;
  background:
    linear-gradient(180deg, #0a0e1a 0%, #0f1420 50%, #0a0e1a 100%);
  border-top: 3px solid #2a2a45;
  border-bottom: 3px solid #2a2a45;
  box-shadow:
    inset 0 0 30px rgba(0, 0, 0, 0.6),
    inset 0 0 10px rgba(0, 0, 0, 0.4);
}

/* CRT 扫描线 */
.chat-messages::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 0;
  background: repeating-linear-gradient(
    0deg,
    transparent,
    transparent 2px,
    rgba(0, 0, 0, 0.06) 2px,
    rgba(0, 0, 0, 0.06) 4px
  );
  pointer-events: none;
  z-index: 5;
}

/* 时间分割线 */
.time-divider {
  text-align: center;
  margin: 16px 0;
}

.time-divider span {
  font-size: 11px;
  color: rgba(150, 180, 220, 0.5);
  background: rgba(100, 150, 255, 0.1);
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

.message-item.user {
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

.support-avatar {
  background: linear-gradient(135deg, #4a6fa5 0%, #6b8cae 100%);
  color: #e0e6f0;
  border: 2px solid rgba(100, 150, 255, 0.3);
}

.user-avatar {
  background: linear-gradient(135deg, #5a7fa5 0%, #4a6f8a 100%);
  color: #e0e6f0;
  border: 2px solid rgba(100, 150, 255, 0.3);
}

/* 消息内容 */
.message-content {
  display: flex;
  flex-direction: column;
  max-width: 70%;
}

.user-content {
  align-items: flex-end;
}

/* 消息气泡 */
.message-bubble {
  padding: 8px 12px;
  border-radius: 4px;
  word-wrap: break-word;
  word-break: break-all;
  position: relative;
  font-size: 13px;
}

.support-bubble {
  background: #1a1f30;
  color: #a0b8d8;
  border: 2px solid #2a2a45;
  border-top-left-radius: 0;
  box-shadow:
    inset 0 1px 0 rgba(255,255,255,0.03),
    0 2px 0 rgba(0,0,0,0.2);
}

.user-bubble {
  background: #2d1f4a;
  color: #c8b8ff;
  border: 2px solid #5a4a8a;
  border-top-right-radius: 0;
  box-shadow:
    inset 0 1px 0 rgba(255,255,255,0.05),
    0 2px 0 rgba(0,0,0,0.2);
}

/* 文本消息 */
.text-message {
  font-size: 14px;
  line-height: 1.5;
}

.text-message :deep(.msg-link) {
  color: #6b9eff;
  text-decoration: underline;
}

.user-bubble .text-message :deep(.msg-link) {
  color: rgba(200, 220, 255, 0.9);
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
  color: rgba(150, 180, 220, 0.5);
}

.read-status {
  font-size: 11px;
}

.sending-icon {
  animation: rotate 1s linear infinite;
  color: rgba(150, 180, 220, 0.5);
}

.failed-icon {
  color: #ff6b6b;
  cursor: pointer;
}

.failed-icon:hover {
  color: #ee5a5a;
}

@keyframes rotate {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* 正在输入 */
.typing-indicator {
  display: flex;
  align-items: flex-end;
  gap: 8px;
  margin-bottom: 12px;
}

.typing-bubble {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 12px 16px;
  background: rgba(30, 40, 60, 0.9);
  border-radius: 12px;
  border-top-left-radius: 4px;
  border: 1px solid rgba(100, 150, 255, 0.15);
}

.typing-dot {
  width: 8px;
  height: 8px;
  background: rgba(100, 150, 255, 0.6);
  border-radius: 50%;
  animation: typing 1.4s infinite;
}

.typing-dot:nth-child(2) { animation-delay: 0.2s; }
.typing-dot:nth-child(3) { animation-delay: 0.4s; }

@keyframes typing {
  0%, 60%, 100% { transform: translateY(0); opacity: 0.4; }
  30% { transform: translateY(-6px); opacity: 1; }
}

/* 新消息提示 */
.new-message-tip {
  position: absolute;
  bottom: 16px;
  left: 50%;
  transform: translateX(-50%);
  background: rgba(50, 80, 130, 0.9);
  color: #e0e6f0;
  padding: 6px 16px;
  border-radius: 16px;
  font-size: 13px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 4px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
  animation: bounce 0.5s ease;
  border: 1px solid rgba(100, 150, 255, 0.2);
}

@keyframes bounce {
  0% { transform: translateX(-50%) translateY(10px); opacity: 0; }
  100% { transform: translateX(-50%) translateY(0); opacity: 1; }
}

/* 加载更多 */
.load-more-tip {
  text-align: center;
  padding: 8px;
  color: rgba(150, 180, 220, 0.5);
  font-size: 12px;
}

.loading-icon {
  animation: rotate 1s linear infinite;
  margin-right: 4px;
}

/* 快捷回复栏 */
.quick-reply-bar {
  display: flex;
  gap: 6px;
  padding: 6px 10px;
  background: #11172a;
  border-top: 2px solid #2a2a45;
  border-bottom: 1px solid #0f1420;
  overflow-x: auto;
  overflow-y: hidden;
  scrollbar-width: thin;
  scrollbar-color: transparent transparent;
  transition: scrollbar-color 0.3s;
}

.quick-reply-bar:hover {
  scrollbar-color: #5a4a8a #11172a;
}

.quick-reply-bar::-webkit-scrollbar {
  height: 6px;
  background: transparent;
}

.quick-reply-bar::-webkit-scrollbar-track {
  background: #11172a;
  border-radius: 3px;
}

.quick-reply-bar::-webkit-scrollbar-thumb {
  background: transparent;
  border-radius: 3px;
  transition: background 0.3s;
}

.quick-reply-bar:hover::-webkit-scrollbar-thumb {
  background: #5a4a8a;
}

.quick-reply-bar::-webkit-scrollbar-thumb:hover {
  background: #7a6aaa;
}



.quick-reply-chip {
  flex-shrink: 0;
  padding: 4px 10px;
  background: #1a1f30;
  border: 1.5px solid #3a3a5a;
  border-radius: 4px;
  font-size: 11px;
  color: #8a9ab8;
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.15s;
  font-family: 'Press Start 2P', monospace;
}

.quick-reply-chip:hover {
  background: #2d1f4a;
  color: #c8b8ff;
  border-color: #5a4a8a;
  box-shadow: 0 0 8px rgba(138, 86, 226, 0.2);
}

/* 输入区域 */
.chat-input-area {
  background: #14192a;
  border-top: 3px solid #2a2a45;
  padding: 8px 10px;
  position: relative;
  z-index: 2;
}

.input-toolbar {
  display: flex;
  gap: 4px;
  margin-bottom: 4px;
}

.tool-btn {
  padding: 4px 8px;
  color: rgba(150, 180, 220, 0.6);
}

.tool-btn:hover {
  color: #6b9eff;
}

.input-box {
  display: flex;
  gap: 8px;
  align-items: flex-end;
}

.input-box :deep(.el-textarea__inner) {
  border-radius: 4px;
  resize: none;
  padding: 8px 10px;
  background: #0f1420;
  border: 2px solid #2a2a45;
  color: #c0d0e8;
  font-size: 13px;
}

.input-box :deep(.el-textarea__inner::placeholder) {
  color: #4a5a78;
}

.input-box :deep(.el-textarea__inner:focus) {
  border-color: #5a4a8a;
  box-shadow: 0 0 8px rgba(138, 86, 226, 0.15);
}

.send-btn {
  width: 40px;
  height: 40px;
  border-radius: 4px;
  padding: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #2d1f4a;
  border: 2px solid #5a4a8a;
  color: #c8b8ff;
  box-shadow: 0 2px 0 rgba(0,0,0,0.3);
  position: relative;
  top: 0;
  transition: all 0.1s;
}

.send-btn:hover {
  background: #3a2a5e;
  border-color: #7a6aaa;
  box-shadow: 0 2px 0 rgba(0,0,0,0.3), 0 0 10px rgba(138, 86, 226, 0.3);
}

.send-btn:active {
  top: 2px;
  box-shadow: none;
}

.send-btn:disabled {
  background: #1a1f30;
  border-color: #2a2a45;
  color: #4a5a78;
  box-shadow: none;
}

/* 表情选择器 */
.emoji-picker {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 4px;
  max-height: 200px;
  overflow-y: auto;
  background: rgba(15, 20, 32, 0.95);
  padding: 8px;
  border-radius: 8px;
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
  background: rgba(100, 150, 255, 0.15);
}

/* 快捷回复列表 */
.quick-reply-list {
  max-height: 200px;
  overflow-y: auto;
  background: rgba(15, 20, 32, 0.95);
  padding: 4px;
  border-radius: 8px;
}

.quick-reply-item {
  padding: 10px 12px;
  cursor: pointer;
  border-radius: 6px;
  font-size: 13px;
  color: rgba(200, 210, 230, 0.9);
  transition: background 0.2s;
}

.quick-reply-item:hover {
  background: rgba(100, 150, 255, 0.15);
}

/* 动画 */
.chat-slide-enter-active,
.chat-slide-leave-active {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.chat-slide-enter-from,
.chat-slide-leave-to {
  opacity: 0;
  transform: translateY(20px) scale(0.95);
}
</style>