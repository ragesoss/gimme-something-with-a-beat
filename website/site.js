// SPDX-License-Identifier: GPL-3.0-only
(() => {
  const get = id => document.getElementById(id);
  const toggle = document.querySelector('.nav-toggle');
  const close = () => toggle.setAttribute('aria-expanded', 'false');
  toggle.hidden = false;
  toggle.onclick = () => toggle.setAttribute('aria-expanded', toggle.getAttribute('aria-expanded') !== 'true');
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
      close();
      toggle.focus();
    }
  });
  document.addEventListener('click', e => { if (!toggle.contains(e.target)) close(); });

  const toc = document.querySelector('.contents');
  if (toc && matchMedia('(max-width: 940px)').matches) toc.open = false;
  const search = get('filter');
  if (search) {
    const shelves = [...document.querySelectorAll('.shelves section')];
    const update = () => {
      let found = 0;
      const filter = search.value.trim().toLowerCase();
      for (const group of shelves) {
        let count = 0;
        const topic = group.querySelector('h2').textContent;
        for (const li of group.querySelectorAll('li')) {
          li.hidden = !(topic+' '+li.firstChild.textContent).toLowerCase().includes(filter);
          if (!li.hidden) count++;
        }
        group.hidden = !count;
        document.querySelector('.shelves nav a[href="#'+group.id+'"]').hidden = !count;
        found += count;
      }
      get('matches').value = found ? found+(found===1?' essay':' essays') : 'No matches. Try a shorter word.';
    };
    search.parentNode.hidden = false;
    search.addEventListener('input', update);
    window.addEventListener('pageshow', update);
    update();
  }
  // Browser back keeps the original section, scroll position and exercise settings.
  const from = document.referrer && new URL(document.referrer);
  if (document.body.classList.contains('player') && from && from.origin === location.origin &&
      from.pathname.startsWith(new URL('studies/',location.href).pathname) && history.length > 1) {
    const back = document.createElement('button');
    back.className = 'return';
    back.textContent = '← Back to essay';
    const arrival = location.href;
    back.onclick = () => {
      if (location.href === arrival) history.back();
      else location.assign(from);
    };
    toggle.before(back);
  }

  const samples = document.querySelectorAll('a.sample');
  if (samples.length) {
    const audio = new Audio();
    let playing;
    function clear() {
      if (playing) {
        playing.removeAttribute('data-playing');
        playing.removeAttribute('aria-label');
      }
      playing = null;
    }
    for (const link of samples) {
      link.addEventListener('click', e => {
        if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
        e.preventDefault();
        audio.pause();
        const stop = playing === link;
        clear();
        if (stop) return;
        audio.src = link.href;
        playing = link;
        link.dataset.playing = 'true';
        link.setAttribute('aria-label','Stop '+link.textContent);
        audio.play().catch(err => {
          if (playing === link && err.name !== 'AbortError') {
            clear();
            location.href = link.href;
          }
        });
      });
    }
    audio.onended = clear;
    window.addEventListener('pagehide', () => {audio.pause(); clear();});
  }

  const sound = get('opening');
  if (!sound) return;
  const needle = get('needle'), play = get('play'), hint = get('hint');
  const modes = [...document.querySelectorAll('#modes button')];
  const clues = {
    question:'Press play, then add a count. Listen for the third note.',
    90:'Straight eighths. The third note falls between beats 2 and 3.',
    120:'Swung eighths. The third note lands on beat 3.'
  };
  function grid(clip) {
    get('pulse').replaceChildren();
    const n = Number(clip)/30 || 0;
    for (let j=0;j<n;j++) {
      const tick = document.createElementNS('http://www.w3.org/2000/svg','text');
      tick.setAttribute('x', 20+480*j/n);
      tick.setAttribute('y', 187);
      tick.setAttribute('font-size', 19);
      tick.setAttribute('text-anchor','middle');
      tick.textContent = j+1;
      get('pulse').append(tick);
    }
    hint.textContent = clues[clip];
  }
  let frame;
  function draw() {
    needle.setAttribute('transform','translate('+240*sound.currentTime+' 0)');
    frame = requestAnimationFrame(draw);
  }
  function state(on) {
    cancelAnimationFrame(frame);
    play.setAttribute('aria-label',on?'Stop four notes':'Play four notes');
    play.querySelector('path').setAttribute('d',on?'M5 5H19V19H5Z':'M6 3L21 12L6 21Z');
    needle.setAttribute('visibility',on?'visible':'hidden');
    if (on) draw();
  }
  function begin() {
    sound.currentTime = 0;
    sound.play().catch(err => {
      if (err.name !== 'AbortError') hint.textContent = 'Playback unavailable. Try the listening room.';
    });
  }
  for (const mode of modes) {
    mode.onclick = () => {
      const running = !sound.paused;
      sound.pause();
      for (const button of modes) button.setAttribute('aria-pressed',button === mode);
      const clip = mode.dataset.clip;
      sound.src = 'audio/jam-'+clip+'.wav';
      grid(clip);
      if (running) begin();
    };
  }
  play.disabled = false;
  play.onclick = () => sound.paused ? begin() : sound.pause();
  sound.onplay = () => state(true);
  sound.onpause = sound.onended = () => state(false);
  window.addEventListener('pagehide', () => sound.pause());
})();
