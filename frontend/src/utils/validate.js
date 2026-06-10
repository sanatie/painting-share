
export function validateEmail(email) {
  const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  return re.test(email)
}

export function validateUsername(username) {
  if (!username || username.length < 3 || username.length > 50) {
    return { valid: false, message: '用户名长度需在3-50个字符之间' }
  }
  return { valid: true, message: '' }
}

export function validatePassword(password) {
  if (!password || password.length < 6) {
    return { valid: false, message: '密码长度至少为6个字符' }
  }
  return { valid: true, message: '' }
}

export function validatePaintingForm(data) {
  const errors = {}

  if (!data.title || data.title.trim() === '') {
    errors.title = '标题不能为空'
  } else if (data.title.length > 200) {
    errors.title = '标题不能超过200个字符'
  }

  if (!data.image_url || data.image_url.trim() === '') {
    errors.image_url = '图片链接不能为空'
  }

  if (data.description && data.description.length > 2000) {
    errors.description = '描述不能超过2000个字符'
  }

  return {
    valid: Object.keys(errors).length === 0,
    errors
  }
}
