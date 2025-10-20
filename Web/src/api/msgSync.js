import request from '@/utils/request'

export function getMsgList(params) {
  return request({
    url: '/msg_sync/get_list',
    method: 'get',
    params
  })
}

export function createMsg(params) {
  return request({
    url: '/msg_sync/create',
    method: 'post',
    data: params
  })
}

export function editMsg(params) {
  return request({
    url: '/msg_sync/update',
    method: 'post',
    data: params
  })
}
