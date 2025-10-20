import request from '@/utils/request'
import {params} from "svgo/plugins/prefixIds";

export function login(data) {
  return request({
    url: '/user/login',
    method: 'post',
    data
  })
}

export function register(data) {
  return request({
    url: '/user/register',
    method: 'post',
    data
  })
}

export function getUserInfo() {
  return request({
    url: '/user/current',
    method: 'get'
  })
}

export function logout() {
  return request({
    url: '/user/logout',
    method: 'post'
  })
}

export function getUserList(params) {
  return request({
    url: '/user/list',
    method: 'get',
    params: params
  })
}

export function updateUser(data) {
  return request({
    url: '/user/update',
    method: 'post',
    data: data
  })
}
