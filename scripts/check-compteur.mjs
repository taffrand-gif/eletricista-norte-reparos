#!/usr/bin/env node
// Vérifie l'instrumentation du compteur (enr) — liste figée au 2026-12-03.
import fs from 'node:fs';
const files = ["client/index.html", "client/public/blog/como-ligar-interruptor-duplo.html", "client/public/blog/guia-cores-fios-eletricos.html", "client/public/blog/como-ligar-interruptor-simples.html", "client/public/blog/como-saber-se-tomada-tem-terra.html", "client/public/blog/luzes-piscam-em-casa-causas.html", "client/public/blog/quanto-custa-instalacao-eletrica-completa.html", "client/public/blog/como-instalar-estores-eletricos.html", "client/public/blog/como-verificar-terra-instalacao.html", "client/public/blog/preco-eletricista-portugal.html", "client/public/blog/diferencial-dispara-sozinho-causa.html", "client/public/blog/tomada-nao-funciona-causas-solucoes.html", "client/public/blog/quadro-eletrico-barulho-causa.html", "client/public/blog/tabela-preco-instalacao-eletrica-residencial.html", "client/public/ficha-eletrotecnica.html", "client/public/blog/como-instalar-interruptor.html", "client/public/blog/como-instalar-motor-portao-eletrico.html", "client/public/blog/humidade-instalacao-eletrica.html", "client/public/blog/cor-fios-eletricos.html", "client/public/blog/eletricidade-fio-azul-e-castanho.html", "client/public/blog/quanto-custa-certificacao-eletrica.html", "client/public/blog/como-instalar-extrator-casa-banho.html", "client/public/blog/como-instalar-videoporteiro-completo.html", "client/public/blog/disjuntor-cai-maquina-lavar.html", "client/public/blog/fase-e-neutro-cores.html", "client/public/blog/cheiro-queimado-tomada-perigos.html", "client/public/blog/como-ligar-interruptor-e-tomada.html", "client/public/blog/como-instalar-sensor-movimento-guia.html", "client/public/blog/quanto-custa-mudar-quadro-eletrico.html", "client/public/blog/aparelho-da-choque-causas-solucoes.html", "client/public/blog/disjuntor-dispara-constantemente.html"];
const TAG = '<script src="/counter.js" defer></script>';
let ok = 0, bad = [];
for (const f of files) {
  const h = fs.readFileSync(new URL('../' + f, import.meta.url), 'utf8');
  const n = h.split(TAG).length - 1;
  if (n === 1) ok++; else bad.push(f + ' (' + n + ')');
}
const vj = JSON.parse(fs.readFileSync(new URL('../vercel.json', import.meta.url), 'utf8'));
const rw = vj.rewrites || [];
const hasTel = rw.some(r => r.source === '/r/telefone' && r.destination === '/api/r?kind=tel');
const hasWa = rw.some(r => r.source === '/r/whatsapp' && r.destination === '/api/r?kind=wa');
console.log('pages=' + files.length + ' injectées=' + ok + ' doublons=' + (files.length - ok) + ' rewrites=' + (hasTel && hasWa ? 'OK' : 'KO'));
if (bad.length || !hasTel || !hasWa) { console.error('KO', bad, hasTel, hasWa); process.exit(1); }
