import request from '@/utils/request'

export function getUsers(params) {
  return request({
    url: '/system/users',
    method: 'get',
    params
  })
}

export function getUser(id) {
  return request({
    url: `/system/users/${id}`,
    method: 'get'
  })
}

export function createUser(data) {
  return request({
    url: '/system/users',
    method: 'post',
    data
  })
}

export function updateUser(id, data) {
  return request({
    url: `/system/users/${id}`,
    method: 'put',
    data
  })
}

export function deleteUser(id) {
  return request({
    url: `/system/users/${id}`,
    method: 'delete'
  })
}

export function getDepartments(params) {
  return request({
    url: '/system/departments',
    method: 'get',
    params
  })
}

export function getDepartment(id) {
  return request({
    url: `/system/departments/${id}`,
    method: 'get'
  })
}

export function createDepartment(data) {
  return request({
    url: '/system/departments',
    method: 'post',
    data
  })
}

export function updateDepartment(id, data) {
  return request({
    url: `/system/departments/${id}`,
    method: 'put',
    data
  })
}

export function deleteDepartment(id) {
  return request({
    url: `/system/departments/${id}`,
    method: 'delete'
  })
}

export function getPositions(params) {
  return request({
    url: '/system/positions',
    method: 'get',
    params
  })
}

export function getPosition(id) {
  return request({
    url: `/system/positions/${id}`,
    method: 'get'
  })
}

export function createPosition(data) {
  return request({
    url: '/system/positions',
    method: 'post',
    data
  })
}

export function updatePosition(id, data) {
  return request({
    url: `/system/positions/${id}`,
    method: 'put',
    data
  })
}

export function deletePosition(id) {
  return request({
    url: `/system/positions/${id}`,
    method: 'delete'
  })
}
