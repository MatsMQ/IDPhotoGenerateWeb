import request from './index'

export const uploadImage = (file, userId, returnExisting = false) => {
  const formData = new FormData()
  formData.append('file', file)
  return request.post('/images/upload', formData, {
    params: { user_id: userId, return_existing: returnExisting }
  })
}

export const batchUploadImages = (files) => {
  const formData = new FormData()
  files.forEach(file => {
    formData.append('files', file)
  })
  return request.post('/images/batch', formData)
}

export const getImage = (imageId) => {
  return request.get(`/images/${imageId}`)
}

export const getUserImages = (userId, skip = 0, limit = 20) => {
  return request.get(`/images/user/${userId}`, {
    params: { skip, limit }
  })
}

export const downloadImage = (imageId) => {
  return request.get(`/images/${imageId}/download`, {
    responseType: 'blob'
  })
}

export const downloadProcessedImage = (imageId) => {
  return request.get(`/images/${imageId}/download-processed`, {
    responseType: 'blob'
  })
}

export const deleteImage = (imageId) => {
  return request.delete(`/images/${imageId}`)
}

export const getTaskStatus = (taskId) => {
    return request.get(`/images/task/${taskId}`)
}

export const uploadProcessedImage = (imageId, file) => {
    const formData = new FormData()
    formData.append('file', file)
    return request.post(`/images/${imageId}/upload-processed`, formData)
}