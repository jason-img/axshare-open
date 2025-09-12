import request from '@/utils/request'

export function getVersionList(params) {
  return request({
    url: '/version/list',
    method: 'get',
    params
  })
}

export function getVersionDetail(params) {
  return request({
    url: '/version/detail',
    method: 'get',
    params
  })
}

export function addVersion(params) {
  return request({
    url: '/version/create',
    method: 'post',
    params
  })
}

export function updateVersion(params) {
  return request({
    url: '/version/edit',
    method: 'post',
    data: params
  })
}

export function deleteVersion(params) {
  return request({
    url: '/version/delete',
    method: 'post',
    params
  })
}
