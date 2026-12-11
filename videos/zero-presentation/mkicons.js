const fs=require('fs');
const L=['brain-circuit','mic','monitor','smartphone','cloud','clapperboard','chart-column','layers','flask-conical','calendar-check','shield-check','infinity','check','circle-check','folder','trash-2','file-text','image','video','audio-waveform','scissors','sparkles','eye','heart','zap','timer','lock','rotate-ccw','hard-drive','key-round','box','cpu','bot','search','code','database','wifi','power','folder-open','list-checks','workflow','trending-up','message-square','wand-sparkles','plus','server','play','square-play','film','badge-check','radio','mouse-pointer-2'];
const out={lucide:{},brand:{}};
for(const n of L){const s=fs.readFileSync(`node_modules/lucide-static/icons/${n}.svg`,'utf8');out.lucide[n]=s.replace(/[\s\S]*?<svg[^>]*>/,'').replace(/<\/svg>[\s\S]*/,'').trim();}
for(const n of ['claude','openai','googlegemini','tiktok','github','docker','android']){const s=fs.readFileSync(`node_modules/simple-icons/icons/${n}.svg`,'utf8');out.brand[n]=s.match(/ d="([^"]+)"/)[1];}
fs.writeFileSync('icons.js','window.ICONS='+JSON.stringify(out)+';');
console.log(Object.keys(out.lucide).length, Object.keys(out.brand).length);
