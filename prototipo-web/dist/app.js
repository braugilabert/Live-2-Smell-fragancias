const products = window.CATALOGO;
const grid = document.querySelector('#products');
const search = document.querySelector('#search');
const sort = document.querySelector('#sort');
const counter = document.querySelector('#result-count');
const empty = document.querySelector('#empty');
const dialog = document.querySelector('#product-dialog');
let range = 'Todas';
let section = 'Todas';
const norm = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const escapeHTML = s => s.replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function render() {
  const query = norm(search.value.trim());
  let items = products.filter(p => (section === 'Todas' || p.section === section) && (range === 'Todas' || p.range === range) && norm([p.id,p.name,p.inspiration,...p.details].join(' ')).includes(query));
  if(sort.value === 'nombre') items.sort((a,b) => a.name.localeCompare(b.name,'es'));
  counter.textContent = `${items.length} ${items.length === 1 ? 'fragancia' : 'fragancias'}`;
  empty.hidden = items.length !== 0;
  grid.innerHTML = items.map(p => `<article class="product"><button class="product-image" type="button" data-id="${p.key}" aria-label="Ver ficha de ${escapeHTML(p.name)}"><img src="${p.image}" alt="Fragancia ${escapeHTML(p.name)}" loading="lazy"><span class="badge">${escapeHTML(p.section)} · ${escapeHTML(p.range)}</span></button><div class="product-info"><span class="product-id">${escapeHTML(p.section)} · Nº ${Number(p.id)}</span><h3>${escapeHTML(p.name)}</h3><p>${escapeHTML(p.inspiration)}</p><button class="detail-button" data-id="${p.key}" type="button">Ver fragancia</button></div></article>`).join('');
}
function openProduct(id){
  const p=products.find(item => item.key === id); if(!p)return;
  document.querySelector('#dialog-title').textContent=p.name;
  document.querySelector('#dialog-range').textContent=`${p.section} · ${p.range} · Nº ${Number(p.id)}`;
  document.querySelector('#dialog-inspiration').textContent=p.inspiration;
  const image=document.querySelector('#dialog-image');image.src=p.image;image.alt=`Fragancia ${p.name}`;
  const details=document.querySelector('#dialog-details'); details.replaceChildren();
  if(p.details.length){p.details.forEach(text=>{const paragraph=document.createElement('p'); paragraph.textContent=text.replace(/\.(?=Notas?|Familia)/g,'. ');details.append(paragraph);});}else{details.textContent='Información olfativa pendiente de completar.';}
  dialog.showModal();
}
grid.addEventListener('click',event=>{const button=event.target.closest('[data-id]');if(button)openProduct(button.dataset.id)});
document.querySelectorAll('.section-tab').forEach(tab=>tab.addEventListener('click',()=>{section=tab.dataset.section;document.querySelectorAll('.section-tab').forEach(t=>{t.classList.toggle('active',t===tab);t.setAttribute('aria-pressed',String(t===tab));});render();}));
document.querySelectorAll('.tab').forEach(tab=>tab.addEventListener('click',()=>{range=tab.dataset.range;document.querySelectorAll('.tab').forEach(t=>{t.classList.toggle('active',t===tab);t.setAttribute('aria-pressed',String(t===tab));});render();}));
search.addEventListener('input',render);sort.addEventListener('change',render);
document.querySelectorAll('.close,.close-secondary').forEach(b=>b.addEventListener('click',()=>dialog.close()));
dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close()});
const compareOne=document.querySelector('#compare-one');
const compareTwo=document.querySelector('#compare-two');
const compareResults=document.querySelector('#compare-results');
const compareOptions=products.map(p=>`<option value="${escapeHTML(p.key)}">${escapeHTML(p.section)} · ${escapeHTML(p.name)} (Nº ${escapeHTML(String(Number(p.id)))})</option>`).join('');
[compareOne,compareTwo].forEach(select=>{select.innerHTML='<option value="">Elige una fragancia</option>'+compareOptions;select.addEventListener('change',renderComparison);});
function renderComparison(){
  compareResults.innerHTML=[compareOne,compareTwo].map(select=>{
    const p=products.find(item=>item.key===select.value);
    if(!p)return '<div class="compare-placeholder">Selecciona una fragancia para ver su ficha.</div>';
    const notes=p.details.length?p.details.map(text=>`<p>${escapeHTML(text)}</p>`).join(''):'<p>Información olfativa pendiente de completar.</p>';
    return `<article class="compare-card"><img src="${escapeHTML(p.image)}" alt="Fragancia ${escapeHTML(p.name)}"><p class="compare-label">${escapeHTML(p.section)} · ${escapeHTML(p.range)} · Nº ${escapeHTML(String(Number(p.id)))}</p><h3>${escapeHTML(p.name)}</h3><p>${escapeHTML(p.inspiration)}</p>${notes}</article>`;
  }).join('');
}
renderComparison();
document.querySelector('#total-count').textContent=products.length;
render();
