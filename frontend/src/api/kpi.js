import request from '@/utils/request'

export function getKpiRules(params) {
  return request({
    url: '/kpi/rules',
    method: 'get',
    params
  })
}

export function getKpiRule(id) {
  return request({
    url: `/kpi/rules/${id}`,
    method: 'get'
  })
}

export function createKpiRule(data) {
  return request({
    url: '/kpi/rules',
    method: 'post',
    data
  })
}

export function updateKpiRule(id, data) {
  return request({
    url: `/kpi/rules/${id}`,
    method: 'put',
    data
  })
}

export function deleteKpiRule(id) {
  return request({
    url: `/kpi/rules/${id}`,
    method: 'delete'
  })
}

export function getKpiRulesByPosition(positionId) {
  return request({
    url: `/kpi/rules/position/${positionId}`,
    method: 'get'
  })
}

export function batchCreateKpiRules(data) {
  return request({
    url: '/kpi/rules/batch',
    method: 'post',
    data
  })
}
