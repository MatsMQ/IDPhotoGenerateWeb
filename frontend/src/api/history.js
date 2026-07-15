import request from './index'

export const getUserHistory = (userId, skip = 0, limit = 20) => {
  return request.get(`/history/user/${userId}`, {
    params: { skip, limit }
  })
}

export const getImageHistory = (imageId, skip = 0, limit = 20) => {
  return request.get(`/history/image/${imageId}`, {
    params: { skip, limit }
  })
}

export const getHistoryDetail = (historyId) => {
  return request.get(`/history/${historyId}`)
}

export const createHistory = (data) => {
  return request.post('/history/', data)
}