import request from '@/utils/request'

export function getPerformanceLevels() {
  return request({
    url: '/result/levels',
    method: 'get'
  })
}

export function createPerformanceLevel(data) {
  return request({
    url: '/result/levels',
    method: 'post',
    data
  })
}

export function updatePerformanceLevel(id, data) {
  return request({
    url: `/result/levels/${id}`,
    method: 'put',
    data
  })
}

export function deletePerformanceLevel(id) {
  return request({
    url: `/result/levels/${id}`,
    method: 'delete'
  })
}

export function getLevelTypes() {
  return request({
    url: '/result/levels/types',
    method: 'get'
  })
}

export function getDistributions(params) {
  return request({
    url: '/result/distributions',
    method: 'get',
    params
  })
}

export function createDistribution(data) {
  return request({
    url: '/result/distributions',
    method: 'post',
    data
  })
}

export function updateDistribution(id, data) {
  return request({
    url: `/result/distributions/${id}`,
    method: 'put',
    data
  })
}

export function deleteDistribution(id) {
  return request({
    url: `/result/distributions/${id}`,
    method: 'delete'
  })
}

export function calculateLevels(evaluationId) {
  return request({
    url: `/result/evaluations/${evaluationId}/calculate-levels`,
    method: 'post'
  })
}

export function calibrateResult(resultId, data) {
  return request({
    url: `/result/results/${resultId}/calibrate`,
    method: 'post',
    data
  })
}

export function checkDistribution(evaluationId) {
  return request({
    url: `/result/evaluations/${evaluationId}/check-distribution`,
    method: 'get'
  })
}

export function completeEvaluation(evaluationId) {
  return request({
    url: `/result/evaluations/${evaluationId}/complete`,
    method: 'post'
  })
}

export function getResultDetail(resultId) {
  return request({
    url: `/result/results/${resultId}`,
    method: 'get'
  })
}
