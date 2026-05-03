import request from '@/utils/request'

export function getIndicators(params) {
  return request({
    url: '/indicator/indicators',
    method: 'get',
    params
  })
}

export function getIndicator(id) {
  return request({
    url: `/indicator/indicators/${id}`,
    method: 'get'
  })
}

export function createIndicator(data) {
  return request({
    url: '/indicator/indicators',
    method: 'post',
    data
  })
}

export function updateIndicator(id, data) {
  return request({
    url: `/indicator/indicators/${id}`,
    method: 'put',
    data
  })
}

export function deleteIndicator(id) {
  return request({
    url: `/indicator/indicators/${id}`,
    method: 'delete'
  })
}

export function getIndicatorTypes() {
  return request({
    url: '/indicator/indicators/types',
    method: 'get'
  })
}

export function getIndicatorCategories() {
  return request({
    url: '/indicator/indicators/categories',
    method: 'get'
  })
}
