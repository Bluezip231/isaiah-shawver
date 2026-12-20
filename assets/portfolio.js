const get = s => document.querySelector(s)
const menu = get('.mobile-toggle')
const nav = get('nav')
if(menu) {
  function closeMenu() {
    menu.setAttribute('aria-expanded','false')
    nav.classList.remove('opened')
  }
  menu.addEventListener('click', e => {
    const opening = nav.classList.toggle('opened')
    menu.setAttribute('aria-expanded', String(opening))
    if(opening && e.detail===0) get('#links a').focus()
  })
  document.addEventListener('click', e => {
    if(!menu.contains(e.target)) closeMenu()
  })
  document.addEventListener('keydown', e => {
    if(e.key === 'Escape' && nav.classList.contains('opened')) {
      closeMenu()
      menu.focus()
    }
  })
  nav.addEventListener('focusout',e=>{
    if(e.relatedTarget && !nav.contains(e.relatedTarget)) closeMenu()
  })
}
const view = get('.view')
if(view) {
  function setLayout(name) {
    get('.projects').classList.toggle('list', name === 'list')
    view.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.mode===name)))
  }
  view.addEventListener('click', e => {
    const item=e.target.closest('[data-mode]')
    if(!item) return
    setLayout(item.dataset.mode)
    try { sessionStorage.setItem('project-layout',item.dataset.mode) } catch {}
  })
  try { setLayout(sessionStorage.getItem('project-layout') || 'grid') } catch {}
}
const copy = get('[data-copy]')
if(copy && navigator.clipboard) {
  copy.hidden=false
  copy.addEventListener('click', async () => {
    const status=get('.copy-status')
    try {
      await navigator.clipboard.writeText('hi@ishawver.com')
      status.textContent='Email address copied'
    } catch {
      const range = document.createRange()
      range.selectNodeContents(get('.email'))
      window.getSelection().removeAllRanges()
      window.getSelection().addRange(range)
      status.textContent='Address selected. Choose Copy.'
    }
    clearTimeout(copy._reset)
    copy._reset=setTimeout(()=>status.textContent='',3500)
  })
}
const art=get('#illustration')
if(art && art.showModal) {
  get('.expand').addEventListener('click', e => {
    e.preventDefault()
    const image=art.querySelector('img')
    image.src=image.dataset.large
    art.showModal()
  })
  art.addEventListener('click', e => {
    if(e.target===art || e.target.closest('button')) art.close()
  })
}
const sample = get('.sample')
if(sample) {
  const choices = [...sample.querySelectorAll('button')]
  const response = get('.response')
  const status=get('.sample-status')
  choices.forEach((button,index) => {
    button.addEventListener('click',()=>{
      choices.forEach(item=>item.setAttribute('aria-pressed',String(button===item)))
      const template=get('#choice'+index)
      response.replaceChildren(template.content.cloneNode(true))
      status.textContent = response.querySelector('h3').textContent + ' ' + response.querySelector('p').textContent
    })
  })
}
document.documentElement.classList.add('ready')
const motionControl = get('.motion-toggle')
if (motionControl) {
  const scene = get('.hero')
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)')
  let stopped = false, onscreen = true
  function syncScene() {
    scene.classList.toggle('moving', !reduce.matches)
    scene.classList.toggle('rest', stopped || !onscreen || document.hidden)
    motionControl.hidden = reduce.matches
    motionControl.classList.toggle('paused', stopped)
    const label = stopped ? 'Resume illustration' : 'Pause illustration'
    motionControl.setAttribute('aria-label', label)
    motionControl.title = label
  }
  motionControl.addEventListener('click', () => { stopped = !stopped; syncScene() })
  reduce.addEventListener('change', syncScene)
  document.addEventListener('visibilitychange', syncScene)
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(entries => {
      onscreen = entries[0].isIntersecting
      syncScene()
    }).observe(scene)
  }
  syncScene()
}
