// The plain HTML includes the clip, the full description and the original file.
(() => {
  const clip = document.getElementById('sign-clip');
  const controls = document.getElementById('seconds');
  const play = document.getElementById('play-sample');
  if (!clip || !controls || !play) return;
  const buttons = [...controls.querySelectorAll('button')];
  const update = () => {
    const second = Math.min(Math.floor(clip.currentTime), buttons.length - 1);
    buttons.forEach((button, i) => {
      if (i === second) button.setAttribute('aria-current', 'true');
      else button.removeAttribute('aria-current');
    });
  };
  buttons.forEach((button, i) => {
    button.addEventListener('click', () => {
      clip.pause();
      clip.currentTime = i;
      update();
    });
  });
  function restorePlayer() {
    clip.controls = true;
    play.hidden = controls.hidden = true;
  }
  play.addEventListener('click', () => {
    if (clip.paused) clip.play().catch(restorePlayer);
    else clip.pause();
  });
  clip.addEventListener('play', () => { play.textContent = 'Pause clip'; });
  clip.addEventListener('pause', () => { play.textContent = clip.ended ? 'Replay clip' : 'Play clip'; });
  const ready = () => {
    if (clip.error || clip.duration !== buttons.length) return;
    update();
    // Native controls obscure the sign at the bottom of the picture.
    clip.controls = false;
    play.hidden = controls.hidden = false;
  };
  clip.addEventListener('loadedmetadata', ready);
  clip.addEventListener('error', restorePlayer);
  for (const event of ['timeupdate', 'seeked', 'ended']) clip.addEventListener(event, update);
  if (clip.readyState >= 1) ready();
})();
