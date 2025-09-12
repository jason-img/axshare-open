import request from '@/utils/request'

export function getProjectList(params) {
  return request({
    url: '/project/list',
    method: 'get',
    params
  })
}

export function getProjectDetail(params) {
  return request({
    url: '/project/detail',
    method: 'get',
    params
  })
}

export function addProject(params) {
  return request({
    url: '/project/create',
    method: 'post',
    data: params
  })
}

export function updateProject(params) {
  return request({
    url: '/project/edit',
    method: 'post',
    data: params
  })
}

export function deleteProject(params) {
  return request({
    url: '/project/delete',
    method: 'post',
    params
  })
}
