// SPDX-License-Identifier: MIT
// Copyright (c) 2026 OpenLF2 contributors

// The "Custom Sprites" drawer: packs the player's own strips with sprite-packer.js and keeps them in this browser.
// The mods live in Emscripten's temporary filesystem, which is fresh on every visit. So the packed files are kept in
// IndexedDB and written over the pack's own right before the game starts; without a record a fighter has his default art.
// The uploaded strips are kept too: adding one later packs all of them again at one scale, and so does a new version of the
// site that changed the fighter's size or default sheet.

const spriteStore = (() => {
  const storeName = 'fighters';
  async function transact(mode, operation) {
    const database = await new Promise((resolve, reject) => {
      const request = indexedDB.open('openlf2-custom-sprites', 1);
      request.onupgradeneeded = () => request.result.createObjectStore(storeName, {keyPath: 'id'});
      request.onsuccess = () => resolve(request.result);
      request.onerror = () => reject(request.error);
    });
    try {
      return await new Promise((resolve, reject) => {
        const transaction = database.transaction(storeName, mode);
        const request = operation(transaction.objectStore(storeName));
        transaction.oncomplete = () => resolve(request.result);
        transaction.onerror = transaction.onabort = () => reject(transaction.error || request.error);
      });
    } finally {
      database.close();
    }
  }
  return {
    all: () => transact('readonly', store => store.getAll()),
    load: id => transact('readonly', store => store.get(id)),
    save: record => transact('readwrite', store => store.put(record)),
    remove: id => transact('readwrite', store => store.delete(id))
  };
})();

// host: {message(text) for the log, enablePack() ticks the mod and is true if it was off, isRunning()}
const customSprites = host => {
  const PACK = '/mods/multiverse-pack';
  const PACKER_VERSION = 2; // raise it when sprite-packer.js gives another picture for the same strips
  const MAX_PIXELS = 16777216; // iPhones have no larger canvas
  const labels = {idle: 'Idle', walk: 'Walk', mobility: 'Mobility', attacks: 'Attacks', specials: 'Specials', hurt: 'Hurt', fx: 'FX (optional)'};
  const element = id => document.getElementById(id);
  const make = (tag, properties = {}, ...children) => {
    const node = Object.assign(document.createElement(tag), properties);
    node.append(...children);
    return node;
  };

  // ---- The pack's own files -------------------------------------------------------------------------------------

  const originals = new Map(); // what applyAll() wrote over, so that a later pack still starts from the default art
  const exists = path => Module.FS.analyzePath(path).exists;
  const readDefault = path => originals.get(path) || Module.FS.readFile(path);
  const readText = path => new TextDecoder().decode(readDefault(path));
  function overwrite(path, bytes) {
    if (!originals.has(path) && exists(path)) originals.set(path, Module.FS.readFile(path));
    Module.FS.writeFile(path, bytes);
  }

  // Every fighter of the pack: {id, sheet, config, form} or, with a layout of his own, {id, sheet, crafted}.
  function listFighters() {
    const names = Module.FS.readdir(PACK + '/fighters').filter(name => name.endsWith('.lua') && name !== 'index.lua')
      .map(name => name.slice(0, -4));
    const assets = Module.FS.readdir(PACK + '/assets');
    const found = [];
    for (const name of names) {
      const config = `${PACK}/fighters/${name}.lua`;
      const assetOf = suffix => `${PACK}/assets/${name}${suffix}.bmp`;
      if (exists(assetOf(''))) found.push({id: name, sheet: assetOf(''), fx: assetOf('-fx'), face: assetOf('-face'), small: assetOf('-small'), config, form: null});
      for (const file of assets) { // another form of him, such as titan-shifter-giant. He has no portrait of his own
        const form = file.startsWith(name + '-') && /^([a-z0-9_-]+)\.bmp$/.exec(file.slice(name.length + 1));
        if (!form || ['face', 'small', 'fx'].includes(form[1]) || spritePacker.configSize(readText(config), form[1]) === null) continue;
        found.push({id: `${name}-${form[1]}`, sheet: assetOf('-' + form[1]), fx: assetOf(`-${form[1]}-fx`), config, form: form[1]});
      }
    }
    if (exists(PACK + '/crafted')) {
      for (const name of Module.FS.readdir(PACK + '/crafted')) {
        const folder = `${PACK}/crafted/${name}`;
        if (!exists(folder + '/sprites_layout.json')) continue;
        found.push({id: name, sheet: folder + '/assets/fighter.bmp', face: folder + '/assets/portrait.bmp', small: folder + '/assets/small.bmp', crafted: folder});
      }
    }
    return found.sort((a, b) => a.id < b.id ? -1 : 1);
  }

  // What spritePacker.pack needs to know about a fighter, and a signature that changes when any of it does.
  function targetOf(fighter) {
    const target = {layout: null, size: null, effect: null};
    if (fighter.crafted) {
      target.layout = JSON.parse(readText(fighter.crafted + '/sprites_layout.json'));
      if (target.layout.fx) target.effect = {...target.layout.fx, path: `${fighter.crafted}/assets/${target.layout.fx.file}`};
    } else {
      const text = readText(fighter.config);
      target.size = spritePacker.configSize(text, fighter.form);
      if (!spritePacker.SIZES[target.size]) throw new Error(`${fighter.id} has the unknown size "${target.size}"`);
      const layout = `${PACK}/layouts/${fighter.id}.json`; // only fighters with more than the 16 cells have one
      if (exists(layout)) target.layout = JSON.parse(readText(layout));
      const effect = spritePacker.configEffect(text, fighter.form);
      if (effect) {
        const {cell, columns, rows, stands} = effect;
        target.effect = {cell, columns, rows, stands, path: fighter.fx};
      }
    }
    const bytes = readDefault(fighter.sheet);
    let hash = 0;
    for (let i = 0; i < bytes.length; i++) hash = (Math.imul(hash, 31) + bytes[i]) | 0;
    return {...target, present: spritePacker.readBmp(bytes), signature: JSON.stringify([PACKER_VERSION, target, hash])};
  }

  // ---- Packing --------------------------------------------------------------------------------------------------

  async function decode(bytes, label, note) {
    if (![137, 80, 78, 71].every((byte, i) => bytes[i] === byte)) throw new Error(`${label}: this is not a PNG file`);
    const blob = new Blob([bytes], {type: 'image/png'});
    let image;
    try { // the numbers in the file, as Pillow reads them, not converted to the colours of the screen
      image = await createImageBitmap(blob, {colorSpaceConversion: 'none', premultiplyAlpha: 'none'});
    } catch (error) {
      try { image = await createImageBitmap(blob); }
      catch (again) { throw new Error(`${label}: the browser cannot read this PNG`); }
    }
    const shrink = Math.min(1, Math.sqrt(MAX_PIXELS / (image.width * image.height)));
    const width = Math.floor(image.width * shrink), height = Math.floor(image.height * shrink);
    if (shrink < 1) note(`${label}: ${image.width} x ${image.height} is too large for a phone, read at ${width} x ${height}`);
    const canvas = make('canvas', {width, height});
    const context = canvas.getContext('2d', {willReadFrequently: true});
    context.drawImage(image, 0, 0, width, height);
    image.close();
    const {data} = context.getImageData(0, 0, width, height);
    canvas.width = canvas.height = 0; // Safari frees the memory of a canvas late otherwise
    return {width, height, data};
  }

  // sources: {idle: {bytes, name, count}, ...}. One strip at a time, so that only its sprites stay in memory.
  async function packFighter(fighter, sources, progress = () => {}) {
    const target = targetOf(fighter);
    const notes = [], strips = [];
    const note = text => notes.push(text);
    for (const name of Object.keys(spritePacker.STRIPS).filter(slot => sources[slot])) {
      progress(`Packing ${labels[name]}…`);
      await new Promise(resolve => setTimeout(resolve)); // lets the page show it
      const picture = await decode(sources[name].bytes, labels[name], note);
      strips.push(spritePacker.readStrip(name, picture, sources[name].count, note));
    }
    const packed = spritePacker.pack(target, strips, note);
    const files = {};
    const add = (path, sheet) => { if (path && sheet) files[path] = spritePacker.writeBmp(sheet); };
    add(fighter.sheet, packed.sheet);
    add(target.effect && target.effect.path, packed.effect);
    add(fighter.face, packed.face);
    add(fighter.small, packed.small);
    const found = strips.map(strip => `${labels[strip.name]}: ${strip.sprites.length}`);
    return {id: fighter.id, sources, files, ownEffect: Boolean(packed.effect), notes, found, signature: target.signature};
  }

  // Writes everyone's saved art over the pack's. Called once, right before the game starts. Never stops the game.
  async function applyAll() {
    let records = [];
    try { records = await spriteStore.all(); }
    catch (error) { host.message('Custom sprites unavailable: ' + error); }
    if (!records.length || !exists(PACK)) return;
    const fighters = new Map(listFighters().map(fighter => [fighter.id, fighter]));
    for (let record of records) {
      try {
        const fighter = fighters.get(record.id);
        if (!fighter) throw new Error('the pack no longer has this fighter');
        if (record.signature !== targetOf(fighter).signature) {
          record = await packFighter(fighter, record.sources);
          await spriteStore.save(record);
        }
        for (const [path, bytes] of Object.entries(record.files)) overwrite(path, bytes);
        if (record.ownEffect && fighter.config) {
          // His config names a file of his own, because other fighters use the shared effects too. The present text is
          // changed, not the default one: two forms share a config.
          const text = Module.FS.readFile(fighter.config, {encoding: 'utf8'});
          const {start, end} = spritePacker.configEffect(text, fighter.form);
          const name = fighter.fx.split('/').pop().slice(0, -4);
          overwrite(fighter.config, new TextEncoder().encode(text.slice(0, start) + name + text.slice(end)));
        }
        host.message('Custom sprites: ' + record.id);
      } catch (error) {
        host.message(`Custom sprites of ${record.id} not used: ${error.message || error}`);
      }
    }
  }

  // ---- The drawer -----------------------------------------------------------------------------------------------

  const select = element('sprite-fighter'), slots = element('sprite-slots'), status = element('sprite-status');
  const preview = element('sprite-preview'), noteList = element('sprite-notes');
  const saveButton = element('sprite-save'), resetButton = element('sprite-reset'), restartButton = element('sprite-restart');
  const saved = new Set(); // ids with custom art
  let fighters = [], record = null, sources = {}, changed = false, busy = false, stale = false;
  const current = () => fighters.find(fighter => fighter.id === select.value);

  function update() {
    for (const control of element('sprites').querySelectorAll('select, input, button')) control.disabled = busy;
    saveButton.disabled = busy || !changed || !Object.keys(sources).length;
    resetButton.disabled = busy || !record;
    restartButton.hidden = !stale;
    for (const option of select.options) option.textContent = option.value + (saved.has(option.value) ? ' (custom)' : '');
  }

  function drawPreview() {
    const fighter = current();
    const files = record ? record.files : {};
    let sheet = null;
    try { sheet = spritePacker.readBmp(files[fighter.sheet] || readDefault(fighter.sheet)); }
    catch (error) { host.message('Sprite preview: ' + error); }
    preview.hidden = !sheet;
    if (!sheet) return;
    preview.width = sheet.width;
    preview.height = sheet.height;
    const context = preview.getContext('2d');
    const image = context.createImageData(sheet.width, sheet.height);
    for (let i = 0; i < sheet.width * sheet.height; i++) {
      const color = sheet.rgb.subarray(i * 3, i * 3 + 3);
      image.data.set(color[0] || color[1] || color[2] ? [...color, 255] : [0, 0, 0, 0], i * 4); // black is transparent
    }
    context.putImageData(image, 0, 0);
    preview.setAttribute('aria-label', `${record ? 'Custom' : 'Default'} sprite sheet of ${fighter.id}`);
  }

  function drawSlots() {
    slots.replaceChildren(...Object.keys(spritePacker.STRIPS).map(name => {
      const poses = spritePacker.STRIPS[name];
      const source = sources[name];
      const input = make('input', {type: 'file', accept: 'image/png', id: 'sprite-file-' + name});
      input.addEventListener('change', async () => {
        const file = input.files[0];
        if (!file) return;
        const owner = select.value;
        try {
          const bytes = new Uint8Array(await file.arrayBuffer()); // a copy: a phone may take the file away again
          if (owner !== select.value) return;
          sources[name] = {bytes, name: file.name, count: source ? source.count : 0};
          changed = true;
          status.textContent = 'Tap Pack & save when your strips are chosen.';
        } catch (error) {
          status.textContent = `${labels[name]}: could not read the file. ${error.message || error}`;
        }
        drawSlots();
      });
      const slot = make('div', {className: 'sprite-slot'},
        make('label', {htmlFor: input.id, textContent: labels[name]}),
        make('small', {textContent: poses.length ? poses.join(', ') : name === 'fx' ? 'frames of one effect' : 'a loop, any length'}), input);
      if (source) {
        const count = make('select', {ariaLabel: `Number of sprites in ${labels[name]}`},
          ...['auto', 1, 2, 3, 4, 5, 6, 7, 8].map(value => make('option', {value: value === 'auto' ? 0 : value, textContent: value})));
        count.value = source.count;
        count.addEventListener('change', () => { sources[name] = {...sources[name], count: Number(count.value)}; changed = true; update(); });
        const remove = make('button', {type: 'button', textContent: 'Remove', ariaLabel: `Remove ${labels[name]}`});
        remove.addEventListener('click', () => {
          delete sources[name];
          changed = true;
          status.textContent = Object.keys(sources).length ? 'Tap Pack & save to apply it.' : 'No strips left. Use Reset to default to go back to his own art.';
          drawSlots();
        });
        const kept = record && record.sources[name] === source;
        slot.append(make('div', {className: 'sprite-chosen'}, make('span', {textContent: (kept ? 'Saved: ' : 'New: ') + source.name}),
          make('label', {}, 'Sprites ', count), remove));
      }
      return slot;
    }));
    update();
  }

  function show(text) {
    sources = record ? {...record.sources} : {};
    changed = false;
    noteList.replaceChildren(...(record ? record.notes : []).map(note => make('li', {textContent: note})));
    status.textContent = text || (record ? 'Uses your sprites.' : 'Uses his default art.');
    drawSlots();
    drawPreview();
  }

  async function open() {
    const id = select.value;
    let loaded = null;
    let problem = '';
    try { loaded = await spriteStore.load(id) || null; }
    catch (error) { problem = 'Browser storage is unavailable, so sprites cannot be saved here. ' + (error && error.message || ''); }
    if (id !== select.value) return;
    record = loaded;
    show(problem);
  }

  async function work(task) {
    busy = true;
    update();
    try { await task(); }
    catch (error) {
      status.textContent = 'Not saved. ' + (error && error.message || error);
      host.message('Custom sprites: ' + error);
    }
    busy = false;
    update();
  }

  // The files are written when the game starts, so a change while it runs needs a restart.
  const whenSeen = () => {
    stale = stale || host.isRunning();
    return host.isRunning() ? 'Restart the game to see it.' : 'Start the game to see it.';
  };

  saveButton.addEventListener('click', () => work(async () => {
    const fighter = current();
    const packed = await packFighter(fighter, {...sources}, text => { status.textContent = text; });
    if (!Object.keys(packed.files).length) throw new Error(packed.notes[0] || 'Nothing to pack.');
    await spriteStore.save(packed);
    record = packed;
    saved.add(fighter.id);
    // Asks the browser not to clear this site's storage when the phone is short of space.
    if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {});
    const ticked = host.enablePack() ? ' The multiverse-pack mod was switched on.' : '';
    show(`Saved (sprites found: ${packed.found.join(', ')}).${ticked} ${whenSeen()}`);
  }));
  resetButton.addEventListener('click', () => work(async () => {
    const fighter = current();
    if (!confirm(`Delete your sprites for ${fighter.id} and use the default art?`)) return;
    await spriteStore.remove(fighter.id);
    record = null;
    saved.delete(fighter.id);
    show(`${fighter.id} has his default art again. ${whenSeen()}`);
  }));
  restartButton.addEventListener('click', () => location.reload());
  select.addEventListener('change', open);

  // Called when the filesystem is ready.
  async function init() {
    if (!exists(PACK)) return;
    fighters = listFighters();
    if (!fighters.length) return;
    select.replaceChildren(...fighters.map(fighter => make('option', {value: fighter.id, textContent: fighter.id})));
    element('sprites').hidden = false;
    try { for (const entry of await spriteStore.all()) saved.add(entry.id); }
    catch (error) { host.message('Custom sprites unavailable: ' + error); }
    await open();
  }

  return {init, applyAll};
};
