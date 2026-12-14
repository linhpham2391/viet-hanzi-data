const fs=require('fs'); const cnchar=require('cnchar'); cnchar.use(require('cnchar-order'));
const dir='/home/claude/app/www/data/'; const APPLY=process.argv[2]==='apply';
const shape=m=>{const a=m[0],b=m[m.length-1],dx=b[0]-a[0],dy=b[1]-a[1],L=Math.hypot(dx,dy);let len=0;for(let i=1;i<m.length;i++)len+=Math.hypot(m[i][0]-m[i-1][0],m[i][1]-m[i-1][1]);
 if(len>L*1.15||L<200)return null; if(Math.abs(dy)<Math.abs(dx)*.2&&dx>0)return'H'; if(Math.abs(dx)<Math.abs(dy)*.2&&dy<0)return'S'; return null;};
// looser shape for scoring: any mostly-horizontal / mostly-vertical straight stroke
const loose=m=>{const a=m[0],b=m[m.length-1],dx=b[0]-a[0],dy=b[1]-a[1];let len=0;for(let i=1;i<m.length;i++)len+=Math.hypot(m[i][0]-m[i-1][0],m[i][1]-m[i-1][1]);const L=Math.hypot(dx,dy);
 if(len>L*1.2)return null; if(Math.abs(dy)<Math.abs(dx)*.35&&dx>0)return'H'; if(Math.abs(dx)<Math.abs(dy)*.35&&dy<0)return'S'; return null;};
const bad=(r,m,f)=>{let k=0;r.forEach((n,i)=>{const s=f(m[i]);if(!s)return;const g=n==='横'?'H':n==='竖'?'S':null;if(g&&g!==s)k++;});return k;};
const TARGET=[...'髯齑耩篝篼燮鞲夔蚺遘衙聃觏蔸'];
const files={};
for(const f of fs.readdirSync(dir).filter(f=>/^(ext)\d+\.json$/.test(f))){const d=JSON.parse(fs.readFileSync(dir+f));files[f]=d;}
const res=[];
for(const [f,d] of Object.entries(files)){const it=Array.isArray(d)?d:Object.values(d).find(Array.isArray);
 for(const h of it){ if(!TARGET.includes(h.c))continue;
  const r=cnchar.stroke(h.c,'order','name')[0]; const n=h.d.medians.length; const idx=[...Array(n).keys()];
  const cands=[];
  for(let j=0;j<n;j++)for(let i=0;i<n;i++){ if(i===j)continue; const p=idx.slice(); const [x]=p.splice(j,1); p.splice(i,0,x);
    const m=p.map(k=>h.d.medians[k]); if(bad(r,m,shape)===0) cands.push({j,i,p,lb:bad(r,m,loose),d:Math.abs(i-j)}); }
  cands.sort((a,b)=>a.lb-b.lb||a.d-b.d);
  const best=cands[0], second=cands[1];
  const ok = best && best.lb===0 && (!second || second.lb>0 || (second.p.join()===best.p.join()));
  res.push(h.c+' '+f+' cands='+cands.length+' best='+(best?`move ${best.j+1}->${best.i+1} lb=${best.lb}`:'-')+' 2nd='+(second?`move ${second.j+1}->${second.i+1} lb=${second.lb}`:'-')+(ok?' OK':' ??'));
  if(APPLY&&ok){ const p=best.p; const inv={}; p.forEach((o,nw)=>inv[o]=nw);
    h.d.strokes=p.map(k=>h.d.strokes[k]); h.d.medians=p.map(k=>h.d.medians[k]);
    if(h.d.radStrokes) h.d.radStrokes=h.d.radStrokes.map(k=>inv[k]).sort((a,b)=>a-b);
    h.fixed14=1; }
 }
 if(APPLY) fs.writeFileSync(dir+f, JSON.stringify(d));
}
console.log(res.join('\n'));
