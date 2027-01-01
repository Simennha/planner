// Finner all norsk tekst i appen: tekstbiter i maler og strenger i app.js, og tekst og attributter i index.html
import fs from 'node:fs'; import {createRequire} from 'node:module';
const req=createRequire(import.meta.url); const ac=req('acorn');
const js=fs.readFileSync('app.js','utf8'), ut=new Map(), legg=(t,h)=>{ if(!ut.has(t)) ut.set(t,h); };
const ast=ac.parse(js,{ecmaVersion:'latest'}); const biter=[];
const gaa=(n,f)=>{ if(!n||typeof n!=='object') return; if(Array.isArray(n)){ n.forEach((x)=>gaa(x,f)); return; } if(n.type==='Literal'&&typeof n.value==='string'&&f?.type!=='Property'|| n.type==='Literal'&&typeof n.value==='string'&&f?.value===n) biter.push([n.start,n.end,n.value]); if(n.type==='TemplateElement') biter.push([n.start,n.end,n.value.raw]); for(const k in n) if(k!=='type') gaa(n[k],n); };
gaa(ast,null);
const tekst=(s)=>s.replace(/<[^>]*>/g,(t)=>{ for(const m of t.matchAll(/(?:aria-label|title|placeholder|alt)="([^"]*)"/g)) ord(m[1]); return '\n'; }).replace(/<[^>]*$/,'\n').replace(/^[^<]*"?>/,'\n');
const ord=(x)=>{ x=x.trim(); if(/[a-zæøå]{2}/i.test(x)) legg(x,1); };
for(const [,,v] of biter){ if(v.includes('<')||v.includes('>')) tekst(v).split('\n').forEach(ord); else if(/[ æøåÆØÅ]/.test(v.trim())||/^[A-ZÆØÅ][a-zæøå]/.test(v.trim())) ord(v); }
const h=fs.readFileSync('index.html','utf8').replace(/<style>[\s\S]*?<\/style>/g,''); tekst(h).split('\n').forEach(ord);
console.log([...ut.keys()].join('\n'));
