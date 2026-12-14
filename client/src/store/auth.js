/**
 * 认证状态：轻量 localStorage 方案（M1 范围，Vuex 在业务复杂后引入）
 * 保存 pt_token / pt_user，提供登录/登出/角色判断工具函数
 */
export function saveSession(token, user) {
  localStorage.setItem('pt_token', token);
  localStorage.setItem('pt_user', JSON.stringify(user));
}

export function clearSession() {
  localStorage.removeItem('pt_token');
  localStorage.removeItem('pt_user');
}

export function currentUser() {
  try {
    return JSON.parse(localStorage.getItem('pt_user') || 'null');
  } catch (e) {
    return null;
  }
}

export function dashboardPath(role) {
  return `/${role}/dashboard`;
}
