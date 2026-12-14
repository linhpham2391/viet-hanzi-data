// Gắn tên nét chuẩn GB (cnchar-order, MIT) vào dữ liệu: h.d.sn = chuỗi mã, mỗi nét một ký tự
const fs=require('fs'); const cnchar=require('cnchar'); cnchar.use(require('cnchar-order'));
const dir=process.argv[2];
const CODE={'横':'a','竖':'b','撇':'c','捺':'d','点':'e','点2':'f','提':'g','横折':'h','横撇':'i','横钩':'j','横折钩':'k','竖钩':'l','竖弯钩':'m','竖提':'n','竖弯':'o','斜钩':'p','卧钩':'q','撇折':'r','撇点':'s','竖折折钩':'t','横折折折钩':'u','横撇弯钩':'v','横斜钩':'w','横折折撇':'x','横折提':'y','弯钩':'z','横折折':'A','横折弯':'B','竖折撇':'C','竖折折':'D','横折折折':'E','竖折':'F'};
const segFrac=m=>{ // tỉ lệ độ dài đoạn cuối sau chỗ gập lớn nhất
  let L=0,seg=[];for(let i=1;i<m.length;i++){const l=Math.hypot(m[i][0]-m[i-1][0],m[i][1]-m[i-1][1]);seg.push(l);L+=l;}
  let best=0,bi=0;for(let i=1;i<m.length-1;i++){const a=[m[i][0]-m[i-1][0],m[i][1]-m[i-1][1]],b=[m[i+1][0]-m[i][0],m[i+1][1]-m[i][1]];const c=(a[0]*b[0]+a[1]*b[1])/((Math.hypot(...a)*Math.hypot(...b))||1);if(1-c>best){best=1-c;bi=i;}}
  let after=0;for(let i=bi;i<seg.length;i++)after+=seg[i];return after/(L||1);};
let added=0,skip=0,unk=new Set();
for(const f of fs.readdirSync(dir).filter(f=>/^(hsk|ext|trad|rare)\d+\.json$/.test(f))){
  const raw=JSON.parse(fs.readFileSync(dir+'/'+f)); const it=Array.isArray(raw)?raw:Object.values(raw).find(Array.isArray);
  for(const h of it){const m=h.d&&h.d.medians; if(!m)continue; let r; try{r=cnchar.stroke(h.c,'order','name')[0]}catch(e){r=null}
    if(!r||r.length!==m.length||r.includes(undefined)){skip++;delete h.d.sn;continue;}
    let s='';
    r.forEach((n,i)=>{let x=n;
      if(n==='横撇|横钩') x=segFrac(m[i])>.2?'横撇':'横钩';
      else if(n==='斜钩|卧钩'){const xs=m[i].map(p=>p[0]),ys=m[i].map(p=>p[1]);x=(Math.max(...xs)-Math.min(...xs))>(Math.max(...ys)-Math.min(...ys))*1.1?'卧钩':'斜钩';}
      else if(n==='横折折折钩|横撇弯钩') x=/阝/.test((h.a&&h.a.ids)||'')||/[阝邓那都部院队阿陈际阳阴附除险陆降限陪随隐]/.test(h.c)?'横撇弯钩':'横折折折钩';
      else if(n.includes('|')) x=n.split('|')[0];
      if(!CODE[x]){unk.add(x);s+='?';} else s+=CODE[x];});
    h.d.sn=s; added++;}
  fs.writeFileSync(dir+'/'+f,JSON.stringify(raw));
}
console.log({added,skip,unknown:[...unk]});
