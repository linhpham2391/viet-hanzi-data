const fs=require('fs'); const cnchar=require('cnchar'); cnchar.use(require('cnchar-order'));
const dir='/home/claude/app/www/data/'; const D=new Map();
for(const f of fs.readdirSync(dir).filter(f=>/^(hsk|ext|trad|rare)\d+\.json$/.test(f))){const d=JSON.parse(fs.readFileSync(dir+f));const it=Array.isArray(d)?d:Object.values(d).find(Array.isArray);for(const x of it)if(!D.has(x.c))D.set(x.c,{...x,file:f});}
// hình dạng chắc chắn: nét thẳng dài, gần như ngang hoặc gần như dọc
const shape=m=>{const a=m[0],b=m[m.length-1],dx=b[0]-a[0],dy=b[1]-a[1],L=Math.hypot(dx,dy);let len=0;for(let i=1;i<m.length;i++)len+=Math.hypot(m[i][0]-m[i-1][0],m[i][1]-m[i-1][1]);
 if(len>L*1.15||L<200)return null; if(Math.abs(dy)<Math.abs(dx)*.2&&dx>0)return'H'; if(Math.abs(dx)<Math.abs(dy)*.2&&dy<0)return'S'; return null;};
const flagged=[]; let checked=0;
for(const[c,h]of D){const m=h.d&&h.d.medians;if(!m)continue;let r;try{r=cnchar.stroke(c,'order','name')[0];}catch(e){continue}
 if(!r||r.length!==m.length||r.includes(undefined))continue; checked++;
 const bad=[]; r.forEach((n,i)=>{const s=shape(m[i]); if(!s)return; const g=n==='横'?'H':n==='竖'?'S':null; if(g&&g!==s)bad.push(i+1+':'+n+'≠'+s);});
 if(bad.length)flagged.push(c+' ['+h.file+'] '+bad.join(',')+' | GB: '+r.join(' '));
}
console.log('checked',checked,'flagged',flagged.length); console.log(flagged.slice(0,60).join('\n'));
fs.writeFileSync('flagged.txt',flagged.join('\n'));
