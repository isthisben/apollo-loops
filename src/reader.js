// Optional inline listening for the ten opening selections.
// The original MP3 and synchronized player links also work without this script.
(() => {
  const player = document.createElement('audio');
  player.preload = 'none';
  player.controls = true;
  player.className = 'preview';
  let active;
  for (const [i, row] of [...document.querySelectorAll('main > ol:first-of-type > li')].entries()) {
    const open = row.querySelector('a[href^="index.html#"]');
    const file = row.querySelector('a[href^="clips/"][href$=".mp3"]');
    if (!open || !file) continue;
    const start = Number(open.hash.split('/').pop());
    if (!Number.isFinite(start)) continue;
    const from = Math.floor(start / 60) + ':' + String(start % 60).padStart(2, '0');
    const btn = document.createElement('button');
    btn.className = 'quick-listen';
    btn.type = 'button';
    btn.textContent = '▶ Play from ' + from;
    btn.setAttribute('aria-label', 'Play moment ' + (i + 1) + ' from ' + from);
    const tools = document.createElement('div');
    tools.className = 'tools';
    const transcript = open.cloneNode(false);
    transcript.textContent = 'Synced transcript';
    open.replaceWith();
    const meta = row.querySelector('a[href^="#"]');
    if (meta && meta.previousSibling?.nodeType === Node.TEXT_NODE) {
      meta.previousSibling.textContent = '';
    }
    const quote = row.querySelector('strong');
    if (quote) {
      const voices = quote.textContent.split(/\s+·\s+/);
      quote.replaceChildren(...voices.map(line => {
        const part = document.createElement('span');
        part.textContent = line;
        return part;
      }));
    }
    tools.append(btn, transcript);
    row.append(tools);
    btn.addEventListener('click', () => {
      player.pause();
      if (active !== btn) {
        active = btn;
        row.append(player);
        player.setAttribute('aria-label', 'Moment ' + (i + 1));
        player.src = file.getAttribute('href');
      }
      player.currentTime = start;
      player.play().catch(() => { /* Keep native controls and both links available. */ });
    });
  }
})();
