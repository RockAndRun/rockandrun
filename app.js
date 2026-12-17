const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const thumb = id => `https://i.ytimg.com/vi/${id}/mqdefault.jpg`;
const fmtDate = d => new Date(d).toLocaleDateString('es-ES', { month: 'long', year: 'numeric' });

const dialog = document.getElementById('player');
const iframe = dialog.querySelector('iframe');
function play(race) {
  iframe.src = `https://www.youtube-nocookie.com/embed/${race.id}?autoplay=1&rel=0`;
  document.getElementById('player-title').textContent = race.title;
  dialog.showModal();
}
dialog.addEventListener('close', () => { iframe.src = ''; });
dialog.querySelector('.close').addEventListener('click', () => dialog.close());
dialog.addEventListener('click', e => { if (e.target === dialog) dialog.close(); });

function videoButton(race) {
  return `<button data-id="${esc(race.id)}"><img src="${thumb(race.id)}" alt="" loading="lazy"><div><span>${esc(race.title)}</span><small>${esc(race.place || '')} · ${fmtDate(race.date)}</small></div></button>`;
}

function bindPlay(container, byId) {
  container.addEventListener('click', e => {
    const b = e.target.closest('button[data-id]');
    if (b) play(byId[b.dataset.id]);
  });
}

function drawMap(races, places, byId) {
  const map = L.map('map', { scrollWheelZoom: false });
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 17, attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
  }).addTo(map);

  const byPlace = {};
  races.forEach(r => (byPlace[r.place] ??= []).push(r));
  const pin = (n, size, cls = '') => L.divIcon({ className: '', html: `<div class="pin ${cls}" style="width:${size}px;height:${size}px">${n || ''}</div>`, iconSize: [size, size] });
  // Agrupa pueblos cercanos al alejar el zoom; el número es el total de vídeos del grupo.
  const cluster = L.markerClusterGroup({
    maxClusterRadius: 45, showCoverageOnHover: false,
    iconCreateFunction: c => pin(c.getAllChildMarkers().reduce((s, m) => s + m.options.count, 0), 44, 'pin-group'),
  });
  Object.entries(byPlace).filter(([p]) => places[p]).forEach(([place, list]) => {
    const size = list.length > 1 ? 34 : 26;
    const html = `<div class="pop"><h3>${esc(place)}</h3>${list.map(videoButton).join('')}</div>`;
    cluster.addLayer(L.marker(places[place], { icon: pin(list.length > 1 && list.length, size), count: list.length, title: place, alt: `${place}: ${list.length} vídeo(s)` }).bindPopup(html, { maxWidth: 320 }));
  });
  map.addLayer(cluster).fitBounds(cluster.getBounds(), { padding: [30, 30] });
  map.on('popupopen', e => bindPlay(e.popup.getElement(), byId));
}

async function main() {
  const [all, places] = await Promise.all(['data/races.json', 'data/places.json'].map(u => fetch(u).then(r => r.json())));
  const races = all.filter(r => !r.skip && r.place);
  const byId = Object.fromEntries(races.map(r => [r.id, r]));
  const years = races.map(r => +r.date.slice(0, 4));

  document.getElementById('n-races').textContent = races.length;
  document.getElementById('n-places').textContent = new Set(races.map(r => r.place)).size;
  document.getElementById('n-years').textContent = Math.max(...years) - Math.min(...years) + 1;

  const list = document.getElementById('list');
  list.innerHTML = races.map(videoButton).join('');
  bindPlay(list, byId);
  drawMap(races, places, byId);
}

main().catch(err => {
  document.getElementById('map').textContent = 'No se ha podido cargar el mapa. Prueba a recargar la página.';
  console.error(err);
});

// Formulario: envío a Formspree sin salir de la página
const form = document.getElementById('form');
const msg = document.getElementById('form-msg');
form.addEventListener('submit', async e => {
  e.preventDefault();
  msg.textContent = 'Enviando…';
  try {
    const res = await fetch(form.action, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } });
    if (!res.ok) throw new Error(res.status);
    form.reset();
    msg.textContent = '¡Gracias! Te respondo en cuanto pueda.';
  } catch {
    msg.textContent = 'No se ha podido enviar. Inténtalo de nuevo en unos minutos.';
  }
});
