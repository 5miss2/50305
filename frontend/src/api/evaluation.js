import request from '@/utils/request'

export function getTemplates(params) {
  return request({
    url: '/evaluation/templates',
    method: 'get',
    params
  })
}

export function getTemplate(id) {
  return request({
    url: `/evaluation/templates/${id}`,
    method: 'get'
  })
}

export function createTemplate(data) {
  return request({
    url: '/evaluation/templates',
    method: 'post',
    data
  })
}

export function updateTemplate(id, data) {
  return request({
    url: `/evaluation/templates/${id}`,
    method: 'put',
    data
  })
}

export function deleteTemplate(id) {
  return request({
    url: `/evaluation/templates/${id}`,
    method: 'delete'
  })
}

export function getEvaluations(params) {
  return request({
    url: '/evaluation/evaluations',
    method: 'get',
    params
  })
}

export function getEvaluation(id) {
  return request({
    url: `/evaluation/evaluations/${id}`,
    method: 'get'
  })
}

export function createEvaluation(data) {
  return request({
    url: '/evaluation/evaluations',
    method: 'post',
    data
  })
}

export function updateEvaluation(id, data) {
  return request({
    url: `/evaluation/evaluations/${id}`,
    method: 'put',
    data
  })
}

export function publishEvaluation(id) {
  return request({
    url: `/evaluation/evaluations/${id}/publish`,
    method: 'post'
  })
}

export function startSelfEval(id) {
  return request({
    url: `/evaluation/evaluations/${id}/start-self-eval`,
    method: 'post'
  })
}

export function getMyEvaluations(params) {
  return request({
    url: '/evaluation/my-evaluations',
    method: 'get',
    params
  })
}

export function getMyEvaluationDetail(resultId) {
  return request({
    url: `/evaluation/my-evaluations/${resultId}`,
    method: 'get'
  })
}

export function submitSelfEvaluation(resultId, data) {
  return request({
    url: `/evaluation/my-evaluations/${resultId}/self-evaluate`,
    method: 'post',
    data
  })
}

export function getSubordinatesEvaluations(params) {
  return request({
    url: '/evaluation/subordinates-evaluations',
    method: 'get',
    params
  })
}

export function submitManagerEvaluation(resultId, data) {
  return request({
    url: `/evaluation/subordinates-evaluations/${resultId}/manager-evaluate`,
    method: 'post',
    data
  })
}

export function getEvaluationResults(evaluationId, params) {
  return request({
    url: `/evaluation/evaluations/${evaluationId}/results`,
    method: 'get',
    params
  })
}

export function startManagerEval(id) {
  return request({
    url: `/evaluation/evaluations/${id}/start-manager-eval`,
    method: 'post'
  })
}

export function startCalibrating(id) {
  return request({
    url: `/evaluation/evaluations/${id}/start-calibrating`,
    method: 'post'
  })
}

export function cancelEvaluation(id) {
  return request({
    url: `/evaluation/evaluations/${id}/cancel`,
    method: 'post'
  })
}

export function getPeriodTypes() {
  return request({
    url: '/evaluation/period-types',
    method: 'get'
  })
}

export function getEvaluationTypes() {
  return request({
    url: '/evaluation/evaluation-types',
    method: 'get'
  })
}

export function getStatuses() {
  return request({
    url: '/evaluation/statuses',
    method: 'get'
  })
}
