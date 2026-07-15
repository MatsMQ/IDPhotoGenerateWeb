import axios from 'axios'

// 创建一个独立的axios实例，用于调用证件照API
const idPhotoRequest = axios.create({
  baseURL: 'http://127.0.0.1:8080', // HivisionIDPhotos的API地址
  timeout: 60000 // 证件照处理可能需要更长时间
})

// 请求拦截器
idPhotoRequest.interceptors.request.use(
  config => {
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器
idPhotoRequest.interceptors.response.use(
  response => response.data,
  error => {
    console.error('证件照API Error:', error)
    return Promise.reject(error)
  }
)

/**
 * 生成证件照（透明底）
 * @param {File} imageFile - 上传的图片文件
 * @param {Object} params - 证件照参数
 * @returns {Promise}
 */
export const generateIdPhoto = (imageFile, params = {}) => {
  const formData = new FormData()
  formData.append('input_image', imageFile)
  
  // 添加默认参数
  const defaultParams = {
    height: 413,
    width: 295,
    human_matting_model: 'modnet_photographic_portrait_matting',
    face_detect_model: 'mtcnn',
    hd: true,
    dpi: 300,
    face_align: true,
    head_measure_ratio: 0.2,
    head_height_ratio: 0.45,
    top_distance_max: 0.12,
    top_distance_min: 0.1,
    brightness_strength: 0,
    contrast_strength: 0,
    sharpen_strength: 0,
    saturation_strength: 0
  }
  
  const finalParams = { ...defaultParams, ...params }
  
  // 将所有参数添加到 FormData 中
  Object.keys(finalParams).forEach(key => {
    if (finalParams[key] !== null && finalParams[key] !== undefined) {
      formData.append(key, finalParams[key])
    }
  })

  return idPhotoRequest.post('/idphoto', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

/**
 * 给透明底证件照添加背景色
 * @param {File} imageFile - 透明底图片文件
 * @param {Object} params - 参数
 * @returns {Promise}
 */
export const addBackground = (imageFile, params = {}) => {
  const formData = new FormData()
  formData.append('input_image', imageFile)
  
  const defaultParams = {
    color: '000000',
    kb: null,
    render: 0,
    dpi: 300
  }
  
  const finalParams = { ...defaultParams, ...params }
  
  // 将所有参数添加到 FormData 中
  Object.keys(finalParams).forEach(key => {
    if (finalParams[key] !== null && finalParams[key] !== undefined) {
      formData.append(key, finalParams[key])
    }
  })

  return idPhotoRequest.post('/add_background', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

/**
 * 生成六寸排版照
 * @param {File} imageFile - 证件照文件
 * @param {Object} params - 参数
 * @returns {Promise}
 */
export const generateLayoutPhotos = (imageFile, params = {}) => {
  const formData = new FormData()
  formData.append('input_image', imageFile)
  
  const defaultParams = {
    height: 413,
    width: 295,
    kb: null,
    dpi: 300
  }
  
  const finalParams = { ...defaultParams, ...params }
  
  // 将所有参数添加到 FormData 中
  Object.keys(finalParams).forEach(key => {
    if (finalParams[key] !== null && finalParams[key] !== undefined) {
      formData.append(key, finalParams[key])
    }
  })

  return idPhotoRequest.post('/generate_layout_photos', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

/**
 * 人像抠图
 * @param {File} imageFile - 图片文件
 * @param {Object} params - 参数
 * @returns {Promise}
 */
export const humanMatting = (imageFile, params = {}) => {
  const formData = new FormData()
  formData.append('input_image', imageFile)
  
  const defaultParams = {
    human_matting_model: 'hivision_modnet',
    dpi: 300
  }
  
  const finalParams = { ...defaultParams, ...params }
  
  // 将所有参数添加到 FormData 中
  Object.keys(finalParams).forEach(key => {
    if (finalParams[key] !== null && finalParams[key] !== undefined) {
      formData.append(key, finalParams[key])
    }
  })

  return idPhotoRequest.post('/human_matting', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

/**
 * 图片加水印
 * @param {File} imageFile - 图片文件
 * @param {Object} params - 参数
 * @returns {Promise}
 */
export const addWatermark = (imageFile, params = {}) => {
  const formData = new FormData()
  formData.append('input_image', imageFile)
  
  const defaultParams = {
    text: 'Hello',
    size: 20,
    opacity: 0.5,
    angle: 30,
    color: '#000000',
    space: 25,
    dpi: 300
  }
  
  const finalParams = { ...defaultParams, ...params }
  
  // 将所有参数添加到 FormData 中
  Object.keys(finalParams).forEach(key => {
    if (finalParams[key] !== null && finalParams[key] !== undefined) {
      formData.append(key, finalParams[key])
    }
  })

  return idPhotoRequest.post('/watermark', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

/**
 * 设置图片KB大小
 * @param {File} imageFile - 图片文件
 * @param {Object} params - 参数
 * @returns {Promise}
 */
export const setKb = (imageFile, params = {}) => {
  const formData = new FormData()
  formData.append('input_image', imageFile)
  
  const defaultParams = {
    kb: 50,
    dpi: 300
  }
  
  const finalParams = { ...defaultParams, ...params }
  
  // 将所有参数添加到 FormData 中
  Object.keys(finalParams).forEach(key => {
    if (finalParams[key] !== null && finalParams[key] !== undefined) {
      formData.append(key, finalParams[key])
    }
  })

  return idPhotoRequest.post('/set_kb', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

/**
 * 证件照裁切
 * @param {File} imageFile - 透明底图片文件
 * @param {Object} params - 参数
 * @returns {Promise}
 */
export const idPhotoCrop = (imageFile, params = {}) => {
  const formData = new FormData()
  formData.append('input_image', imageFile)
  
  const defaultParams = {
    height: 413,
    width: 295,
    face_detect_model: 'mtcnn',
    hd: true,
    dpi: 300,
    head_measure_ratio: 0.2,
    head_height_ratio: 0.45,
    top_distance_max: 0.12,
    top_distance_min: 0.1
  }
  
  const finalParams = { ...defaultParams, ...params }
  
  // 将所有参数添加到 FormData 中
  Object.keys(finalParams).forEach(key => {
    if (finalParams[key] !== null && finalParams[key] !== undefined) {
      formData.append(key, finalParams[key])
    }
  })

  return idPhotoRequest.post('/idphoto_crop', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

export default idPhotoRequest