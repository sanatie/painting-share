// api/support.js
import request from './request'

export function getSupportMessages() {
  return request({
    url: '/support/messages',
    method: 'get'
  })
}

export function sendSupportMessage(data) {
  return request({
    url: '/support/messages',
    method: 'post',
    data
  })
}

export function getQuickReplies() {
  return request({
    url: '/support/quick-replies',
    method: 'get'
  })
}

export function getEmojis() {
  return request({
    url: '/support/emojis',
    method: 'get'
  })
}
