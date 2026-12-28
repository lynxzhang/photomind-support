// Hash links always win. Without JavaScript all languages remain reachable.
const languages = Array.from(document.querySelectorAll('.desktop section[lang]'));
if (languages.length) {
  const selectLanguage = () => {
    const preferred = navigator.language.toLowerCase();
    const family = /^zh-(hant|tw|hk|mo)/.test(preferred) ? 'zh-hant' : preferred.split('-')[0];
    const target = document.getElementById(location.hash.slice(1));
    const current = languages.find(section => section.contains(target))
      || languages.find(s => s.lang.toLowerCase().split('-').slice(0,family.split('-').length).join('-') === family)
      || document.getElementById('en');
    for (const section of languages) {
      section.hidden = section !== current;
      const link = document.querySelector('nav a[href="#' + section.id + '"]');
      if (section === current) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    }
    if (current.contains(target)) target.scrollIntoView();
  };
  selectLanguage();
  window.addEventListener('hashchange', selectLanguage);
}

for (const tour of document.querySelectorAll('.tour')) {
  const strips = Array.from(tour.querySelectorAll('.strip'));
  const controls = tour.querySelector('.controls');
  const devices = controls.querySelectorAll('[aria-pressed]');
  const prev = controls.querySelector('.prev');
  const next = controls.querySelector('.next');
  const rtl = getComputedStyle(tour).direction === 'rtl';
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const behavior = () => motion.matches ? 'instant' : 'smooth';
  let current = strips[0];

  function update() {
    const offset = Math.abs(current.scrollLeft);
    prev.disabled = offset < 2;
    next.disabled = offset + current.clientWidth >= current.scrollWidth - 2;
  }
  function choose(index) {
    current = strips[index];
    strips.forEach((strip,i) => {strip.hidden = i !== index;});
    devices.forEach((button,i) => button.setAttribute('aria-pressed', i === index));
    update();
  }
  function move(step) {
    const [first,second] = current.children;
    current.scrollBy({left: (second.offsetLeft - first.offsetLeft) * step, behavior: behavior()});
  }
  controls.hidden = false;
  prev.onclick = () => move(-1);
  next.onclick = () => move(1);
  devices.forEach((button,i) => {button.onclick = () => choose(i);});
  choose(devices.length && /iPad|Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1 ? 1 : 0);
  for (const strip of strips) {
    strip.addEventListener('scroll', update, {passive:true});
    new ResizeObserver(update).observe(strip);
    strip.addEventListener('click', event => {
      const link = event.target.closest('a');
      if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || !window.HTMLDialogElement) return;
      event.preventDefault();
      const dialog = document.createElement('dialog');
      dialog.className = 'viewer';
      dialog.setAttribute('aria-label', tour.querySelector('h2').textContent);
      const row = document.createElement('div');
      const full = new Image();
      const count = document.createElement('span');
      count.dir = 'ltr';
      count.setAttribute('aria-live', 'polite');
      const back = prev.cloneNode(true), forward = next.cloneNode(true);
      const close = document.createElement('button');
      close.textContent = '×';
      close.setAttribute('aria-label',tour.dataset.close);
      close.autofocus = true;
      row.append(back,count,forward,close);
      dialog.append(full,row);
      tour.append(dialog);
      const images = Array.from(strip.querySelectorAll('img'));
      let index = images.indexOf(link.querySelector('img'));
      function show(i) {
        index = (i + images.length) % images.length;
        full.src = images[index].src;
        full.alt = images[index].alt;
        count.textContent = (index+1) + ' / ' + images.length;
      }
      back.disabled = forward.disabled = false;
      back.onclick = () => show(index-1);
      forward.onclick = () => show(index+1);
      close.onclick = () => dialog.close();
      dialog.onclick = e => {if (e.target === dialog) dialog.close();};
      dialog.onkeydown = e => {
        if (!['ArrowLeft','ArrowRight'].includes(e.key)) return;
        e.preventDefault();
        show(index + ((e.key === 'ArrowRight') !== rtl ? 1 : -1));
      };
      dialog.onclose = () => dialog.remove();
      show(index);
      dialog.showModal();
    });
  }
}
