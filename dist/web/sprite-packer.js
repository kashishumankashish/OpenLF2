// SPDX-License-Identifier: MIT
// Copyright (c) 2026 OpenLF2 contributors

// tools/pack_sprites.py --raw for the browser: green-screen strips in, the .bmp files of a fighter out. The two must give
// the same picture, so a change to the poses, sizes or placing in one belongs in the other as well.
// Nothing here touches the page or storage. A picture is {width, height, data}, RGBA bytes with straight alpha.
const spritePacker = (() => {
  const DARKEST = 16; // pure black is transparent in the game, so nothing may be darker than this
  const TOLERANCE = 0.35; // how far from pure green the screen may be
  const DEFAULT_COLUMNS = 4; // a strip whose sprites cannot be told apart is cut into this many equal parts
  const SIZES = {small: {height: 55, cell: [120, 120]}, standard: {height: 75, cell: [120, 120]}, large: {height: 88, cell: [120, 120]}, giant: {height: 100, cell: [160, 160]}};
  // The slots, and what the sprites of each show, in this order. idle and walk are loops of any length, fx is an effect.
  const STRIPS = {
    idle: [], walk: [],
    mobility: ['run', 'jump', 'dash', 'crouch', 'guard'],
    attacks: ['punch', 'kick'],
    specials: ['cast', 'rise', 'power'],
    hurt: ['hurt', 'falling', 'lying'],
    fx: []
  };
  const LEAN = {columns: 4, rows: 4, measure: 0, groups: [
    {name: 'move', cells: [0, 1, 2, 3], anchor: ['feet', 'body', 'body', 'body']},
    {name: 'action', cells: [4, 5, 6, 7], anchor: ['body', 'feet', 'feet', 'feet'], lift: [6, 0, 0, 0]},
    {name: 'hurt', cells: [8, 9, 10, 11], anchor: ['feet', 'body', 'body', 'feet'], lift: [0, 20, 0, 0]},
    {name: 'special', cells: [12, 13, 14, 15], anchor: ['feet', 'body', 'body', 'feet']}
  ]};
  // What a pose shows when its strip has no sprite for it.
  const INSTEAD = {jump: 'run', dash: 'run', crouch: 'idle', guard: 'crouch', kick: 'punch', rise: 'cast', power: 'rise',
    falling: 'hurt', lying: 'falling'};
  // Which poses the cells of each group of a layout show; the last one goes on to the end of the group.
  const LEAN_POSES = {move: ['idle', 'walk', 'walk', 'run'], action: ['jump', 'guard', 'punch', 'kick'],
    hurt: ['hurt', 'falling', 'lying', 'crouch'], special: ['cast', 'dash', 'rise', 'power']};
  const LAYOUT_POSES = {
    'idle': ['idle'], 'walk': ['walk'], 'guard': ['guard'], 'guard-broken': ['hurt'], 'run': ['run'], 'brake': ['crouch'],
    'crouch': ['crouch'], 'roll': ['crouch'], 'heavy-carry': ['power'], 'jump-start': ['crouch'], 'jump': ['jump'],
    'dash-jump': ['dash'], 'air-kick': ['jump', 'kick'], 'air-guard': ['guard'], 'pick-up': ['crouch'], 'drink': ['cast'],
    'punch': ['guard', 'punch', 'guard', 'punch'], 'kick': ['guard', 'kick', 'guard'], 'running-strike': ['dash', 'punch'],
    'swing': ['punch'], 'hold': ['cast', 'kick'], 'held': ['hurt'], 'hurt': ['hurt'], 'hurt-behind': ['hurt'],
    'dizzy': ['hurt'], 'fall-back': ['falling'], 'fall-face': ['falling'], 'lying-back': ['lying'], 'lying-face': ['lying'],
    'frozen': ['hurt'], 'burning': ['hurt'],
    'unused': ['idle'], // a helper has no special moves
    // Iron Man
    'arc-bolt': ['guard', 'cast'], 'thruster-dash-start': ['crouch'], 'thruster-dash': ['dash'], 'micro-missiles': ['cast'],
    'ground-slam': ['power', 'crouch'], 'jet-boost-start': ['crouch'], 'jet-boost': ['rise'], 'long-beam': ['power', 'cast'],
    'hover': ['jump'],
    // Hulk
    'clap': ['power', 'cast'], 'charge-start': ['crouch'], 'charge': ['dash'], 'boulder': ['crouch', 'power', 'cast'],
    'leap-start': ['crouch'], 'leap': ['rise', 'jump'], 'leap-landing': ['crouch'], 'ground-pound': ['power', 'crouch'],
    // Spiderman
    'web-shot': ['guard', 'cast'], 'web-zip-start': ['crouch'], 'web-zip': ['dash'], 'web-yank': ['cast'],
    'web-swing-start': ['crouch'], 'web-swing': ['jump'], 'rising-uppercut-start': ['crouch'], 'rising-uppercut': ['rise'],
    // Ghost Rider
    'sausage-lash': ['guard', 'cast'], 'trolley-start': ['crouch'], 'trolley': ['crouch'], 'grease-fire': ['rise', 'punch'],
    'lasso': ['rise', 'power'], 'pressure-cooker': ['guard', 'power'],
    // Rick Sanchez
    'laser-pistol': ['guard', 'cast'], 'portal-blink': ['crouch', 'dash'], 'helper-box': ['crouch', 'cast'],
    'portal-drop': ['rise', 'cast'], 'flask': ['cast'], 'portal-cannon': ['guard', 'cast'],
    // Batman
    'curved-boomerang': ['guard', 'punch'], 'grapple-kick': ['cast', 'cast', 'kick'], 'smoke-vanish': ['crouch', 'dash'],
    'shock-uppercut': ['crouch', 'rise', 'jump'], 'cape-swoop': ['rise', 'kick', 'crouch'],
    // Eren Yeager
    'wire-zip-slash': ['cast', 'dash'], 'spinning-rush': ['punch', 'dash', 'kick'],
    'vertical-launch': ['crouch', 'rise', 'jump', 'punch', 'crouch'], 'giant-shift': ['guard', 'rise', 'power'],
    // his giant
    'growing': ['crouch', 'guard', 'power'], 'roar': ['crouch', 'guard', 'cast', 'power'],
    'kiln-charge': ['crouch', 'run', 'dash', 'punch'], 'shrinking': ['crouch'],
    // Harry Potter
    'sharp-note': ['guard', 'cast', 'rise'], 'trombone-slide': ['jump', 'dash', 'crouch'], 'long-rest': ['rise', 'cast'],
    'wall-of-sound': ['crouch', 'power'], 'brass-stampede': ['rise', 'power', 'cast'],
    // Light Yagami
    'shadow-slash': ['rise', 'cast'], 'tactical-sidestep': ['dash', 'crouch'], 'apple-toss': ['guard', 'punch'],
    'repel-aura': ['crouch', 'power'], 'channeled-judgment': ['rise', 'guard', 'crouch', 'power', 'cast'],
    // The off-duty hero
    'flurry': ['punch'], 'flick': ['guard', 'punch'], 'flip': ['power', 'crouch'], 'hop': ['dash'],
    'big-punch': ['guard', 'punch'], 'yawn': ['power'], 'panic': ['power'], 'sprint': ['run'],
    // Tolliver, and the beast he becomes
    'ringing-drill': ['guard', 'cast', 'dash'], 'change-ringing': ['rise', 'kick'], 'two-echoes': ['crouch', 'cast'],
    'dropped-bell': ['crouch'], 'great-toll': ['guard', 'crouch', 'power'], 'worn-out': ['crouch'],
    'beast-rising': ['crouch', 'crouch', 'power'], 'chain-clapper': ['guard', 'punch'], 'bellow': ['crouch', 'power'],
    'falling-bell': ['rise', 'punch'], 'horn-bolt': ['crouch', 'dash'], 'last-stroke': ['guard', 'cast'],
    // Ash Ketchum
    'capsule': ['cast'], 'volt-dash': ['guard', 'punch'], 'shell-spin': ['crouch', 'punch'],
    'flame-breath': ['cast'], 'vine-whip': ['crouch', 'power'], 'giant-sky-drop': ['guard', 'rise', 'rise', 'cast'],
    // The lamplighter and his four forms
    'cobble-skid': ['crouch'], 'star-lantern': ['rise', 'cast'], 'turn-the-pane': ['cast', 'dash', 'power', 'rise'],
    'tumble': ['crouch'], 'tired': ['crouch'], 'arriving': ['crouch', 'power'], 'coal-slide': ['crouch', 'dash'],
    'spit-sparks': ['guard', 'cast'], 'chimney': ['power', 'crouch'], 'kiln-break': ['crouch', 'guard', 'power'],
    'quick-turn': ['guard'], 'light-out': ['hurt'], 'long-tail': ['crouch', 'kick', 'guard'],
    'ghost-miles': ['crouch', 'dash'], 'dust-devil': ['power', 'rise', 'power'], 'nine-places': ['dash'],
    'horn-first': ['crouch', 'dash'], 'double-applause': ['power', 'cast'], 'knock-on-the-floor': ['rise', 'crouch'],
    'the-anvil': ['guard', 'rise', 'crouch'], 'lance-step': ['guard', 'punch'], 'splinter-volley': ['guard', 'cast'],
    'return-to-sender': ['crouch', 'guard'], 'quartz-hedge': ['rise', 'crouch'], 'cathedral': ['power'],
    // Heisenberg
    'volatile-crystal': ['guard', 'rise', 'cast'], 'barrel-roll': ['crouch', 'cast'], 'toxic-flask': ['guard', 'cast'],
    'frisbee-disc': ['guard', 'cast'], 'auto-turret': ['cast', 'crouch', 'crouch', 'cast']
  };
  // Kinds of moves whose effect stands on the ground; the others are measured from their middle.
  const STANDING_EFFECTS = new Set(['assist', 'blast', 'drop', 'hazard', 'leap', 'strikes', 'transform', 'turret']);

  // Python's round(): halves go to the even number.
  function round(value) {
    const low = Math.floor(value);
    const rest = value - low;
    return rest > 0.5 || (rest === 0.5 && low % 2 !== 0) ? low + 1 : low;
  }
  const clamp = (value, low, high) => Math.min(Math.max(value, low), high);
  function median(values) {
    const sorted = [...values].sort((a, b) => a - b);
    const middle = sorted.length >> 1;
    return sorted.length % 2 ? sorted[middle] : (sorted[middle - 1] + sorted[middle]) / 2;
  }
  // The first item with the smallest key.
  const least = (items, key) => items.reduce((best, item) => key(item) < key(best) ? item : best);
  const solidAt = (picture, x, y) => picture.data[(y * picture.width + x) * 4 + 3] >= 128;

  // ---- Green screen ---------------------------------------------------------------------------------------------

  // Clears the green screen and its spill in place. False when the picture has no green and no transparent background.
  function removeGreen({width, height, data}) {
    const count = width * height;
    // How much green screen is in a pixel: 255 on the screen, 0 or less on any colour that is not mainly green.
    const excess = i => data[i * 4 + 1] - Math.max(data[i * 4], data[i * 4 + 2]);
    const zone = new Uint8Array(count); // 1 screen, 2 next to it
    let screens = 0;
    let transparent = false;
    for (let i = 0; i < count; i++) {
      const alpha = data[i * 4 + 3];
      if (alpha < 128) transparent = true;
      if (alpha > 0 && excess(i) >= (1 - TOLERANCE) * 255) { zone[i] = 1; screens++; }
    }
    if (!screens) return transparent;
    // Only pixels next to the screen can be a mix with it. Green parts further inside belong to the sprite.
    const limit = Math.max(2, round(Math.max(height, 64) / 100));
    let edge = [];
    const visit = (i, found) => {
      if (!zone[i] && excess(i) > 0.04 * 255) { zone[i] = 2; found.push(i); }
    };
    const spread = (i, found) => {
      const x = i % width;
      if (x > 0) visit(i - 1, found);
      if (x < width - 1) visit(i + 1, found);
      if (i >= width) visit(i - width, found);
      if (i < count - width) visit(i + width, found);
    };
    for (let i = 0; i < count; i++) if (zone[i] === 1) spread(i, edge);
    for (let step = 1; step < limit && edge.length; step++) {
      const next = [];
      for (const i of edge) spread(i, next);
      edge = next;
    }
    for (let i = 0; i < count; i++) {
      if (!zone[i]) continue;
      const at = i * 4;
      if (zone[i] === 1) { data[at] = data[at + 1] = data[at + 2] = data[at + 3] = 0; continue; }
      const share = clamp(1 - excess(i) / 255, 0.02, 1); // what is left of the sprite in a mixed pixel
      const red = clamp(data[at] / share, 0, 255);
      const blue = clamp(data[at + 2] / share, 0, 255);
      const green = clamp((data[at + 1] - (1 - share) * 255) / share, 0, 255);
      data[at] = Math.round(red);
      data[at + 1] = Math.round(Math.min(green, Math.max(red, blue)));
      data[at + 2] = Math.round(blue);
      data[at + 3] = Math.round(data[at + 3] * share);
    }
    return true;
  }

  // ---- Finding the sprites --------------------------------------------------------------------------------------

  // [start, end) of every stretch of set entries; stretches closer than `gap` count as one.
  function runs(filled, gap) {
    const found = [];
    for (let i = 0; i < filled.length; i++) {
      if (!filled[i]) continue;
      let end = i + 1;
      while (end < filled.length && filled[end]) end++;
      const last = found[found.length - 1];
      if (last && i - last[1] < gap) last[1] = end; else found.push([i, end]);
      i = end;
    }
    return found;
  }

  // The part of a picture inside a box without its empty edges, or null if it is empty.
  function trim(picture, left = 0, top = 0, right = picture.width, bottom = picture.height) {
    let x0 = right, y0 = bottom, x1 = -1, y1 = -1;
    for (let y = top; y < bottom; y++) {
      for (let x = left; x < right; x++) {
        if (!solidAt(picture, x, y)) continue;
        x0 = Math.min(x0, x); x1 = Math.max(x1, x);
        y0 = Math.min(y0, y); y1 = Math.max(y1, y);
      }
    }
    if (x1 < 0) return null;
    const width = x1 - x0 + 1, height = y1 - y0 + 1;
    const data = new picture.data.constructor(width * height * 4);
    for (let y = 0; y < height; y++) {
      const from = ((y0 + y) * picture.width + x0) * 4;
      data.set(picture.data.subarray(from, from + width * 4), y * width * 4);
    }
    return {width, height, data};
  }

  function cutEqually(picture, count, label, note) {
    const parts = [];
    for (let part = 0; part < count; part++) {
      parts.push(trim(picture, round(picture.width * part / count), 0, round(picture.width * (part + 1) / count)));
    }
    const empty = parts.filter(part => !part).length;
    if (empty) note(`${label}: ${empty} of its ${count} parts are empty`);
    return parts.filter(Boolean);
  }

  // Joins entry `index` of a list of [start, end, area] to the nearest of its neighbours.
  function joinNearest(list, index) {
    const [start, end] = list[index];
    const near = least([index - 1, index + 1].filter(i => i >= 0 && i < list.length),
      i => Math.max(list[i][0] - end, start - list[i][1]));
    const low = Math.min(index, near);
    list.splice(low, 2, [list[low][0], list[low + 1][1], list[low][2] + list[low + 1][2]]);
  }

  // The sprites of a strip, left to right (and top to bottom if it has several rows).
  function cutByGaps(picture, label, note) {
    const {width, height} = picture;
    const gap = Math.max(1, round(height / 100));
    const filledRows = new Uint8Array(height);
    for (let y = 0; y < height; y++) for (let x = 0; x < width && !filledRows[y]; x++) if (solidAt(picture, x, y)) filledRows[y] = 1;
    const bands = runs(filledRows, gap).map(([a, b]) => [a, b, 0]);
    const tall = band => band[1] - band[0];
    while (bands.length > 1) { // a loose hat or spark is not a row: join it to the nearest one
      const index = least(bands.map((_, i) => i), i => tall(bands[i]));
      if (tall(bands[index]) >= Math.max(...bands.map(tall)) * 0.5) break;
      joinNearest(bands, index);
    }
    const sprites = [];
    for (const [top, bottom] of bands) {
      const columns = new Uint32Array(width);
      for (let y = top; y < bottom; y++) for (let x = 0; x < width; x++) if (solidAt(picture, x, y)) columns[x]++;
      let parts = runs(columns, gap).map(([a, b]) => [a, b, columns.subarray(a, b).reduce((sum, value) => sum + value, 0)]);
      const largest = Math.max(...parts.map(part => part[2]));
      parts = parts.filter(part => part[2] >= largest * 0.004); // dirt
      while (parts.length > 1) { // loose bits: join the nearest
        const index = least(parts.map((_, i) => i), i => parts[i][2]);
        if (parts[index][2] >= largest * 0.12) break;
        joinNearest(parts, index);
      }
      const widths = parts.map(tall);
      if (parts.length > 1 && Math.max(...widths) > 1.9 * median(widths)) {
        note(`${label}: one sprite is very wide. If two of them touch, choose how many there are beside the file`);
      }
      for (const [a, b] of parts) sprites.push(trim(picture, a, top, b, bottom));
    }
    return sprites.filter(Boolean);
  }

  // Cleans one uploaded strip (its picture is changed) and cuts it into sprites. count 0 finds them by the gaps.
  function readStrip(name, picture, count, note) {
    const label = name === 'fx' ? 'FX' : name[0].toUpperCase() + name.slice(1);
    if (!removeGreen(picture)) throw new Error(`${label}: the background is neither green (#00FF00) nor transparent`);
    if (!trim(picture)) throw new Error(`${label}: the picture is empty`);
    if (count) return {name, label, sprites: cutEqually(picture, count, label, note)};
    let sprites = cutByGaps(picture, label, note);
    // pack_sprites.py stops here and asks for a number in the file name. On the page nobody renames files.
    const touching = sprites.length === 1 &&
      (STRIPS[name].length > 0 || (name !== 'fx' && sprites[0].width > 2 * sprites[0].height));
    if (touching) {
      note(`${label}: its sprites touch, so it was cut into ${DEFAULT_COLUMNS} equal columns. If that is wrong, choose how many there are beside the file`);
      sprites = cutEqually(picture, DEFAULT_COLUMNS, label, note);
    }
    return {name, label, sprites};
  }

  // ---- Into a cell ----------------------------------------------------------------------------------------------

  // Pillow's resampling: for every output pixel its first input pixel and the weights from there on.
  function weights(from, to, method) {
    const scale = from / to;
    if (method === 'nearest') { // added up step by step as Pillow does, because the rounding decides between two pixels
      let at = scale * 0.5;
      return Array.from({length: to}, () => {
        const entry = [Math.min(Math.floor(at), from - 1), [1]];
        at += scale;
        return entry;
      });
    }
    const sinc = x => x === 0 ? 1 : Math.sin(x * Math.PI) / (x * Math.PI);
    const box = method === 'box';
    const filter = box ? x => x > -0.5 && x <= 0.5 ? 1 : 0 : x => x >= -3 && x < 3 ? sinc(x) * sinc(x / 3) : 0;
    const wide = Math.max(scale, 1);
    const support = (box ? 0.5 : 3) * wide;
    return Array.from({length: to}, (_, i) => {
      const center = (i + 0.5) * scale;
      const first = Math.max(Math.trunc(center - support + 0.5), 0);
      const last = Math.min(Math.trunc(center + support + 0.5), from);
      const values = [];
      for (let x = first; x < last; x++) values.push(filter((x - center + 0.5) / wide));
      const sum = values.reduce((a, b) => a + b, 0);
      return [first, sum ? values.map(value => value / sum) : values];
    });
  }

  // The picture at another size as floats 0-1: colour multiplied by alpha, then alpha.
  function resample(picture, width, height, method) {
    const across = weights(picture.width, width, method);
    const down = weights(picture.height, height, method);
    const rows = new Float32Array(picture.height * width * 4);
    for (let y = 0; y < picture.height; y++) {
      for (let x = 0; x < width; x++) {
        const [first, values] = across[x];
        let r = 0, g = 0, b = 0, a = 0;
        for (let k = 0; k < values.length; k++) {
          const at = (y * picture.width + first + k) * 4;
          const alpha = picture.data[at + 3] / 255 * values[k];
          r += picture.data[at] / 255 * alpha; g += picture.data[at + 1] / 255 * alpha;
          b += picture.data[at + 2] / 255 * alpha; a += alpha;
        }
        rows.set([r, g, b, a], (y * width + x) * 4);
      }
    }
    const out = new Float32Array(width * height * 4);
    for (let y = 0; y < height; y++) {
      const [first, values] = down[y];
      for (let k = 0; k < values.length; k++) {
        const from = (first + k) * width * 4;
        const to = y * width * 4;
        for (let i = 0; i < width * 4; i++) out[to + i] += rows[from + i] * values[k];
      }
    }
    return out;
  }

  function resized(sprite, scale) {
    const width = Math.max(1, round(sprite.width * scale)), height = Math.max(1, round(sprite.height * scale));
    const pixels = resample(sprite, width, height, scale >= 1 ? 'nearest' : scale < 0.5 ? 'box' : 'lanczos');
    const data = new Uint8ClampedArray(width * height * 4);
    for (let at = 0; at < pixels.length; at += 4) {
      const alpha = clamp(pixels[at + 3], 0, 1);
      for (let c = 0; c < 3; c++) data[at + c] = round(clamp(pixels[at + c] / Math.max(alpha, 1e-3), 0, 1) * 255);
      data[at + 3] = alpha >= 0.5 ? 255 : 0; // the game has no half-transparent pixels
    }
    return {width, height, data};
  }

  // The column that goes to the middle of the cell.
  function centerOf(sprite, anchor) {
    const {width, height} = sprite;
    if (anchor === 'feet') { // the middle of what touches the ground
      let first = width, last = -1;
      for (let y = Math.max(0, height - Math.max(2, round(height * 0.08))); y < height; y++) {
        for (let x = 0; x < width; x++) if (solidAt(sprite, x, y)) { first = Math.min(first, x); last = Math.max(last, x); }
      }
      return (first + last) / 2;
    }
    let sum = 0, count = 0;
    for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) if (solidAt(sprite, x, y)) { sum += x; count++; }
    return sum / count;
  }

  const newSheet = (width, height) => ({width, height, rgb: new Uint8Array(width * height * 3)}); // black is transparent

  // Draws a sprite into the cell whose corner is at left, top. Its feet stand `lift` above the lowest row.
  function intoCell(sheet, left, top, sprite, scale, anchor, lift, label, [across, down], center, note) {
    const room = Math.min(across / sprite.width, (down - lift) / sprite.height);
    if (scale > room) {
      note(`${label}: ${round(sprite.width * scale)} x ${round(sprite.height * scale)} is too big for a cell; made ` +
        `${100 - round(room / scale * 100)}% smaller`);
      scale = room;
    }
    const small = trim(resized(sprite, scale));
    if (!small) { note(`${label}: nothing is left of it at this size`); return; }
    const x0 = left + Math.min(Math.max(round(center - centerOf(small, anchor)), 0), Math.max(0, across - small.width));
    const y0 = top + Math.max(0, down - lift - small.height);
    for (let y = 0; y < Math.min(small.height, down); y++) {
      for (let x = 0; x < Math.min(small.width, across); x++) {
        if (!solidAt(small, x, y)) continue;
        const from = (y * small.width + x) * 4, to = ((y0 + y) * sheet.width + x0 + x) * 3;
        const color = small.data.subarray(from, from + 3);
        if (Math.max(color[0], color[1], color[2]) < DARKEST) sheet.rgb.fill(DARKEST, to, to + 3);
        else sheet.rgb.set(color, to);
      }
    }
  }

  // ---- Which sprite goes where ----------------------------------------------------------------------------------

  function placeStrips(strips, layout, posesOf, note) {
    const poses = {};
    for (const strip of strips) {
      const order = STRIPS[strip.name];
      if (!order.length) { poses[strip.name] = strip.sprites.map(sprite => ({sprite, strip})); continue; }
      if (strip.sprites.length > order.length) {
        note(`${strip.label}: ${strip.sprites.length} sprites, used the first ${order.length}: ${order.join(', ')}`);
      }
      order.slice(0, strip.sprites.length).forEach((pose, i) => { poses[pose] = [{sprite: strip.sprites[i], strip}]; });
    }
    for (const strip of strips) { // in order, so that a stand-in can have a stand-in
      for (const pose of STRIPS[strip.name]) {
        if (poses[pose] || !poses[INSTEAD[pose]]) continue;
        note(`${strip.label}: no sprite for ${pose}, shows ${INSTEAD[pose]} instead`);
        poses[pose] = poses[INSTEAD[pose]];
      }
    }
    const placed = new Map();
    for (const group of layout.groups) {
      const wanted = posesOf[group.name];
      if (!wanted) { note(`the cells of "${group.name}" keep their picture, no strip is for them`); continue; }
      const shown = group.cells.map((_, i) => wanted[Math.min(i, wanted.length - 1)]);
      group.cells.forEach((cell, index) => {
        const frames = poses[shown[index]];
        if (!frames) return;
        // A loop is spread over all its cells, so two steps out of four are the opposite ones.
        const same = pose => pose === shown[index];
        const step = shown.slice(0, index).filter(same).length, steps = shown.filter(same).length;
        placed.set(cell, {...frames[Math.floor(step * frames.length / steps)], group, index});
      });
    }
    return placed;
  }

  // The frames of one effect, all at one scale, each as large as fits.
  function effectSheet(strip, {cell: [across, down], columns, rows, stands}, note) {
    const want = columns * rows;
    let sprites = strip.sprites;
    const have = sprites.length;
    if (have !== want) {
      note(`${strip.label}: ${have} sprites for ${want} frames, ` +
        (have > want ? `took ${want} evenly from them` : 'some are used twice'));
      sprites = Array.from({length: want}, (_, i) =>
        sprites[have > want ? round(i * (have - 1) / Math.max(1, want - 1)) : Math.floor(i * have / want)]);
    }
    const scale = Math.min(...sprites.map(sprite => Math.min(across / sprite.width, down / sprite.height)));
    const sheet = newSheet(columns * (across + 1), rows * (down + 1));
    sprites.forEach((sprite, index) => {
      const lift = stands ? 0 : Math.max(0, Math.floor((down - round(sprite.height * scale)) / 2));
      // The middle of the picture, not of its mass, so that a trail does not push it aside.
      const shift = (centerOf(sprite, 'body') - (sprite.width - 1) / 2) * scale;
      intoCell(sheet, index % columns * (across + 1), Math.floor(index / columns) * (down + 1), sprite, scale, 'body', lift,
        strip.label, [across, down], (across - 1) / 2 + shift, note);
    });
    return sheet;
  }

  // A square from the top: head and shoulders.
  function portrait(sprite, width, height) {
    const side = Math.min(sprite.width, sprite.height);
    const left = Math.floor((sprite.width - side) / 2);
    const square = {width: side, height: side, data: new Uint8ClampedArray(side * side * 4)};
    for (let y = 0; y < side; y++) {
      const from = (y * sprite.width + left) * 4;
      square.data.set(sprite.data.subarray(from, from + side * 4), y * side * 4);
    }
    const pixels = resample(square, width, height, 'lanczos');
    const picture = newSheet(width, height);
    for (let i = 0; i < width * height; i++) {
      for (let c = 0; c < 3; c++) picture.rgb[i * 3 + c] = round(clamp(pixels[i * 4 + c], 0, 1) * 255);
    }
    return picture;
  }

  // The whole fighter with a soft dark edge on the blue of the menu panels, as the original fighters have it.
  function smallPicture(sprite) {
    const [across, down] = [40, 45], blue = [50, 77, 154];
    const scale = Math.min(38 / sprite.width, 39 / sprite.height);
    const width = clamp(round(sprite.width * scale), 1, 38), height = clamp(round(sprite.height * scale), 1, 39);
    const pixels = resample(sprite, width, height, scale < 0.5 ? 'box' : 'lanczos'); // colors times alpha
    const top = 41 - height, left = Math.floor((across - width) / 2);
    const alpha = new Float64Array(across * down), color = new Float64Array(across * down * 3);
    for (let y = 0; y < height; y++) {
      for (let x = 0; x < width; x++) {
        const from = (y * width + x) * 4, to = (top + y) * across + left + x;
        alpha[to] = clamp(pixels[from + 3], 0, 1);
        for (let c = 0; c < 3; c++) color[to * 3 + c] = clamp(pixels[from + c], 0, alpha[to]);
      }
    }
    let halo = alpha;
    for (let pass = 0; pass < 2; pass++) { // two 3 x 3 averages: a glow of two pixels
      halo = halo.map((_, index) => {
        const column = index % across, row = Math.floor(index / across);
        let sum = 0;
        for (let y = Math.max(0, row - 1); y <= Math.min(down - 1, row + 1); y++) {
          for (let x = Math.max(0, column - 1); x <= Math.min(across - 1, column + 1); x++) sum += halo[y * across + x];
        }
        return sum / 9;
      });
    }
    const picture = newSheet(across, down);
    for (let i = 0; i < across * down; i++) {
      for (let c = 0; c < 3; c++) {
        const back = blue[c] * (1 - 0.6 * halo[i]);
        picture.rgb[i * 3 + c] = round(clamp(back * (1 - alpha[i]) + color[i * 3 + c] * 255, 0, 255));
      }
    }
    return picture;
  }

  // ---- The whole fighter ----------------------------------------------------------------------------------------

  // target: {layout or null (the 16 cells), size, effect or null, present: his present sheet}. strips: from readStrip.
  // Gives {sheet, effect, face, small}, each null when no strip changes it.
  function pack(target, strips, note) {
    const inOrder = Object.keys(STRIPS).map(name => strips.find(strip => strip.name === name)).filter(Boolean);
    const effectStrip = inOrder.find(strip => strip.name === 'fx');
    const body = inOrder.filter(strip => strip !== effectStrip);
    const result = {sheet: null, effect: null, face: null, small: null};
    if (effectStrip && target.effect) result.effect = effectSheet(effectStrip, target.effect, note);
    else if (effectStrip) note('FX: not used, this fighter has no special with an effect it could replace');
    if (!body.length) return result;

    const layout = target.layout || LEAN;
    const [pitchX, pitchY] = target.layout ? layout.cell || [80, 80] : SIZES[target.size].cell;
    const height = target.layout ? layout.height || 52 : SIZES[target.size].height;
    const cell = [pitchX - 1, pitchY - 1]; // the last column and row of a cell stay empty, the game skips them
    const center = layout.center !== undefined ? layout.center : Math.floor(cell[0] / 2);
    const {width, height: tall} = {width: layout.columns * pitchX, height: layout.rows * pitchY};
    if (target.present.width !== width || target.present.height !== tall) {
      throw new Error(`his sheet is ${target.present.width} x ${target.present.height} pixels, his size needs ${width} x ${tall}`);
    }
    const placed = placeStrips(body, layout, target.layout ? LAYOUT_POSES : LEAN_POSES, note);
    // One scale for everything, so that crouching stays lower than standing.
    let standing = body.filter(strip => strip.name === (body[0].name === 'idle' ? 'idle' : 'walk'))
      .flatMap(strip => strip.sprites);
    if (placed.has(layout.measure)) standing = [placed.get(layout.measure).sprite];
    if (!standing.length) {
      standing = body.flatMap(strip => strip.sprites);
      note('no Idle strip to measure him by, so the middle height of all sprites was used');
    }
    const scale = height / median(standing.map(sprite => sprite.height));

    const sheet = {width, height: tall, rgb: target.present.rgb.slice()};
    for (const [index, item] of [...placed].sort((a, b) => a[0] - b[0])) {
      const setting = (name, otherwise) => {
        const value = item.group[name] === undefined ? otherwise : item.group[name];
        return Array.isArray(value) ? value[item.index] : value;
      };
      const left = index % layout.columns * pitchX, top = Math.floor(index / layout.columns) * pitchY;
      for (let y = top; y < top + pitchY; y++) sheet.rgb.fill(0, (y * width + left) * 3, (y * width + left + pitchX) * 3);
      intoCell(sheet, left, top, item.sprite, scale, setting('anchor', 'feet'), setting('lift', 0),
        `${item.strip.label} for cell ${index}`, cell, center, note);
    }
    result.sheet = sheet;
    if (body[0].name === 'idle') {
      const standingSprite = placed.get(0).sprite;
      result.face = portrait(standingSprite, 120, 120);
      result.small = smallPicture(standingSprite);
    }
    return result;
  }

  // ---- Files ----------------------------------------------------------------------------------------------------

  // A bottom-up 24-bit .bmp.
  function writeBmp({width, height, rgb}) {
    const stride = (width * 3 + 3) & ~3;
    const bytes = new Uint8Array(54 + stride * height);
    const view = new DataView(bytes.buffer);
    view.setUint16(0, 0x424d);
    [[2, bytes.length], [10, 54], [14, 40], [18, width], [22, height], [34, stride * height], [38, 3780], [42, 3780]]
      .forEach(([at, value]) => view.setUint32(at, value, true));
    view.setUint16(26, 1, true);
    view.setUint16(28, 24, true);
    for (let y = 0; y < height; y++) {
      for (let x = 0; x < width; x++) {
        const from = (y * width + x) * 3, to = 54 + (height - 1 - y) * stride + x * 3;
        bytes[to] = rgb[from + 2]; bytes[to + 1] = rgb[from + 1]; bytes[to + 2] = rgb[from];
      }
    }
    return bytes;
  }

  // The uncompressed 8- and 24-bit .bmp files of the pack.
  function readBmp(bytes) {
    const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
    const start = view.getUint32(10, true), palette = 14 + view.getUint32(14, true);
    const width = view.getInt32(18, true), signed = view.getInt32(22, true), height = Math.abs(signed);
    const bits = view.getUint16(28, true);
    if (view.getUint16(0) !== 0x424d || (bits !== 8 && bits !== 24) || view.getUint32(30, true) !== 0) {
      throw new Error('his sheet is not an uncompressed 8- or 24-bit bitmap');
    }
    const stride = (width * bits / 8 + 3) & ~3;
    const sheet = newSheet(width, height);
    for (let y = 0; y < height; y++) {
      const row = start + (signed > 0 ? height - 1 - y : y) * stride;
      for (let x = 0; x < width; x++) {
        const at = bits === 24 ? row + x * 3 : palette + bytes[row + x] * 4;
        sheet.rgb.set([bytes[at + 2], bytes[at + 1], bytes[at]], (y * width + x) * 3);
      }
    }
    return sheet;
  }

  // ---- A fighter's config (fighters/<name>.lua) -----------------------------------------------------------------

  // Comments blanked, positions kept.
  const withoutComments = text => text.replace(/--[^\n]*/g, comment => ' '.repeat(comment.length));

  // The size a config names for the fighter or one of his forms, or null if it has no such form.
  function configSize(text, form) {
    let code = withoutComments(text);
    if (form) {
      const match = new RegExp('\\bforms\\s*=[^]*?\\b' + form + '\\s*=\\s*{').exec(code);
      if (!match) return null;
      code = code.slice(match.index + match[0].length);
    }
    const match = /\bsize\s*=\s*["'](\w+)["']/.exec(code);
    return match ? match[1] : 'standard';
  }

  // The effect an FX strip replaces, that of his first special with a picture of its own: {file, start, end, cell, columns,
  // rows, stands}, start and end being where its file name stands in the text. Null if there is none.
  function configEffect(text, form) {
    const code = withoutComments(text);
    const forms = /\bforms\s*=/.exec(code);
    let start = 0, end = forms ? forms.index : code.length;
    if (form) {
      const own = new RegExp('\\b' + form + '\\s*=\\s*{').exec(code.slice(end));
      if (!own) return null;
      start = end + own.index + own[0].length;
      end = code.length;
    }
    const part = code.slice(start, end);
    const match = /(\bsprite\s*=\s*{\s*file\s*=\s*")([^"]+)"\s*,\s*w\s*=\s*(\d+)\s*,\s*h\s*=\s*(\d+)\s*,\s*rows\s*=\s*(\d+)/.exec(part);
    if (!match) return null;
    const kinds = [...part.slice(0, match.index).matchAll(/\bkind\s*=\s*"(\w+)"/g)];
    const at = start + match.index + match[1].length;
    return {file: match[2], start: at, end: at + match[2].length, cell: [Number(match[3]), Number(match[4])], columns: 1,
      rows: Number(match[5]), stands: kinds.length > 0 && STANDING_EFFECTS.has(kinds[kinds.length - 1][1])};
  }

  return {STRIPS, SIZES, LEAN, readStrip, pack, readBmp, writeBmp, configSize, configEffect};
})();
if (typeof module !== 'undefined') module.exports = spritePacker;
