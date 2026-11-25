const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const dist=path.join(__dirname,'dist');
class Element {constructor(){this.value='';this.dataset={};this.handlers={};this.classList={toggle(){}};this.children=[];this.hidden=false;}addEventListener(k,fn){this.handlers[k]=fn}setAttribute(){}replaceChildren(){this.children=[]}append(e){this.children.push(e)}showModal(){this.open=true}close(){this.open=false}}
const selectors=['#products','#search','#sort','#result-count','#empty','#product-dialog','#dialog-title','#dialog-range','#dialog-inspiration','#dialog-image','#dialog-details','#total-count'];
const els=Object.fromEntries(selectors.map(x=>[x,new Element()]));els['#sort'].value='catalogo';
const tabs=['Todas','Gama media','Gama alta','Gama premium'].map(x=>{const t=new Element();t.dataset.range=x;return t});const close=[new Element(),new Element()];
const document={querySelector:s=>els[s],querySelectorAll:s=>s==='.tab'?tabs:close,createElement:()=>new Element()};const window={};
const ctx=vm.createContext({window,document,console});
vm.runInContext(fs.readFileSync(path.join(dist,'catalogo.js'),'utf8'),ctx);vm.runInContext(fs.readFileSync(path.join(dist,'app.js'),'utf8'),ctx);
assert.equal(window.CATALOGO.length,94);assert.equal(els['#result-count'].textContent,'94 fragancias');
assert.equal(new Set(window.CATALOGO.map(p=>p.id)).size,94);
for(const p of window.CATALOGO){assert.ok(fs.existsSync(path.join(dist,p.image)),p.id);assert.ok(p.name && p.inspiration,p.id)}
els['#search'].value='farenheit-no-existe';els['#search'].handlers.input();assert.equal(els['#result-count'].textContent,'0 fragancias');assert.equal(els['#empty'].hidden,false);
els['#search'].value='Sauvage';els['#search'].handlers.input();assert.equal(els['#result-count'].textContent,'2 fragancias');
els['#search'].value='';tabs[3].handlers.click();assert.equal(els['#result-count'].textContent,'3 fragancias');
els['#products'].handlers.click({target:{closest:()=>({dataset:{id:'097'}})}});assert.equal(els['#dialog-title'].textContent,'DORIAN GRAY (Part V)');assert.equal(els['#product-dialog'].open,true);close[0].handlers.click();assert.equal(els['#product-dialog'].open,false);
console.log('94 fichas e imágenes; búsqueda, filtros y apertura/cierre de ficha correctos.');
