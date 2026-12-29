// Сетка карты и районы. Клетки и их районы — cells.json (cells.py), места, ракурсы и подписи районов — districts/<район>/district.json,
// штучные детали — districts/<район>/extra/*.js. Новый файл подхватывается сам: списков в коде нет.
import grid from './cells.json'
import {CELL,GX,GY} from './grid.js'
const read=import.meta.glob('../../districts/*/district.json',{eager:true,import:'default'}),more=import.meta.glob('../../districts/*/extra/*.js',{eager:true})
export {CELL,GX,GY}
export {default as woods} from './woods.json'   // файлы деревьев: [a, b] — квадрат 8×8 клеток
export const districts=Object.values(read)
export const extras=Object.values(more).map(m=>({rect:m.rect,make:m.default}))
// общая рамка всех клеток: размер маски «клетка построена»
export const MASK={i:grid.i,j:grid.j,w:Math.max(...grid.rows.map(r=>r.length)),h:grid.rows.length}
export const cells=grid.rows.flatMap((row,j)=>[...row].flatMap((d,i)=>d==='.'?[]:[{i:i+grid.i,j:j+grid.j,x:GX+(i+grid.i+.5)*CELL,y:GY+(j+grid.j+.5)*CELL,district:grid.districts[+d]}]))
export const onGrid=(x,y)=>{const c=grid.rows[Math.floor((y-GY)/CELL)-grid.j]?.[Math.floor((x-GX)/CELL)-grid.i];return c!==undefined&&c!=='.'}
// ракурс по ссылке #<имя>: место из district.json или старое имя участка
const views=new Map(districts.flatMap(d=>d.views.map(v=>[v.id,v])))
export const view=id=>views.get(id)||(Object.hasOwn(grid.links,id)?{id,x:grid.links[id][0],y:grid.links[id][1],span:700,az:150,el:36}:null)
// файл данных: в разработке по сети, в almaty.html — из встроенных данных
export async function file(path){
  return window.__SCENE?new Blob([Uint8Array.from(atob(document.getElementById('f:'+path).textContent),c=>c.charCodeAt(0))]).stream():(await fetch(path)).body
}
export const bytes=async path=>new Response(await file(path)).arrayBuffer()
export const unpack=s=>new Response(s.pipeThrough(new DecompressionStream('gzip')))
