import request from '@/utils/request'

export function getSalaryRules(params) {
  return request({
    url: '/salary/rules',
    method: 'get',
    params
  })
}

export function getSalaryRule(id) {
  return request({
    url: `/salary/rules/${id}`,
    method: 'get'
  })
}

export function createSalaryRule(data) {
  return request({
    url: '/salary/rules',
    method: 'post',
    data
  })
}

export function updateSalaryRule(id, data) {
  return request({
    url: `/salary/rules/${id}`,
    method: 'put',
    data
  })
}

export function deleteSalaryRule(id) {
  return request({
    url: `/salary/rules/${id}`,
    method: 'delete'
  })
}

export function getBonusTypes() {
  return request({
    url: '/salary/rules/bonus-types',
    method: 'get'
  })
}

export function getCalculationMethods() {
  return request({
    url: '/salary/rules/calculation-methods',
    method: 'get'
  })
}

export function getCalculations(params) {
  return request({
    url: '/salary/calculations',
    method: 'get',
    params
  })
}

export function getCalculation(id) {
  return request({
    url: `/salary/calculations/${id}`,
    method: 'get'
  })
}

export function calculateBonus(evaluationId) {
  return request({
    url: `/salary/evaluations/${evaluationId}/calculate-bonus`,
    method: 'post'
  })
}

export function markCalculationPaid(calcId, data) {
  return request({
    url: `/salary/calculations/${calcId}/mark-paid`,
    method: 'post',
    data
  })
}

export function getMySalary(params) {
  return request({
    url: '/salary/my-salary',
    method: 'get',
    params
  })
}

export function batchMarkPaid(data) {
  return request({
    url: '/salary/calculations/batch-mark-paid',
    method: 'post',
    data
  })
}
