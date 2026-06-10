//API 请求层
import request from './request'
// 用户相关接口
export const userApi = {
  register(data) {
    return request.post('/users/register', data)
  },

  changePassword(data) {
    return request.put('/users/password', data)
  },

  login(data) {
    // 使用 FormData
    const formData = new FormData()
    formData.append('username', data.username)
    formData.append('password', data.password)
    return request.post('/users/login', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  getMe() {
    return request.get('/users/me')
  },

  getUserById(id) {
    return request.get(`/users/${id}`)
  },

  updateMe(data) {
    return request.put('/users/me', data)
  }
}

// 作品相关接口
export const paintingApi = {
  getList(params) {
    return request.get('/paintings/', { params })
  },

  getById(id) {
    return request.get(`/paintings/${id}`)
  },

  create(data) {
    return request.post('/paintings/', data)
  },

  createWithImage(formData) {
    return request.post('/paintings/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  update(id, data) {
    return request.put(`/paintings/${id}`, data)
  },

  updateWithImage(id, formData) {
    return request.put(`/paintings/${id}/upload`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  delete(id) {
    return request.delete(`/paintings/${id}`)
  },

  getMyPaintings() {
    return request.get('/paintings/my')
  }
}

// 评论相关接口
export const commentApi = {
  getList(paintingId) {
    return request.get(`/comments/painting/${paintingId}`)
  },

  create(paintingId, data) {
    return request.post('/comments/', { painting_id: paintingId, ...data })
  },

  delete(id) {
    return request.delete(`/comments/${id}`)
  }
}

// 评论追评相关接口
export const commentReplyApi = {
  getList(commentId) {
    return request.get(`/comment-replies/comment/${commentId}`)
  },

  create(commentId, content) {
    return request.post('/comment-replies/', { comment_id: commentId, content })
  },

  delete(id) {
    return request.delete(`/comment-replies/${id}`)
  }
}

// 评论点赞相关接口
export const commentLikeApi = {
  like(commentId) {
    return request.post(`/comment-likes/${commentId}`)
  },

  unlike(commentId) {
    return request.delete(`/comment-likes/${commentId}`)
  },

  getStats(commentId) {
    return request.get(`/comment-likes/comment/${commentId}`)
  }
}

// 用户活动相关接口
export const activityApi = {
  checkin() {
    return request.post('/activities/checkin')
  },

  getCheckinStatus() {
    return request.get('/activities/checkin-status')
  },

  recordLogin() {
    return request.post('/activities/record-login')
  },

  getStats(days = 365) {
    return request.get(`/activities/stats?days=${days}`)
  },

  getPublicStats(userId, days = 365) {
    return request.get(`/activities/public-stats/${userId}?days=${days}`)
  }
}



// 点赞相关接口
export const likeApi = {
  create(paintingId, data) {
    return request.post('/likes/', { painting_id: paintingId, ...data })
  },

  delete(paintingId) {
    return request.delete(`/likes/painting/${paintingId}`)
  },

  getStats(paintingId) {
    return request.get(`/likes/painting/${paintingId}/stats`)
  },

  checkLiked(paintingId) {
    return request.get(`/likes/painting/${paintingId}/check`)
  }
}

// 客服支持相关接口
export const getSupportMessages = () => {
  return request.get('/support/messages')
}

export const sendSupportMessage = (data) => {
  return request.post('/support/messages', data)
}

export const getQuickReplies = () => {
  return request.get('/support/quick-replies')
}

export const getEmojis = () => {
  return request.get('/support/emojis')
}

// 视频相关接口
export const videoApi = {
  getList(params) {
    return request.get('/videos/', { params })
  },

  getById(id) {
    return request.get(`/videos/${id}`)
  },

  create(data) {
    return request.post('/videos/', data)
  },

  upload(formData) {
    return request.post('/videos/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  update(id, data) {
    return request.put(`/videos/${id}`, data)
  },

  updateWithFiles(id, formData) {
    return request.put(`/videos/${id}/upload`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  delete(id) {
    return request.delete(`/videos/${id}`)
  },

  getMyVideos() {
    return request.get('/videos/my')
  }
}

// 客服管理后台接口
export const supportAdminApi = {
  // 获取所有对话列表
  getConversations() {
    return request.get('/support/conversations')
  },
  // 获取指定用户的消息
  getUserMessages(userId) {
    return request.get(`/support/messages/${userId}`)
  },
  // 向指定用户发送消息
  sendMessageToUser(userId, data) {
    return request.post(`/support/messages/${userId}`, data)
  }
}

// 审核管理接口
export const reviewApi = {
  // 获取视频审核列表
  getVideoReviewList(status = 'pending', params = {}) {
    return request.get('/videos/review/list', { params: { status, ...params } })
  },
  // 审核视频（修改状态）
  reviewVideo(id, status, reason = '') {
    const formData = new FormData()
    formData.append('status', status)
    formData.append('reason', reason)
    return request.patch(`/videos/${id}/status`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
  // 获取画作审核列表
  getPaintingReviewList(status = 'pending', params = {}) {
    return request.get('/paintings/review/list', { params: { status, ...params } })
  },
  // 审核画作（修改状态）
  reviewPainting(id, status, reason = '') {
    const formData = new FormData()
    formData.append('status', status)
    formData.append('reason', reason)
    return request.patch(`/paintings/${id}/status`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  }
}
export const favoriteApi = {
  add(target_type, target_id) { return request.post('/favorites/', { target_type, target_id }) },
  remove(target_type, target_id) { return request.delete('/favorites/', { data: { target_type, target_id } }) },
  check(target_type, target_id) { return request.get('/favorites/check', { params: { target_type, target_id } }) },
  getList(target_type) { return request.get('/favorites/list', { params: { target_type } }) },
  getCount() { return request.get('/favorites/count') }
}

export const notificationApi = {
  getList(unreadOnly) { return request.get('/notifications/list', { params: { unread_only: unreadOnly } }) },
  getUnreadCount() { return request.get('/notifications/unread-count') },
  markAllRead() { return request.put('/notifications/read-all') },
  markAsRead(id) { return request.put(`/notifications/${id}/read`) }
}

export const achievementApi = {
  // 获取成就统计
  getStats() {
    return request.get('/achievements/stats')
  },

  // 获取已解锁成就
  getList() {
    return request.get('/achievements/list')
  },

  // 获取全部成就，包含已解锁和未解锁
  getAll() {
    return request.get('/achievements/all')
  },

  // 检查并解锁新成就
  check() {
    return request.post('/achievements/check')
  }
}