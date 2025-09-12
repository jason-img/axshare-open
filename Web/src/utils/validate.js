/**
 * Created by PanJiaChen on 16/11/18.
 */

const usernameRegex = /^[A-Za-z0-9]{3,25}$/
const passwordRegex = /^[A-Za-z0-9]{6,25}$/

/**
 * @param {string} path
 * @returns {Boolean}
 */
export function isExternal(path) {
  return /^(https?:|mailto:|tel:)/.test(path)
}

/**
 * @param {string} username
 * @returns {Error}
 */
export function validUsername(username) {
  // const valid_map = ['admin', 'editor', 'jason']
  // return valid_map.indexOf(username.trim()) >= 0

  if (usernameRegex.test(username) === false) {
    return new Error(`无效的用户名，请输入3-25位字母或数字`)
  }
}

/**
 * @param {string} password
 * @returns {Error}
 */
export function validPassword(password) {
  // TODO 完善密码强度校验规则
  const isValid = passwordRegex.test(password) || password.length > 0
  if (isValid === false) {
    return new Error('密码无效，请输入6-25位字母或数字')
  }
}
