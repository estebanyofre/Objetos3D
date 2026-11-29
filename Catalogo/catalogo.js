'use strict';

const $ = (id) => document.getElementById(id);
const isFile = location.protocol === 'file:';
const editHome = 'http://127.0.0.1:8765/index.html';
const approvalLabels = { pendiente: 'Pendiente', aprobado: 'Aprobado', rechazado: 'Rechazado' };
const humanLabels = {
  pendiente: 'Pendiente de verificación',
  sin_observaciones: 'Sin observaciones',
  requiere_revision: 'Requiere revisión',
  corregido: 'Corregido · revisar de nuevo',
};
const humanBadge = { requiere_revision: 'issue', sin_observaciones: 'ok', corregido: 'fix' };
const cards = new Map();
let inventory = [];
let editable = false;
let prefabs = {};
let editing = null;
let saving = false;
let requestedReview = new URLSearchParams(location.search).get('objeto');
let viewerLibrary;
let modelRequest;
let modelBlobUrl;
let activeTags = new Set();
let cloudChips = new Map();

function node(tag, text, className) {
  const element = document.createElement(tag);
  if (text != null) element.textContent = text;
  if (className) element.className = className;
  return element;
}

function revision(asset) {
  return {
    approvals: { aaa: asset.approvals?.aaa ?? 'pendiente', realism: asset.approvals?.realism ?? 'pendiente' },
    humanReview: { status: asset.humanReview?.status ?? 'pendiente', comment: asset.humanReview?.comment ?? '' },
  };
}

function assetPath(path) {
  return typeof path === 'string' && /^assets\/city-\d{3,}\/[\w./-]+$/.test(path) && !path.split('/').includes('..') ? path : '';
}

function link(label, href) {
  const element = node('a', label);
  element.href = href;
  return element;
}

function dimensions(asset) {
  return asset.dimensions?.map((n) => Number(n).toFixed(3)).join(' × ') || '';
}

function technicalDetails(asset) {
  const details = node('details');
  const list = node('dl');
  const field = (label, value) => list.append(node('dt', label), node('dd', value || 'Pendiente'));
  const variant = asset.variant;
  field('Tipo', asset.type);
  if (variant) {
    field('Apertura', variant.opening);
    field('Marco, ancho × alto', `${Number(variant.frameWidth).toFixed(2)} × ${Number(variant.frameHeight).toFixed(2)} m`);
    field('Modelo de origen', variant.variantOf);
    const widths = variant.measuredLeafWidthsMeters ?? variant.leafWidths;
    if (widths?.length) field('Ancho de hojas sin marco', widths.map((n) => `${Math.round(n * 100)} cm`).join(' · '));
  }
  field('Medidas X × Y × Z en Blender, metros', dimensions(asset));
  field('Triángulos por LOD', Object.entries(asset.triangleCountByLod ?? {}).map(([level, count]) => `${level} ${count.toLocaleString('es')}`).join(' · '));
  field('Materiales', asset.materials?.join(', '));
  const resolutions = new Set((asset.materialProfiles ?? []).filter((p) => p.resolution)
    .map((p) => p.textureDimensions?.join(' × ') ?? `${p.resolution} (lado mayor)`));
  field('Resoluciones de mapas, píxeles', [...resolutions].sort().join(', '));
  field('Procedencia del inventario', asset.source);
  if (asset.modelSource) field('Origen del modelo', asset.modelSource);
  field('Animaciones', asset.animations?.join(', ') || 'Sin clips registrados');
  field('URP', asset.urp);
  field('HDRP', asset.hdrp);
  field('Observaciones técnicas', asset.quality?.notes);
  details.append(node('summary', 'Ficha técnica y validación'), list);
  return details;
}

function makeCard(asset) {
  const card = node('article');
  card.id = asset.id;
  const thumbnail = assetPath(asset.thumbnail);
  if (thumbnail) {
    const image = node('img');
    image.alt = asset.name;
    image.loading = 'lazy';
    image.src = thumbnail;
    card.append(image);
  } else {
    card.append(node('div', 'Miniatura pendiente', 'empty'));
  }
  if (assetPath(asset.web)) {
    const button = node('button', 'Ver en 3D', 'primary viewer-button');
    button.type = 'button';
    button.addEventListener('click', () => showModel(asset));
    card.append(button);
  }
  const body = node('div');
  body.append(node('small', `${asset.id} · ${asset.category} · ${asset.status}`), node('h2', asset.name));
  if (asset.tags?.length) {
    const tags = node('p', null, 'tags');
    for (const tag of asset.tags) {
      const chip = node('button', tag, 'tag-chip');
      chip.type = 'button';
      chip.dataset.tag = tag;
      chip.setAttribute('aria-pressed', String(activeTags.has(tag)));
      chip.addEventListener('click', () => toggleTag(tag));
      tags.append(chip);
    }
    body.append(tags);
  }
  if (asset.description) body.append(node('p', asset.description));
  if (asset.quality && asset.fbx) {
    const q = asset.quality;
    body.append(node('p', `Dictamen técnico: ${q.level} · ${q.result}${q.reviewed && q.date ? ` (${q.date})` : ''}`,
      `badge ${q.result === 'Pasa' ? 'ok' : ''}`));
  }
  const { approvals, humanReview } = revision(asset);
  for (const [label, state] of [['AAA', approvals.aaa], ['Realismo', approvals.realism]]) {
    body.append(node('span', `${label}: ${approvalLabels[state] ?? 'Pendiente'}`,
      `badge ${state === 'aprobado' ? 'ok' : state === 'rechazado' ? 'issue' : ''}`));
  }
  body.append(node('span', humanLabels[humanReview.status] ?? humanLabels.pendiente, `badge ${humanBadge[humanReview.status] ?? ''}`));
  if (humanReview.comment) body.append(node('p', humanReview.comment, 'comment'));
  const correction = asset.humanReview?.correction;
  if (humanReview.status === 'corregido' && correction?.summary) {
    body.append(node('p', `Corrección (${correction.date ?? ''}, paso ${correction.step ?? '?'}): ${correction.summary}`, 'comment correction'));
  }
  const actions = node('div');
  if (editable) {
    const edit = node('button', 'Editar revisión', 'primary review-action');
    edit.type = 'button';
    edit.setAttribute('aria-label', `Editar revisión de ${asset.name}`);
    edit.addEventListener('click', () => openEditor(asset));
    actions.append(edit);
  } else {
    const edit = link('Editar revisión', `${editHome}?objeto=${encodeURIComponent(asset.id)}`);
    edit.className = 'primary review-action';
    edit.setAttribute('aria-label', `Editar revisión de ${asset.name} en el catálogo local`);
    actions.append(edit);
  }
  body.append(actions);
  body.append(technicalDetails(asset));
  const links = node('div', null, 'links');
  for (const [label, path] of [['Blender', asset.blend], ['FBX', asset.fbx], ['Vista abierta', asset.variant?.openThumbnail]]) {
    if (assetPath(path)) links.append(link(label, path));
  }
  for (const pipeline of ['URP', 'HDRP']) {
    if (prefabs[pipeline]?.has(asset.id)) links.append(link(`Prefab ${pipeline}`, `/prefabs/${pipeline}/${asset.id}.prefab`));
  }
  body.append(links);
  card.append(body);
  return card;
}

const fold = (value) => value.toLocaleLowerCase('es').normalize('NFD').replace(/\p{M}/gu, '');

function applyFilters() {
  const query = fold($('query').value.trim());
  const stage = $('stage').value;
  const filter = $('review-filter').value;
  let visible = 0;
  for (const asset of inventory) {
    const entry = cards.get(asset.id);
    const pending = !asset.fbx;
    const matchesTags = !activeTags.size || (asset.tags ?? []).some((tag) => activeTags.has(tag));
    entry.card.hidden = (stage === 'pending' && !pending) || (stage === 'available' && pending) ||
      (filter !== 'all' && revision(asset).humanReview.status !== filter) || !matchesTags || !entry.search.includes(query);
    if (!entry.card.hidden) visible++;
  }
  $('results').textContent = `${visible} ${visible === 1 ? 'ficha encontrada' : 'fichas encontradas'}`;
  const available = inventory.filter((asset) => asset.fbx).length;
  const flagged = inventory.filter((asset) => revision(asset).humanReview.status === 'requiere_revision').length;
  const fixed = inventory.filter((asset) => revision(asset).humanReview.status === 'corregido').length;
  $('inventory').textContent = `${available} modelos con archivos · ${inventory.length - available} sin modelo · ${flagged} requieren revisión · ${fixed} corregidos para revisar · ${inventory.length} fichas`;
}

function cacheCard(asset, card) {
  cards.set(asset.id, { card, search: fold(card.textContent) });
}

function buildTagCloud() {
  const container = $('tags');
  const counts = new Map();
  for (const asset of inventory) for (const tag of asset.tags ?? []) counts.set(tag, (counts.get(tag) ?? 0) + 1);
  container.replaceChildren();
  cloudChips.clear();
  for (const tag of [...counts.keys()].sort((a, b) => a.localeCompare(b, 'es'))) {
    const chip = node('button', tag, 'tag-chip');
    chip.type = 'button';
    chip.dataset.tag = tag;
    chip.setAttribute('aria-pressed', String(activeTags.has(tag)));
    chip.append(node('span', String(counts.get(tag)), 'count'));
    chip.addEventListener('click', () => toggleTag(tag));
    cloudChips.set(tag, chip);
    container.append(chip);
  }
  syncTagButtons();
}

function toggleTag(tag) {
  if (activeTags.has(tag)) activeTags.delete(tag);
  else activeTags.add(tag);
  syncTagButtons();
  applyFilters();
}

function clearTags() {
  activeTags.clear();
  syncTagButtons();
  applyFilters();
}

function syncTagButtons() {
  for (const [tag, chip] of cloudChips) chip.setAttribute('aria-pressed', String(activeTags.has(tag)));
  for (const chip of document.querySelectorAll('#cards .tag-chip')) {
    chip.setAttribute('aria-pressed', String(activeTags.has(chip.dataset.tag)));
  }
  $('clear-tags').hidden = activeTags.size === 0;
}

function validTags(asset) {
  return !('tags' in asset) || (Array.isArray(asset.tags) && asset.tags.every((tag) => typeof tag === 'string' && tag.trim()));
}

function populate(manifest) {
  if (!Array.isArray(manifest?.assets) || !manifest.assets.every((a) => /^city-\d{3,}$/.test(a?.id) && typeof a.name === 'string' && validTags(a)) ||
    new Set(manifest.assets.map((a) => a.id)).size !== manifest.assets.length) {
    throw new Error('manifest.json no contiene un inventario válido.');
  }
  inventory = manifest.assets;
  const fragment = document.createDocumentFragment();
  cards.clear();
  for (const asset of inventory) {
    const card = makeCard(asset);
    cacheCard(asset, card);
    fragment.append(card);
  }
  $('cards').replaceChildren(fragment);
  buildTagCloud();
  applyFilters();
}

function notice(message) {
  $('load-note').textContent = message;
  $('load-note').hidden = !message;
}

function localData(path) {
  return new Promise((resolve, reject) => {
    const script = node('script');
    script.src = path;
    script.onload = () => {
      const data = script.catalogData;
      script.remove();
      if (data == null) reject(new Error('No se pudieron leer los datos del catálogo local.'));
      else resolve(data);
    };
    script.onerror = () => {
      script.remove();
      reject(new Error('No se encontró el archivo local del catálogo. Probá abrir ver-catalogo.cmd.'));
    };
    document.head.append(script);
  });
}

async function load() {
  $('refresh').disabled = true;
  $('saved').textContent = '';
  try {
    if (isFile) {
      populate(await localData(`catalogo-local.js?v=${Date.now()}`));
      notice('');
      $('edit-local').hidden = false;
      return;
    }
    const [response, capabilities] = await Promise.all([
      fetch('manifest.json', { cache: 'no-store' }),
      fetch('api/catalogo', { cache: 'no-store' }).then((r) => r.ok ? r.json() : null).catch(() => null),
    ]);
    if (!response.ok) throw new Error('No se pudo cargar manifest.json.');
    editable = capabilities?.editable === true;
    prefabs = Object.fromEntries(Object.entries(capabilities?.prefabs ?? {}).map(([key, ids]) => [key, new Set(ids)]));
    populate(await response.json());
    notice('');
    $('edit-local').hidden = editable;
    if (editable && requestedReview) {
      const asset = inventory.find((entry) => entry.id === requestedReview);
      requestedReview = null;
      if (asset) {
        $('query').value = asset.id;
        $('stage').value = 'all';
        applyFilters();
        openEditor(asset);
      }
    }
  } catch (error) {
    notice(error.message);
    if (!inventory.length) $('inventory').textContent = 'Catálogo no disponible.';
  } finally {
    $('refresh').disabled = false;
  }
}

function loadViewer() {
  viewerLibrary ??= new Promise((resolve, reject) => {
    const script = node('script');
    script.src = 'vendor/model-viewer.min.js';
    script.onload = () => {
      if (customElements.get('model-viewer')) resolve();
      else { script.remove(); reject(new Error('No se pudo iniciar el visor 3D.')); }
    };
    script.onerror = () => { script.remove(); reject(new Error('No se pudo abrir el visor 3D.')); };
    document.head.append(script);
  }).catch((error) => { viewerLibrary = undefined; throw error; });
  return viewerLibrary;
}

function clearModel() {
  modelRequest?.abort();
  modelRequest = undefined;
  $('vehicle-finishes').hidden = true;
  $('vehicle-finish-options').replaceChildren();
  $('model').removeAttribute('variant-name');
  $('model').removeAttribute('src');
  $('model').hidden = true;
  if (modelBlobUrl) URL.revokeObjectURL(modelBlobUrl);
  modelBlobUrl = undefined;
}

function localModel(path, signal) {
  const id = path.split('/')[1];
  let part = 0;
  const compressed = new ReadableStream({
    async pull(controller) {
      const [last, encoded] = await localData(`modelos-locales/${id}/${part++}.js`);
      if (signal.aborted) return;
      const bytes = Uint8Array.fromBase64 ? Uint8Array.fromBase64(encoded) : Uint8Array.from(atob(encoded), (c) => c.charCodeAt(0));
      controller.enqueue(bytes);
      if (last) controller.close();
    },
  });
  const stream = compressed.pipeThrough(new DecompressionStream('gzip'), { signal });
  return new Response(stream, { headers: { 'Content-Type': 'model/gltf-binary' } }).blob();
}

async function displayModel(path) {
  clearModel();
  modelRequest = new AbortController();
  const { signal } = modelRequest;
  $('viewer-status').textContent = 'Cargando modelo 3D…';
  try {
    const [, source] = await Promise.all([loadViewer(), isFile ? localModel(path, signal) : path]);
    if (signal.aborted || !$('viewer').open) return;
    if (source instanceof Blob) modelBlobUrl = URL.createObjectURL(source);
    $('model').hidden = false;
    $('model').setAttribute('src', modelBlobUrl ?? source);
  } catch (error) {
    if (!signal.aborted) $('viewer-status').textContent = error.message;
  }
}

function showModel(asset) {
  const path = assetPath(asset.web);
  $('viewer-title').textContent = `${asset.id} · ${asset.name}`;
  $('viewer-measurements').textContent = dimensions(asset) ? `Medidas reales: ${dimensions(asset)} m` : '';
  $('model').setAttribute('alt', `Modelo 3D de ${asset.name}`);
  $('viewer').showModal();
  displayModel(path);
}

function openEditor(asset) {
  const previous = revision(asset);
  editing = { asset, previous };
  $('editor-title').textContent = `${asset.id} · ${asset.name}`;
  $('aaa').value = previous.approvals.aaa;
  $('realism').value = previous.approvals.realism;
  $('human-state').value = previous.humanReview.status;
  $('comment').value = previous.humanReview.comment;
  $('save-error').hidden = true;
  $('comment').required = $('human-state').value === 'requiere_revision';
  $('editor').showModal();
}

async function save(event) {
  event.preventDefault();
  if (!editing || saving) return;
  const { asset, previous } = editing;
  const next = {
    approvals: { aaa: $('aaa').value, realism: $('realism').value },
    humanReview: { status: $('human-state').value, comment: $('comment').value.trim() },
  };
  $('save-error').hidden = true;
  saving = true;
  for (const id of ['aaa', 'realism', 'human-state', 'comment', 'save-review', 'cancel-review']) $(id).disabled = true;
  try {
    const response = await fetch(`api/revisiones/${asset.id}`, {
      method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ previous, next }),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error ?? 'No se pudo guardar la revisión.');
    Object.assign(asset, result);
    const card = makeCard(asset);
    cards.get(asset.id).card.replaceWith(card);
    cacheCard(asset, card);
    applyFilters();
    $('editor').close();
    $('saved').textContent = `Revisión de ${asset.id} guardada en manifest.json.`;
    card.querySelector('button[aria-label]')?.focus();
  } catch (error) {
    $('save-error').textContent = error.message;
    $('save-error').hidden = false;
  } finally {
    saving = false;
    for (const id of ['aaa', 'realism', 'human-state', 'comment', 'save-review', 'cancel-review']) $(id).disabled = false;
  }
}

for (const id of ['aaa', 'realism']) {
  for (const [value, label] of Object.entries(approvalLabels)) $(id).append(new Option(label, value));
}
for (const [id, event] of [['query', 'input'], ['stage', 'change'], ['review-filter', 'change']]) $(id).addEventListener(event, applyFilters);
$('refresh').addEventListener('click', load);
$('clear-tags').addEventListener('click', clearTags);
$('close-viewer').addEventListener('click', () => $('viewer').close());
$('viewer').addEventListener('close', clearModel);
$('model').addEventListener('load', () => {
  $('viewer-status').textContent = '';
  const variants = $('model').availableVariants ?? [];
  if (variants.length < 2) return;
  $('model').variantName = variants[0];
  const options = variants.map((name, index) => {
    const row = node('div');
    const input = node('input');
    input.type = 'radio';
    input.name = 'vehicle-finish';
    input.id = `vehicle-finish-${index}`;
    input.value = name;
    input.checked = index === 0;
    input.addEventListener('change', () => { $('model').variantName = name; });
    const label = node('label', name);
    label.htmlFor = input.id;
    row.append(input, label);
    return row;
  });
  $('vehicle-finish-options').replaceChildren(...options);
  $('vehicle-finishes').hidden = false;
});
$('model').addEventListener('error', (event) => {
  $('viewer-status').textContent = event.detail?.type === 'webglcontextlost' ?
    'El navegador perdió el contexto 3D. Cerrá el visor y volvé a abrirlo.' : 'No se pudo cargar el modelo 3D.';
});
$('human-state').addEventListener('change', () => { $('comment').required = $('human-state').value === 'requiere_revision'; });
$('review-form').addEventListener('submit', save);
$('cancel-review').addEventListener('click', () => $('editor').close());
$('editor').addEventListener('cancel', (event) => { if (saving) event.preventDefault(); });
$('editor').addEventListener('close', () => { editing = null; });
load();
