/* 极简事件总线：用于首页数字滚动、地图等跨组件通知（Vue 3 已移除 $on/$emit 实例方法） */
const listeners = new Map()

export const bus = {
  on(event, fn) {
    if (!listeners.has(event)) listeners.set(event, new Set())
    listeners.get(event).add(fn)
  },
  off(event, fn) {
    const set = listeners.get(event)
    if (set) set.delete(fn)
  },
  emit(event, payload) {
    const set = listeners.get(event)
    if (!set) return
    for (const fn of [...set]) fn(payload)
  }
}