let timer = null

export function toast(msg) {
  const el = document.getElementById('toast')
  if (!el) return
  el.textContent = msg
  el.classList.add('is-show')
  clearTimeout(timer)
  timer = setTimeout(() => el.classList.remove('is-show'), 2600)
}