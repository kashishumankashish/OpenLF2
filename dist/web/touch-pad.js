// SPDX-License-Identifier: MIT
// Copyright (c) 2026 OpenLF2 contributors

// The slide controls' picture: a layer over the game at the screen's own resolution, moved with the fingers at the
// screen's own rate. The game decides what a finger does (scripts/base/ui/touch_gamepad.lua) and says every frame, through
// Module.touchPad, where everything is and which combos there are a move for; the same few distances are followed here, so
// that what a finger drags and what it means never differ.
function createTouchPad(stage, canvas) {
  const names = {f: 'Defend', c: 'Attack', b: 'Jump'};
  const icons = {
    f: '<path d="M12 2.8 19.2 5.4v5.4c0 4.6-2.9 8.3-7.2 10.4-4.3-2.1-7.2-5.8-7.2-10.4V5.4z"/><path d="M12 6.6v10.2"/>',
    c: '<path d="M19.8 4.2 9.4 14.6M19.8 4.2l-4.6.8-8 8M19.8 4.2l-.8 4.6-8 8"/><path d="m5.4 12 6.6 6.6M8.3 15.7l-3.9 3.9"/>',
    b: '<path d="m5.5 12.2 6.5-6.7 6.5 6.7"/><path d="m5.5 18.9 6.5-6.7 6.5 6.7"/>',
    pause: '<path d="M8.5 5.5v13M15.5 5.5v13"/>',
    fast: '<path d="m5 6 6.5 6L5 18M12.5 6l6.5 6-6.5 6"/>'
  };
  const style = document.createElement('style');
  style.textContent = `
    #stage { position: relative; }
    #touch-pad { position: absolute; overflow: hidden; pointer-events: none; font: 600 12px system-ui, sans-serif; color: #fff; contain: strict; opacity: 1; transition: opacity .15s; }
    #touch-pad.off { opacity: 0; }
    #touch-pad > div { position: absolute; left: 0; top: 0; will-change: transform; }
    .pad-disc { --size: calc(var(--r) * 2px); width: var(--size); height: var(--size); margin: calc(var(--r) * -1px) 0 0 calc(var(--r) * -1px); }
    .pad-face { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; box-sizing: border-box; border-radius: 50%;
      border: 1.5px solid rgba(255, 255, 255, .62); background: radial-gradient(circle at 34% 24%, rgba(255, 255, 255, .34), rgba(255, 255, 255, 0) 58%), rgba(var(--tint), .30), rgba(10, 14, 26, .34);
      background: radial-gradient(circle at 34% 24%, rgba(255, 255, 255, .34), rgba(255, 255, 255, 0) 58%), linear-gradient(rgba(var(--tint), .34), rgba(var(--tint), .34)), rgba(10, 14, 26, .36);
      box-shadow: 0 3px 12px rgba(0, 0, 0, .34); transition: transform .14s cubic-bezier(.2, 1.5, .5, 1), box-shadow .12s, border-color .12s; }
    /* The bright state is a second surface that fades in: opacity and transform are all that ever animates. */
    .pad-face::before { content: ''; position: absolute; inset: 0; border-radius: 50%; background: radial-gradient(circle at 34% 24%, rgba(255, 255, 255, .55), rgba(255, 255, 255, 0) 60%), rgba(var(--tint), .82); opacity: 0; transition: opacity .1s; }
    .pad-face > * { position: relative; }
    .pad-face svg { width: 46%; height: 46%; fill: none; stroke: #fff; stroke-width: 1.9; stroke-linecap: round; stroke-linejoin: round; filter: drop-shadow(0 1px 1px rgba(0, 0, 0, .45)); }
    .pad-face span { margin-top: 2%; font-size: calc(var(--r) * .31px); letter-spacing: .02em; line-height: 1.1; text-shadow: 0 1px 2px rgba(0, 0, 0, .6); }
    .pad-f { --tint: 74, 144, 255; }
    .pad-c { --tint: 255, 88, 76; }
    .pad-b { --tint: 52, 199, 123; }
    .pad-small { --tint: 120, 130, 150; }
    .pad-small svg { width: 58%; height: 58%; stroke-width: 2.4; }
    .pad-small.on { --tint: 52, 199, 123; }
    .down .pad-face, .on .pad-face { border-color: #fff; }
    .down .pad-face { transform: scale(1.07); box-shadow: 0 0 0 4px rgba(var(--tint), .30), 0 0 22px rgba(var(--tint), .75); }
    .down .pad-face::before, .on .pad-face::before { opacity: 1; }
    .pad-disc.in-combo { --tint: 151, 105, 255; }
    .pad-disc.docked .pad-face { transform: scale(.84); }
    .pad-disc.host .pad-face { transform: scale(1.24); }
    .pad-disc.host .pad-face > * { opacity: 0; }
    .pad-disc { z-index: 2; } .pad-disc.host { z-index: 1; } .pad-disc.held { z-index: 3; }
    .pad-socket { z-index: 0; border-radius: 50%; box-sizing: border-box; border: 1.5px dashed rgba(255, 255, 255, .55); background: rgba(10, 14, 26, .20); opacity: 0; transition: opacity .15s; }
    .pad-socket.shown { opacity: 1; }
    #touch-pad > .pad-tether { z-index: 0; width: 100px; height: calc(var(--r) * .5px); margin-top: calc(var(--r) * -.25px); border-radius: 99px; transform-origin: 0 50%; background: linear-gradient(90deg, rgba(255, 255, 255, .05), rgba(255, 255, 255, .42)); opacity: 0; }
    .pad-tag { z-index: 4; padding: .3em .8em; border-radius: 99px; white-space: nowrap; font-size: calc(var(--r) * .42px); background: rgb(126, 80, 240); box-shadow: 0 2px 10px rgba(0, 0, 0, .4); opacity: 0; transition: opacity .1s; }
    .pad-tag.shown { opacity: 1; }
    .pad-tag.none { background: rgba(60, 66, 82, .92); color: #aab1c0; }
    .pad-ring { border-radius: 50%; box-sizing: border-box; border: 1.5px solid rgba(255, 255, 255, .55); background: radial-gradient(circle, rgba(10, 14, 26, .18) 40%, rgba(255, 255, 255, .16) 100%); box-shadow: 0 3px 14px rgba(0, 0, 0, .28); }
    .pad-knob { border-radius: 50%; box-sizing: border-box; border: 1.5px solid rgba(255, 255, 255, .85); background: radial-gradient(circle at 34% 24%, rgba(255, 255, 255, .75), rgba(190, 208, 240, .42) 70%); box-shadow: 0 3px 10px rgba(0, 0, 0, .35); }
    .pad-ring, .pad-knob { opacity: 0; transition: opacity .12s; } .pad-ring.shown, .pad-knob.shown { opacity: 1; }`;
  document.head.append(style);

  const layer = document.createElement('div');
  layer.id = 'touch-pad';
  layer.className = 'off';
  layer.setAttribute('aria-hidden', 'true');
  stage.append(layer);
  const add = (className, content = '') => {
    const element = document.createElement('div');
    element.className = className;
    element.innerHTML = content;
    layer.append(element);
    return element;
  };
  const face = (icon, label) => `<div class="pad-face"><svg viewBox="0 0 24 24">${icons[icon]}</svg>${label ? `<span>${label}</span>` : ''}</div>`;
  const buttons = {};
  for (const letter of ['f', 'c', 'b']) {
    buttons[letter] = {letter, socket: add('pad-disc pad-socket'), tether: add('pad-tether'), element: add('pad-disc pad-' + letter, face(letter, names[letter])),
      x: 0, y: 0, r: 1, dx: 0, dy: 0, vx: 0, vy: 0, restX: 0, restY: 0, finger: null};
  }
  const small = {pause: {element: add('pad-disc pad-small', face('pause'))}, fast: {element: add('pad-disc pad-small', face('fast'))}};
  const tag = add('pad-tag');
  const stick = {ring: add('pad-disc pad-ring'), knob: add('pad-disc pad-knob'), x: 0, y: 0, kx: 0, ky: 0, finger: null};

  // ---- What the game says --------------------------------------------------------------------------------------------
  let given = null; // the last text, parsed
  let shownPlaces = '';
  let scale = 1; // CSS pixels for one of the game's
  const fingers = new Map();
  function parse(text) {
    const parts = text.split(';');
    if (parts.length < 10) return null;
    const list = index => parts[index].split(',').map(Number);
    const [left, top, right, bottom] = list(1);
    const [tolerance, passing, least, home] = list(5);
    const [pauseX, pauseY, pauseR] = list(6);
    const [fastX, fastY, fastR, fastOn] = list(7);
    const [stickR, travel, leash] = list(8);
    const places = {};
    for (const index of [2, 3, 4]) {
      const [letter, x, y, r] = parts[index].split(',');
      places[letter] = {x: +x, y: +y, r: +r};
    }
    return {mode: parts[0], left, top, right, bottom, places, tolerance, passing, least, home, pause: {x: pauseX, y: pauseY, r: pauseR},
      fast: {x: fastX, y: fastY, r: fastR, on: fastOn === 1}, stick: {r: stickR, travel, leash},
      moves: {'D+A': parts[9][0] === '1', 'D+J': parts[9][1] === '1', 'D+J+A': parts[9][2] === '1'}};
  }
  // The layer lies exactly on the canvas, whose edges are the ones the game names.
  function fit() {
    if (!given) return;
    const width = canvas.offsetWidth, height = canvas.offsetHeight;
    Object.assign(layer.style, {left: canvas.offsetLeft + 'px', top: canvas.offsetTop + 'px', width: width + 'px', height: height + 'px'});
    scale = width / (given.right - given.left);
    for (const letter in buttons) {
      const button = buttons[letter];
      Object.assign(button, given.places[letter]);
      for (const element of [button.socket, button.tether, button.element]) element.style.setProperty('--r', button.r * scale);
    }
    tag.style.setProperty('--r', buttons.f.r * scale);
    for (const name in small) {
      Object.assign(small[name], given[name]);
      small[name].element.style.setProperty('--r', small[name].r * scale);
      place(small[name].element, small[name].x, small[name].y);
    }
    stick.ring.style.setProperty('--r', given.stick.r * scale);
    stick.knob.style.setProperty('--r', given.stick.r * .46 * scale);
    wake();
  }
  function show(text) {
    const before = given;
    given = parse(text);
    const places = text.slice(0, -4); // all but the moves
    const moved = places !== shownPlaces;
    shownPlaces = places;
    layer.classList.toggle('off', !given);
    if (!given || given.mode === 'pause' || (before && before.mode !== given.mode)) {
      for (const id of [...fingers.keys()]) lift(id);
    }
    if (!given) return;
    mark();
    if (!moved) return;
    const paused = given.mode === 'pause';
    for (const letter in buttons) buttons[letter].element.style.visibility = paused ? 'hidden' : '';
    for (const name in small) small[name].element.style.visibility = given.mode === 'full' ? 'hidden' : '';
    small.fast.element.classList.toggle('on', given.fast.on);
    fit();
  }
  new ResizeObserver(fit).observe(canvas);

  // ---- The fingers ---------------------------------------------------------------------------------------------------
  const gap = (button, x, y) => Math.hypot(x - button.x, y - button.y) - button.r;
  function nearest(x, y) {
    let best = null, bestGap = given.tolerance;
    const candidates = given.mode === 'pause' ? [] : [buttons.f, buttons.c, buttons.b];
    if (given.mode !== 'full') candidates.push(small.pause, small.fast);
    for (const button of candidates) {
      const distance = gap(button, x, y);
      if (distance <= bestGap) { best = button; bestGap = distance; }
    }
    return best;
  }
  function point(event) {
    const box = canvas.getBoundingClientRect();
    return {x: given.left + (event.clientX - box.left) / box.width * (given.right - given.left),
      y: given.top + (event.clientY - box.top) / box.height * (given.bottom - given.top)};
  }
  function grab(finger, button) {
    finger.button = button;
    button.element.classList.add('down');
    if (!button.letter || button.finger) return; // a small button, or one that another finger drags
    button.finger = finger;
    button.element.classList.add('held');
    Object.assign(finger, {home: button, over: button, visited: [button.letter], startX: finger.x, startY: finger.y});
    // It may still be on its way back: from where it is, not in a jump.
    button.restX = button.dx; button.restY = button.dy;
    button.vx = button.vy = 0;
  }
  function down(event) {
    if (!given || event.pointerType === 'mouse') return;
    const at = point(event);
    const finger = {x: at.x, y: at.y, button: null};
    fingers.set(event.pointerId, finger);
    const button = nearest(at.x, at.y);
    if (button) grab(finger, button);
    else if (given.mode !== 'pause' && at.x <= (given.left + given.right) / 2) {
      finger.steers = true;
      if (!stick.finger) steer(finger);
    }
    wake();
  }
  function steer(finger) {
    stick.finger = finger;
    stick.x = finger.x; stick.y = finger.y; stick.kx = stick.ky = 0;
    stick.ring.classList.add('shown');
    stick.knob.classList.add('shown');
  }
  // The nearest a finger came to a button on its way, as the game reckons it.
  function passing(button, ax, ay, bx, by) {
    const dx = bx - ax, dy = by - ay, length = dx * dx + dy * dy;
    const share = length > 0 ? Math.min(1, Math.max(0, ((button.x - ax) * dx + (button.y - ay) * dy) / length)) : 0;
    const x = ax + dx * share, y = ay + dy * share;
    return {distance: gap(button, x, y), x, y, share};
  }
  function move(event) {
    const finger = fingers.get(event.pointerId);
    if (!finger || !given) return;
    const from = {x: finger.x, y: finger.y};
    Object.assign(finger, point(event));
    if (!finger.button && !finger.steers) {
      const button = nearest(finger.x, finger.y);
      if (button) grab(finger, button);
    }
    if (finger.home && given.mode === 'match') {
      const reached = [];
      for (const letter in buttons) {
        const button = buttons[letter];
        if (button === finger.over) continue;
        const pass = passing(button, from.x, from.y, finger.x, finger.y);
        if (pass.distance <= given.passing && pass.distance < gap(finger.over, pass.x, pass.y)
            && Math.hypot(pass.x - finger.startX, pass.y - finger.startY) >= given.least) reached.push({button, share: pass.share});
      }
      reached.sort((a, b) => a.share - b.share);
      for (const {button} of reached) {
        if (button === finger.home && finger.visited.includes('f')) continue;
        finger.over = button;
        if (!finger.visited.includes(button.letter)) finger.visited.push(button.letter);
      }
      if (finger.over !== finger.home && finger.visited.includes('f') && gap(finger.home, finger.x, finger.y) <= -given.home) {
        finger.over = finger.home;
        finger.visited = [finger.home.letter];
      }
      mark();
    }
    wake();
  }
  function lift(id) {
    const finger = fingers.get(id);
    if (!finger) return;
    fingers.delete(id);
    if (finger.button) {
      const held = [...fingers.values()].some(other => other.button === finger.button);
      if (!held) finger.button.element.classList.remove('down');
    }
    if (finger.home) {
      finger.home.finger = null;
      finger.home.element.classList.remove('held');
      mark();
    }
    if (stick.finger === finger) {
      stick.finger = null;
      const next = [...fingers.values()].find(other => other.steers);
      if (next) steer(next);
      else {
        stick.ring.classList.remove('shown');
        stick.knob.classList.remove('shown');
      }
    }
    wake();
  }
  // Which buttons belong to a combo, and its name; a button dragged onto another one docks there.
  function mark() {
    const combo = new Set(), hosts = new Set();
    let name = '', owner = null;
    for (const finger of fingers.values()) {
      if (!finger.home) continue;
      finger.docked = finger.over !== finger.home && gap(finger.over, finger.x, finger.y) <= given.passing + 8;
      if (finger.docked) hosts.add(finger.over);
      if (finger.visited.length < 2) continue;
      const others = finger.visited.filter(letter => letter !== 'f');
      if (others.length < finger.visited.length) {
        owner = finger;
        // Without a move for all three, the last of Attack and Jump counts.
        name = others.length === 2 && given.moves['D+J+A'] ? 'D+J+A' : others[others.length - 1] === 'c' ? 'D+A' : 'D+J';
      }
      if (!owner || given.moves[name]) for (const letter of finger.visited) if (owner || buttons[letter] === finger.over) combo.add(buttons[letter]);
    }
    for (const letter in buttons) {
      const button = buttons[letter], list = button.element.classList;
      const held = [...fingers.values()].some(finger => finger.button === button);
      list.toggle('in-combo', Boolean(owner) && combo.has(button));
      list.toggle('host', hosts.has(button) && !button.finger);
      list.toggle('docked', Boolean(button.finger && button.finger.docked));
      list.toggle('down', held || combo.has(button));
    }
    tag.classList.toggle('shown', Boolean(owner));
    if (owner) {
      tag.textContent = name;
      tag.classList.toggle('none', !given.moves[name]);
    }
  }

  // ---- The movement --------------------------------------------------------------------------------------------------
  function place(element, x, y, more = '') {
    element.style.transform = `translate3d(${((x - given.left) * scale).toFixed(2)}px, ${((y - given.top) * scale).toFixed(2)}px, 0)${more}`;
  }
  let running = false, last = 0;
  function wake() {
    if (running) return;
    running = true;
    last = performance.now();
    requestAnimationFrame(frame);
  }
  function frame(now) {
    if (!given) { running = false; return; }
    const seconds = Math.min(.04, Math.max(.001, (now - last) / 1000));
    last = now;
    let busy = false;
    for (const letter in buttons) {
      const button = buttons[letter], finger = button.finger;
      if (finger) {
        // Exactly with the finger; a jump (docking, coming loose, a new grip) melts away in a few pictures.
        const x = finger.docked ? finger.over.x - button.x : finger.x - finger.startX, y = finger.docked ? finger.over.y - button.y : finger.y - finger.startY;
        if (button.docked !== finger.docked && button.docked !== undefined) { button.restX = button.dx - x; button.restY = button.dy - y; }
        button.docked = finger.docked;
        const fade = Math.exp(-seconds / .035);
        button.restX *= fade; button.restY *= fade;
        button.dx = x + button.restX; button.dy = y + button.restY;
        busy = true;
      } else if (button.dx || button.dy) {
        // Home on a spring with a little overshoot.
        button.docked = undefined;
        for (let step = 0; step < 4; step++) {
          const part = seconds / 4;
          button.vx += (-520 * button.dx - 30 * button.vx) * part; button.vy += (-520 * button.dy - 30 * button.vy) * part;
          button.dx += button.vx * part; button.dy += button.vy * part;
        }
        if (Math.hypot(button.dx, button.dy) < .15 && Math.hypot(button.vx, button.vy) < 4) button.dx = button.dy = button.vx = button.vy = 0;
        else busy = true;
      }
      const away = Math.hypot(button.dx, button.dy);
      place(button.element, button.x + button.dx, button.y + button.dy);
      place(button.socket, button.x, button.y);
      button.socket.classList.toggle('shown', away > button.r * .35);
      button.tether.style.opacity = Math.min(1, away / (button.r * 1.2)).toFixed(2);
      if (away > 1) place(button.tether, button.x, button.y, ` rotate(${Math.atan2(button.dy, button.dx).toFixed(4)}rad) scaleX(${(away * scale / 100).toFixed(4)})`);
    }
    // The combo's name stands above the buttons, where no thumb hides it.
    place(tag, (buttons.b.x + buttons.c.x) / 2, buttons.b.y - buttons.b.r * 1.75, ' translate(-50%, -50%)');
    const steering = stick.finger;
    if (steering) {
      let dx = steering.x - stick.x, dy = steering.y - stick.y;
      const distance = Math.hypot(dx, dy);
      if (distance > given.stick.leash) {
        const share = given.stick.leash / distance;
        dx *= share; dy *= share;
        stick.x = steering.x - dx; stick.y = steering.y - dy;
      }
      const reach = Math.min(1, given.stick.travel / (Math.hypot(dx, dy) || 1));
      stick.kx = dx * reach; stick.ky = dy * reach;
      busy = true;
    }
    place(stick.ring, stick.x, stick.y);
    place(stick.knob, stick.x + stick.kx, stick.y + stick.ky);
    if (busy) requestAnimationFrame(frame);
    else running = false;
  }

  // The page's own listeners (the tap that opens fullscreen) come first and may keep an event to themselves.
  stage.addEventListener('pointerdown', down, true);
  stage.addEventListener('pointermove', move, true);
  for (const name of ['pointerup', 'pointercancel']) stage.addEventListener(name, event => {
    if (name === 'pointerup' && given) move(event);
    lift(event.pointerId);
  }, true);
  return {show};
}
