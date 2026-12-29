(() => {
  const de = JSON.parse(document.getElementById('translations').textContent);
  const changes = [];
  const buttons = document.querySelectorAll('[data-language]');
  const nodes = document.createTreeWalker(document.documentElement, NodeFilter.SHOW_TEXT);
  for (let node = nodes.nextNode(); node; node = nodes.nextNode()) {
    if (node.parentElement.closest('script,style,.languages')) continue;
    const en = node.data;
    const key = en.trim();
    if (Object.hasOwn(de, key)) {
      const german = en.replace(key, () => de[key]);
      changes.push(active => node.data = active ? german : en);
    }
  }
  for (const element of document.querySelectorAll('meta[name=description], [alt], [aria-label]')) {
    for (const attr of ['content', 'alt', 'aria-label']) {
      const en = element.getAttribute(attr);
      if (en && Object.hasOwn(de, en)) {
        changes.push(active => element.setAttribute(attr, active ? de[en] : en));
      }
    }
  }
  function select(lang) {
    document.documentElement.lang = lang;
    for (const change of changes) change(lang === 'de');
    for (const button of buttons) {
      button.setAttribute('aria-pressed', String(button.dataset.language === lang));
    }
    try { localStorage.setItem('portfolio-language', lang); } catch {}
    document.dispatchEvent(new Event('portfolio-language'));
  }
  for (const button of buttons) button.onclick = () => select(button.dataset.language);
  const url = new URL(location.href);
  let initial = url.searchParams.get('lang');
  if (initial) {
    url.searchParams.delete('lang');
    history.replaceState(null, '', url);
  } else {
    try { initial = localStorage.getItem('portfolio-language'); } catch {}
  }
  select(initial === 'de' ? 'de' : 'en');
  window.addEventListener('pageshow', event => {
    if (!event.persisted) return;
    try { select(localStorage.getItem('portfolio-language') || document.documentElement.lang); } catch {}
  });
})();
