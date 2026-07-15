import request from './index'

export const login = (data) => {
  const formData = new FormData()
  formData.append('username', data.email)
  formData.append('password', data.password)
  return request.post('/auth/token', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

export const getCurrentUser = () => {
  return request.get('/auth/me')
}

export const register = (data) => {
  return request.post('/users/', data)
}

export const verifyEmail = (token) => {
  return request.post('/auth/verify-email', { token })
}

export const resendVerification = (email) => {
  return request.post('/auth/resend-verification', { email })
}

export const requestPasswordReset = (email) => {
  return request.post('/auth/password-reset/request', { email })
}

export const confirmPasswordReset = (token, newPassword) => {
  return request.post('/auth/password-reset/confirm', { token, new_password: newPassword })
}

export const sendVerificationCode = (email) => {
  return request.post('/users/send-verification-code', { email })
}