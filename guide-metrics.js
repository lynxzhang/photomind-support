// Only the published English acquisition pages include this script.
(() => {
  if (location.hostname !== 'lynxzhang.github.io' || navigator.doNotTrack === '1' ||
      window.doNotTrack === '1' || navigator.globalPrivacyControl === true) return;

  const canonical = document.querySelector('link[rel="canonical"]');
  if (!canonical) return;
  const page = new URL(canonical.href);
  if (page.origin !== location.origin || !page.pathname.startsWith('/photomind-support/')) return;

  const storageKey = 'photomind-guide-source';
  const channels = ['chatgpt', 'google', 'bing', 'app-store', 'other', 'internal', 'direct'];
  function entrySource() {
    const tagged = new URLSearchParams(location.search).get('utm_source');
    if (tagged === 'chatgpt.com' || tagged === 'chatgpt') return 'chatgpt';
    if (!document.referrer) return 'direct';
    const referrer = new URL(document.referrer);
    if (referrer.origin === page.origin && referrer.pathname.startsWith('/photomind-support/')) {
      try {
        const previous = sessionStorage.getItem(storageKey);
        if (channels.includes(previous)) return previous;
      } catch { /* Storage is optional. */ }
      return 'internal';
    }
    const host = referrer.hostname;
    if (host === 'chatgpt.com' || host === 'chat.openai.com') return 'chatgpt';
    if (/^(www\.)?google\.(com|[a-z]{2}|com\.[a-z]{2}|co\.[a-z]{2})$/.test(host)) return 'google';
    if (host === 'bing.com' || host === 'www.bing.com') return 'bing';
    if (host === 'apps.apple.com') return 'app-store';
    return 'other';
  }
  const source = entrySource();
  try { sessionStorage.setItem(storageKey, source); } catch { /* Private storage may be disabled. */ }

  function record(name) {
    // Only a canonical path and a fixed source category leave the page.
    const payload = {
      website: '136d97c4-da65-4763-a185-35a1c18f92af',
      hostname: page.hostname,
      url: page.pathname + '?utm_source=' + source
    };
    if (name) payload.name = name;
    fetch('https://www.getspeakeys.com/insight/api/send', {
      method: 'POST', mode: 'no-cors', credentials: 'omit', referrerPolicy: 'no-referrer',
      keepalive: true, body: JSON.stringify({ type: 'event', payload })
    }).catch(() => {});
  }

  record();
  function storeClick(event) {
    if (event.defaultPrevented || !event.isTrusted) return;
    const link = event.target instanceof Element && event.target.closest('a[href]');
    if (link && link.hostname === 'apps.apple.com' && /\/id6813139494\/?$/.test(link.pathname)) {
      record('app-store-click');
    }
  }
  document.addEventListener('click', storeClick);
  document.addEventListener('auxclick', event => { if (event.button === 1) storeClick(event); });
})();
