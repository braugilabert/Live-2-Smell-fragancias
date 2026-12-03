const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const dist=path.join(__dirname,'dist');
class Element {constructor(){this.value='';this.dataset={};this.handlers={};this.classList={toggle(){}};this.children=[];this.hidden=false;}addEventListener(k,fn){this.handlers[k]=fn}setAttribute(){}replaceChildren(){this.children=[]}append(e){this.children.push(e)}showModal(){this.open=true}close(){this.open=false}}
const selectors=['#products','#search','#sort','#result-count','#empty','#product-dialog','#dialog-title','#dialog-range','#dialog-inspiration','#dialog-image','#dialog-details','#total-count','#compare-one','#compare-two','#compare-results'];
const els=Object.fromEntries(selectors.map(x=>[x,new Element()]));els['#sort'].value='catalogo';
const tabs=['Todas','Gama media','Gama alta','Gama premium'].map(x=>{const t=new Element();t.dataset.range=x;return t});const close=[new Element(),new Element()];
const sections=['Todas','Mujer','Hombre','Nicho'].map(x=>{const t=new Element();t.dataset.section=x;return t});
const document={querySelector:s=>els[s],querySelectorAll:s=>s==='.tab'?tabs:s==='.section-tab'?sections:close,createElement:()=>new Element()};const window={};
const ctx=vm.createContext({window,document,console});
vm.runInContext(fs.readFileSync(path.join(dist,'catalogo.js'),'utf8'),ctx);vm.runInContext(fs.readFileSync(path.join(dist,'app.js'),'utf8'),ctx);
assert.equal(window.CATALOGO.length,307);assert.equal(els['#result-count'].textContent,'307 fragancias');
assert.equal(new Set(window.CATALOGO.map(p=>p.key)).size,307);
for(const p of window.CATALOGO){assert.ok(fs.existsSync(path.join(dist,p.image)),p.id);assert.ok(p.name && p.inspiration,p.id)}
els['#search'].value='farenheit-no-existe';els['#search'].handlers.input();assert.equal(els['#result-count'].textContent,'0 fragancias');assert.equal(els['#empty'].hidden,false);
els['#search'].value='';sections[1].handlers.click();assert.equal(els['#result-count'].textContent,'156 fragancias');
sections[2].handlers.click();assert.equal(els['#result-count'].textContent,'94 fragancias');
els['#search'].value='Sauvage';els['#search'].handlers.input();assert.equal(els['#result-count'].textContent,'2 fragancias');
els['#search'].value='';tabs[3].handlers.click();assert.equal(els['#result-count'].textContent,'3 fragancias');
els['#products'].handlers.click({target:{closest:()=>({dataset:{id:'h-097'}})}});assert.equal(els['#dialog-title'].textContent,'DORIAN GRAY (Part V)');assert.equal(els['#product-dialog'].open,true);close[0].handlers.click();assert.equal(els['#product-dialog'].open,false);
sections[1].handlers.click();els['#products'].handlers.click({target:{closest:()=>({dataset:{id:'m-155'}})}});assert.equal(els['#dialog-title'].textContent,'INTOCABLE');
tabs[0].handlers.click();sections[3].handlers.click();assert.equal(els['#result-count'].textContent,'57 fragancias');
els['#compare-one'].value='n-001';els['#compare-two'].value='m-155';els['#compare-one'].handlers.change();assert.ok(els['#compare-results'].innerHTML.includes('INTOCABLE'));assert.ok(els['#compare-results'].innerHTML.includes('ROCKY'));
console.log('307 fichas; secciones, imágenes, búsqueda, filtros, fichas y comparador correctos.');
