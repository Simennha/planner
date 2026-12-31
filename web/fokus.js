// Fra artefactet Focus: tegneren (seed.js) og timerreglene (core.js), uendret bortsett fra at fargene på papir og blekk følger siden
// 1-bit plant renderer: a 3D plant, its roots, soil and sky, ordered-dithered to cream on black.
(function(root){
"use strict";
const clamp=(x,a,b)=>x<a?a:x>b?b:x, ss=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t);};
function h2(i,j){let n=Math.imul(i|0,374761393)+Math.imul(j|0,668265263)|0;n=Math.imul(n^(n>>>13),1274126177);n^=n>>>16;return(n>>>0)/4294967296;}
function noise(x,y){const ix=Math.floor(x),iy=Math.floor(y);let fx=x-ix,fy=y-iy;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);const a=h2(ix,iy),b=h2(ix+1,iy),c=h2(ix,iy+1),d=h2(ix+1,iy+1);return a+(b-a)*fx+(c-a)*fy+(a-b-c+d)*fx*fy;}
const BAY=(()=>{let m=[[0]];for(let k=0;k<3;k++){const n=m.length,o=[];for(let y=0;y<2*n;y++){o.push([]);for(let x=0;x<2*n;x++)o[y].push(4*m[y%n][x%n]+[[0,2],[3,1]][y<n?0:1][x<n?0:1]);}m=o;}return m.map(r=>r.map(v=>(v+.5)/64));})();
const nrm=v=>{const l=Math.hypot(v[0],v[1],v[2])||1;return[v[0]/l,v[1]/l,v[2]/l];}, crs=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
function turn(d,tilt,az,trop){const u=nrm(crs(Math.abs(d[1])<.95?[0,1,0]:[1,0,0],d)),v=crs(d,u),c=Math.cos(tilt),s=Math.sin(tilt),p=Math.cos(az),q=Math.sin(az);return nrm([d[0]*c+(u[0]*p+v[0]*q)*s,d[1]*c+(u[1]*p+v[1]*q)*s+trop,d[2]*c+(u[2]*p+v[2]*q)*s]);}
const GA=2.39996;
// The tree types. Every number a type leaves out falls back to the linden's.
// n,len,w,step,wob,first: trunk pieces; from,arms(i): side branches [how many, pieces, length, width, birth, tilt];
// twig: [how many, pieces, length, tilt]; trop: pull up or down per level; per,tipN: leaves per piece;
// leaf,wide,lean: leaf size, width, angle; fl: blossom chance; z: scale that evens out the heights
// ink: blossom, leaf in shade, bark, root and seed, leaf in light, crown in shade, crown in light
const LIN={n:7,len:9.8,w:6,step:.062,wob:.26,first:1.75,from:2,z:1,
  arms:i=>[i>=5?3:2,i<3?4:i<5?4:3,10.6-(i-2)*.7,2.6-(i-2)*.2,.36+(i-2)*.055,1.18-(i-2)*.12],twig:[2,2,6.2,.85],trop:[.12,.1,.1],per:[2,3],tipN:3,leaf:1,wide:1,lean:1,fl:[.12,.26],
  ink:[[255,190,92],[74,158,84],[182,132,94],[214,170,120],[142,214,112],[74,158,84],[142,214,112]]};
const KIND={linden:LIN,
  spruce:{n:12,z:1.04,len:9.2,w:4.6,step:.04,wob:.07,first:1.5,from:1,arms:i=>[i>9?3:5,i<4?3:i<8?2:1,9.4-i*.62,1.5-i*.08,.3+(i-1)*.033,1.52-i*.05],twig:[2,1,3.6,.7],trop:[.12,-.05,-.05],per:[3,3],tipN:3,leaf:.62,wide:.5,lean:.62,fl:[0,0],
    ink:[[201,150,96],[84,170,104],[150,104,76],[196,146,104],[128,214,128],[52,132,104],[104,192,146]]},
  birch:{n:9,z:1.09,len:9.2,w:3.9,step:.048,wob:.2,first:1.5,from:3,arms:i=>[2,i<6?4:3,7.6-(i-3)*.55,1.5-(i-3)*.12,.36+(i-3)*.045,.8-(i-3)*.04],twig:[2,2,5.4,.7],trop:[.14,.02,-.2],per:[2,3],tipN:2,leaf:.7,wide:1.15,lean:1.1,fl:[0,0],marks:1,
    ink:[[232,214,120],[92,164,80],[236,234,226],[206,176,136],[176,220,100],[124,168,62],[206,224,96]]},
  cherry:{n:5,z:1.12,len:9,w:6.6,step:.075,wob:.36,first:1.7,from:1,arms:i=>[3,i<3?5:4,10.2-(i-1)*.8,3-(i-1)*.3,.36+(i-1)*.06,1.12-(i-1)*.14],twig:[2,2,6,.8],trop:[.1,.09,.06],per:[2,3],tipN:3,leaf:.86,wide:1.2,lean:1,fl:[.22,.4],
    ink:[[255,240,244],[92,160,92],[150,98,84],[198,140,120],[158,212,124],[214,104,146],[255,170,198]]},
  maple:{n:6,z:1.11,len:9.6,w:6.4,step:.066,wob:.24,first:1.6,from:1,arms:i=>[3,i<4?4:3,10.4-(i-1)*1,2.8-(i-1)*.28,.34+(i-1)*.055,1.1-(i-1)*.13],twig:[2,2,5.8,.85],trop:[.12,.12,.1],per:[2,3],tipN:3,leaf:1.02,wide:1.5,lean:1,fl:[0,0],
    ink:[[255,200,90],[110,160,74],[158,112,88],[204,150,108],[178,208,98],[206,82,48],[255,152,64]]},
  willow:{n:6,z:1.15,len:9.8,w:6.8,step:.066,wob:.34,first:1.5,from:2,arms:i=>[3,3,9.4-(i-2)*.8,2.6-(i-2)*.3,.32+(i-2)*.05,1.05-(i-2)*.16],twig:[3,6,6.4,.9],trop:[.12,.16,-.62],per:[2,3],tipN:2,leaf:.92,wide:.55,lean:.55,fl:[0,0],
    ink:[[232,224,130],[100,160,84],[160,126,92],[204,164,116],[166,212,110],[122,164,74],[196,222,120]]}};
const NAMES=Object.keys(KIND);
for(const k in KIND)KIND[k]=Object.assign({},LIN,KIND[k]);
function build(seed,K){
  let k=0;const R=()=>h2(seed*131+7,++k*17);
  function chain(lv,n,len,w,birth,step,tilt,az){
    let first=null,prev=null;
    for(let i=0;i<n;i++){
      const nd={lv,tilt:i?(R()-.5)*(lv?.5:K.wob):tilt,az:i?R()*6.28:az,len:len*(1-.06*i)*(.88+R()*.24)*(lv===0&&i===0?K.first:1),w:w*(1-i/(n+.6)),birth:birth+i*step,mat:lv?.2:.2,kids:[],lv2:[],tip:i===n-1};
      if(prev)prev.kids.push(nd);else first=nd;prev=nd;
      if(lv===0){
        nd.lv2.push({t:1,az:i*GA,s:11.5-i*.4,b:nd.birth+.05,d:.6+i*.015*7/K.n},{t:1,az:i*GA+3.1,s:11-i*.4,b:nd.birth+.065,d:.6+i*.015*7/K.n});
        if(i>=K.from){const[m,c,l,ww,b,tl]=K.arms(i);for(let j=0;j<m;j++)nd.kids.push(chain(1,c,l,ww,b+j*(m>3?.008:.03),.05,tl,i*GA+j*(6.28/m)+R()*.5));}
      }else{
        const m=K.per[lv-1];for(let j=0;j<m;j++)nd.lv2.push({t:.25+.75*(j+R())/m,az:R()*6.28,s:(7+R()*3)*K.leaf,b:nd.birth+.06+R()*.12,d:9});
        if(lv===1&&i>0)for(let j=0;j<K.twig[0];j++)nd.kids.push(chain(2,K.twig[1],K.twig[2],1,nd.birth+.1+j*.03,K.twig[1]>3?.035:.05,K.twig[3],R()*6.28));
        if(nd.tip)for(let j=0;j<K.tipN;j++)nd.lv2.push({t:1,az:j*2.1+R(),s:(7.4+R()*2.6)*K.leaf,b:nd.birth+.1+R()*.1,d:9});
        if(R()<K.fl[lv-1])nd.fl={b:.84+R()*.15};
      }
    }
    return first;
  }
  function rootc(lv,n,len,ang,birth,step){const o={pts:[],kids:[],lv,birth,step,len,ang,n};for(let i=0;i<n;i++){o.pts.push((R()-.5)*(lv?.8:.45));if(lv<2&&(lv||i>0)){const sd=(i%2?1:-1);o.kids.push([i,rootc(lv+1,lv?3:6-(i>>1),len*(lv?.62:.86),sd*(lv?.7:.95+R()*.3),birth+i*step+.07,step*1.15)]);}}return o;}
  const trunk=chain(0,K.n,K.len,K.w,.12,K.step,0,0),root=rootc(0,10,4,0,.0,.036);
  // each tree's own leaf habit, kept within narrow limits; its own hash, so the branches stay as they were
  const q=n=>h2(seed*7+n,4243),habit={size:.87+.28*q(1),wide:(.295+.1*q(2)),lean:.92+.28*q(3)},thin=.16*q(4),spin=6.28*q(5);let i=0;
  (function walk(nd){nd.lv2=nd.lv2.filter(f=>{const a=h2(seed+11,++i),b=h2(seed+29,i),c=h2(seed+47,i);if(nd.lv&&a<thin)return false;f.az+=nd.lv?(b-.5)*.9:spin+(b-.5)*.7;f.s*=.86+.28*c;f.b+=(a-.5)*.03;return true;});nd.kids.forEach(walk);})(trunk);
  return{trunk,root,seed,habit};
}
const cache={};let keep='';
// trunk width by session length: 25 min about 0.9, 50 min 1, 90 min 1.13, 4 hours 1.4
const girth=m=>clamp(.68+.32*Math.sqrt((m||50)/50),.8,1.4);
// sun by day, moon by night. s:{night,p:0 rising left..1 setting right,phase:0 new...5 full}. Stars are few by day, many by night.
function heaven(lum,W,H,hor,s,L,t){
  const p=s.p,sx=W*(.09+.82*p),sy=hor*(1-.89*Math.pow(Math.sin(Math.PI*p),.5)),sr=Math.max(5,Math.min(W*.05,hor*.09))*(s.night?1.15:1),many=s.night?.011:.0035,f=clamp(s.phase,.07,.93),ct=Math.cos(2*Math.PI*f),full=.5-.5*ct;
  const reach=Math.min(W*.42,H*.6)*(s.night?.62:1),glow=(s.night?.12+.2*full:.42)*L,holes=[[-.35,-.3,.26],[.3,.1,.2],[-.1,.45,.17],[.38,-.42,.13]];
  for(let y=0;y<hor;y++)for(let x=0;x<W;x++){const i=y*W+x,v=h2(x+911,y+37),dx=x-sx,dy=y-sy,d=Math.hypot(dx,dy);let l=v<many?(.55+.45*Math.sin(t*1.4+v*9e3))*(v<many*.35?1:.75):0;
    if(d<sr){if(L<=.5)l=d>sr-1.3?.95:0;else if(!s.night)l=1;
      else{const u=dx/sr,w=dy/sr,e=Math.sqrt(Math.max(0,1-w*w)),lit=f<.5?u>ct*e:u<-ct*e;l=lit?1:.07;if(lit)for(const[a,b,r]of holes)if(Math.hypot(u-a,w-b)<r)l=.5;}}
    else{const k=1-(d-sr)/reach;if(k>0)l=Math.max(l,k*k*k*glow);if(!s.night&&L>.5&&(Math.abs(dx)<.6||Math.abs(dy)<.6)&&d<sr*3.4)l=Math.max(l,Math.pow(1-(d-sr)/(sr*2.4),2));}
    lum[i]=l;}
}
const lampX=s=>-.75*Math.cos(Math.PI*s.p);
// o:{w,h,sky:{night,p,phase},min:session minutes,g:0..1 growth,light:0..1,droop:0..1,yaw,t,seed,sun:0..1,ground}
function render(o){
  const W=o.w,H=o.h,g=clamp(o.g,0,1),N=W*H,lum=new Float32Array(N),zb=new Float32Array(N).fill(-1e9),au=new Uint8Array(N);
  const kd=KIND[o.kind]?o.kind:'linden',K=KIND[kd],ck=kd+(o.seed||3),T=cache[ck]||(cache[ck]=build(o.seed||3,K));
  const t=o.t||0,L=o.light===undefined?1:o.light,dr=o.droop||0,gy=Math.round(H*(o.ground||.7)),base=Math.min(W/150,gy/118);
  const zoom=o.empty?base*1.1:base*(1+2.5*(1-ss(.26,.76,g))*.92)*1.1*(1+(K.z-1)*ss(.3,.9,g)),cx=W*(o.cx||.5),cy=Math.cos(o.yaw||0),sy=Math.sin(o.yaw||0);
  const sky=o.sky||{p:.25},Ld=nrm([lampX(sky),.66,.5]),dim=.46+.54*L;
  // sky
  if(!o.bare){if(!o.nosky)heaven(lum,W,H,gy,sky,L,t);
  // soil
  const srf=x=>noise(x*.05+50,3)*5-2.5;
  for(let x=0;x<W;x++){const wx=(x-cx)/zoom,top=gy+srf(wx)*zoom*.55;
    for(let y=Math.max(0,Math.floor(top));y<H;y++){const wy=(y-gy)/zoom,d=(y-top)/zoom,i=y*W+x;
      let v=.17+.16*(noise(wx*.16+9,wy*.42+4)-.5)+.12*(noise(wx*.9,wy*.9)-.5)-.1*ss(4,34,d);
      const q=Math.floor(wx/9),r=Math.floor(wy/7);
      for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++){const hh=h2(q+a+71,r+b+13);if(hh<.24&&r+b>0){const px=(q+a+.5+(h2(q+a,r+b+5)-.5)*.6)*9,py=(r+b+.5)*7,rx=1.2+hh*9,e=Math.hypot((wx-px)/rx,(wy-py)/(rx*.66));if(e<1&&Math.abs(px)>4)v=.2+.42*clamp(.5-(wx-px)/rx*.5-(wy-py)/rx*.7,0,1);else if(e<1.35&&Math.abs(px)>4)v=.02;}}
      if(d<2.2/Math.sqrt(zoom))v=.92;else if(d<4.2)v=.1+.4*(noise(wx*1.4,wy*1.4))*(1-d/4.6);
      lum[i]=v*dim;zb[i]=-500;}
    if(h2(Math.floor(wx*1.3),77)<.3){const hh=(1+3*h2(Math.floor(wx*1.3),78))*Math.min(zoom,1.8);for(let k=0;k<hh;k++){const y=Math.floor(top)-1-k;if(y>=0&&y<H)lum[y*W+x]=.75*dim;}}
  }
  }
  const plot=(X,Y,z,v,gold)=>{X=Math.floor(X);Y=Math.floor(Y);if(X<0||Y<0||X>=W||Y>=H)return;const i=Y*W+X;if(z<zb[i])return;zb[i]=z;lum[i]=v;au[i]=gold|0;};
  const dot=(x,y,r,v,m)=>{const q=Math.ceil(r);for(let b=-q;b<=q;b++)for(let a=-q;a<=q;a++)if(a*a+b*b<=r*r+.3){const X=Math.floor(x+a),Y=Math.floor(y+b);if(X>=0&&Y>=0&&X<W&&Y<H){lum[Y*W+X]=v;au[Y*W+X]=m;}}};
  // roots: a dark channel first, then the root itself
  const SD=5.6;
  const rpass=(halo)=>{(function rec(c,x,y,a0){let a=a0;for(let i=0;i<c.n;i++){const m=ss(0,1,(g-(c.birth+i*c.step))/.1);if(m<=0)return;a=a*(c.lv?.86:1)+c.pts[i]*.6;const l=c.len*m,nx=x+Math.sin(a)*l,ny=y+Math.cos(a)*l*.8;
      const w=Math.max(.35,(c.lv?1.05:2.1)*(1-i/c.n)*(.2+.8*ss(.1,.95,g))*zoom*.5/(c.lv+1)*1.4),n=Math.ceil(l*zoom*1.4)+1;
      for(let k=0;k<=n;k++){const f=k/n;dot(cx+(x+(nx-x)*f)*zoom,gy+(y+(ny-y)*f)*zoom,halo?w+1.4:w,halo?.02:(.62+.38*L)*(c.lv===2?.7:1),halo?0:4);}
      for(const q of c.kids)if(q[0]===i)rec(q[1],nx,ny,a+q[1].ang);x=nx;y=ny;}})(T.root,0,SD,0);};
  if(!o.empty&&!o.bare&&!o.noroot){rpass(true);rpass(false);}
  // seed
  const sdk=1-ss(.3,.5,g);if(sdk>0&&!o.empty&&!o.bare){const rx=3.1*zoom*sdk,ry=4.2*zoom*sdk,X0=cx,Y0=gy+SD*zoom,R=Math.ceil(ry)+2;
    for(let b=-R;b<=R;b++)for(let a=-R;a<=R;a++){const ca=.9,sa=.42,u=(a*ca+b*sa)/rx,v=(-a*sa+b*ca)/ry*(1+.12*u),e=u*u+v*v,X=Math.floor(X0+a),Y=Math.floor(Y0+b);if(X<0||Y<0||X>=W||Y>=H)continue;
      if(e<1){const nz=Math.sqrt(1-e),li=clamp(-u*.6-v*.6+nz*.45,0,1);let q=.16+.95*li;if(Math.abs(u-.12*Math.sin(v*3))<.07&&g>.02)q=.02;lum[Y*W+X]=q*(.65+.35*L);au[Y*W+X]=4;}else if(e<1.45)lum[Y*W+X]=.02;}}
  // plant
  const P=(p)=>[cx+(p[0]*cy+p[2]*sy)*zoom,gy-p[1]*zoom,-p[0]*sy+p[2]*cy];
  const vN=n=>[n[0]*cy+n[2]*sy,n[1],-n[0]*sy+n[2]*cy];
  function limb(p,q,w0,w1){const a=P(p),b=P(q),dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1,n=Math.ceil(l*1.6)+1,ux=-dy/l,uy=dx/l;
    for(let k=0;k<=n;k++){const f=k/n,w=Math.max(.5,(w0+(w1-w0)*f)*zoom*.5),x=a[0]+dx*f,y=a[1]+dy*f,z=a[2]+(b[2]-a[2])*f;
      for(let c=-w;c<=w;c+=.5){const s=c/w,nz=Math.sqrt(Math.max(0,1-s*s)),nx=ux*s,ny=-uy*s;let v=.2+.95*clamp(nx*Ld[0]+ny*Ld[1]+nz*Ld[2],0,1);if(w>1.6)v+=(noise(x*.9+s*2,y*.35)-.5)*.4;if(K.marks&&w>.8){v+=.22;if(noise(x*.22+9,(gy-y)/zoom*.62)>.66&&s<.75)v=.05;}plot(x+ux*c,y+uy*c,z+nz*w/zoom,clamp(v,.1,1)*dim,3);}}}
  function leaf(p,d,az,s,sh,cr){s*=T.habit.size;if(s<.4)return;const o1=turn(d,1.05*T.habit.lean*(cr?K.lean:1)+dr*.9,az,.12-dr*1.15),sd=nrm(crs(o1,VU)),nn=crs(sd,o1),st=.62/zoom,hw=s*T.habit.wide*(cr?K.wide:1);
    for(let a=0;a<=s;a+=st){const f=a/s,ww=hw*Math.pow(Math.sin(Math.PI*Math.pow(f,.72)),.8),arc=-(.16+.3*dr)*s*f*f;
      for(let c=-ww;c<=ww+1e-6;c+=st){const q=c/(hw||1),up=Math.abs(c)*.35;const x=p[0]+o1[0]*a+sd[0]*c+nn[0]*up,y=p[1]+o1[1]*a+sd[1]*c+nn[1]*up+arc,z=p[2]+o1[2]*a+sd[2]*c+nn[2]*up;
        let n=nrm([nn[0]-sd[0]*Math.sign(c)*.4+o1[0]*f*.4,nn[1]-sd[1]*Math.sign(c)*.4,nn[2]-sd[2]*Math.sign(c)*.4+o1[2]*f*.4]);if(n[0]*VU[0]+n[1]*VU[1]+n[2]*VU[2]<0)n=[-n[0],-n[1],-n[2]];const vn=vN(n),e=P([x,y,z]);
        let v=(.14+.95*clamp(vn[0]*Ld[0]+vn[1]*Ld[1]+vn[2]*Ld[2],0,1))*sh;const edge=(ww-Math.abs(c))*zoom;
        if(edge<.75&&s*zoom>6)v=v*.25;if(s*zoom>12&&Math.abs(c)*zoom<.55&&f<.9)v=.04;
        plot(e[0],e[1],e[2]+.4,clamp(v,.03,1)*dim,(v>.62?5:2)+(cr?(v>.62?2:4):0));}}}
  const gir=girth(o.min),flw=[],VU=nrm([-sy*.75,.8,cy*.75]);
  (function rec(nd,p,d,inh){const m=clamp((g-nd.birth)/nd.mat,0,1);if(m<=0)return;const e=1-Math.pow(1-m,2);
    const sway=Math.sin(t*.9+nd.birth*20+nd.lv)*(.012+.02*nd.lv)*L;let nd2=turn(d,nd.tilt+sway,nd.az,K.trop[nd.lv]-dr*(nd.lv?.2:.0));
    const l=nd.len*e*(nd.lv?1:.74+.26*ss(.2,.8,g)),q=[p[0]+nd2[0]*l,p[1]+nd2[1]*l,p[2]+nd2[2]*l];
    const th=nd.lv?.35+.65*ss(0,.5,g-nd.birth):.13+.87*Math.pow(ss(.1,1,g),1.25),gb=nd.lv?1+(gir-1)*.5:gir,w=nd.w*th*gb,kw=nd.kids.length?nd.kids[0].w*th*gb:w*.5;
    limb(p,q,w,nd.lv===0&&nd.kids.length?(nd.kids.find(k=>k.lv===0)||nd).w*th*gb:kw);
    for(const f of nd.lv2){const lm=ss(0,.12,g-f.b)*(1-ss(f.d,f.d+.12,g));if(lm>0){const pp=[p[0]+(q[0]-p[0])*f.t,p[1]+(q[1]-p[1])*f.t,p[2]+(q[2]-p[2])*f.t];const dep=vN(pp)[2],r=Math.hypot(pp[0],pp[2]);leaf(pp,nd2,f.az+Math.sin(t*1.1+f.az*3)*.06*L,f.s*lm,clamp(nd.lv?.62+r*.012+dep*.012+(pp[1]-45)*.004:1,.35,1.1),nd.lv>0);}}
    if(nd.fl&&g>nd.fl.b)flw.push([q,ss(0,.05,g-nd.fl.b)]);
    for(const k of nd.kids)rec(k,q,nd2,w);
  })(T.trunk,[0,-SD*(1-ss(.1,.2,g)*.0),0],[0,1,0],0);
  for(const[f,m]of flw){const e=P(f),r=Math.max(1.8,2.6*zoom)*m;for(let b=-3*zoom;b<=3*zoom;b+=.6)for(let a=-3*zoom;a<=3*zoom;a+=.6){const d=Math.hypot(a,b);if(d>r)continue;const an=Math.atan2(b,a);if(d>r*.55&&Math.cos(an*5)<-.35)continue;plot(e[0]+a,e[1]+b,e[2]+3.5,d<r*.28?.02:1,1);}}
  const off=8*NAMES.indexOf(kd);if(off)for(let i=0;i<N;i++)if(au[i])au[i]+=off;
  return{lum,au,W,H,L,zb,gy};
}
// tree materials, eight slots per type: 1 blossom, 2 leaf in shade, 3 bark, 4 root and seed, 5 leaf in light, 6 crown in shade, 7 crown in light. Colour drains pixel by pixel as the light goes.
const INK=NAMES.flatMap(k=>[[232,240,248],...KIND[k].ink]);
function rgba(r,data){const{lum,au,W,H,L}=r;for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=y*W+x,j=i*4,on=lum[i]>BAY[y&7][x&7],c=on?INK[au[i]&&h2(x+313,y+71)<(L-.12)/.8?au[i]:0]:[16,35,61];data[j]=c[0];data[j+1]=c[1];data[j+2]=c[2];data[j+3]=255;}}
function draw(cv,o){keep=(KIND[o.kind]?o.kind:'linden')+(o.seed||3);const c=cv.getContext('2d');const r=render(Object.assign({},o,{w:cv.width,h:cv.height}));const im=c.createImageData(cv.width,cv.height);rgba(r,im.data);c.putImageData(im,0,0);}
// focused minutes -> growth, and the stage names shown in the readouts
const ST=[[0,0,'SEED'],[5,.12,'ROOT'],[20,.24,'SPROUT'],[60,.42,'SEEDLING'],[150,.6,'SAPLING'],[360,.8,'YOUNG TREE'],[720,1,'IN BLOOM']];
function grow(m){for(let i=1;i<ST.length;i++)if(m<ST[i][0]){const a=ST[i-1],b=ST[i];return a[1]+(b[1]-a[1])*(m-a[0])/(b[0]-a[0]);}return 1;}
function stage(m){let i=0;while(i<ST.length-1&&m>=ST[i+1][0])i++;return{i,name:ST[i][2],next:ST[i+1]?ST[i+1][2]:null,left:ST[i+1]?ST[i+1][0]-m:0};}
// a whole forest in one picture: every finished tree, front rows first. trees:[{id,seed,min}]
const sprites=new Map();
// height follows session length: 25 min is about half of 90 min, 4 hours about one and a half times
const tall=m=>clamp(Math.sqrt((m||25)/90),.3,1.45);
function sprite(t,th,side){const k=[t.kind,t.seed,th,t.min,side].join('/');let s=sprites.get(k);if(!s){const base=th/101,w=Math.ceil(168*base),h=Math.ceil(118*base/.96);s=render({w,h,g:1,light:1,t:1,yaw:(t.seed%63)/10,seed:t.seed,kind:t.kind,min:t.min,sky:{p:[.2,.5,.8][side]},bare:true,ground:.96});for(const c in cache)if(c!==keep)delete cache[c];if(sprites.size>600)sprites.clear();sprites.set(k,s);}return s;}
// Where each tree stands. The spot depends only on its place in the order, so a new tree never moves the others,
// and neighbours in time stand far apart (a golden-ratio scatter).
function layout(W,H,trees){
  const n=trees.length,hor=Math.round(H*.55),th=clamp(Math.sqrt(W*H/(.62*Math.max(1,n))),12,H*.52),m=Math.min(.2,.36*th/W);
  const items=trees.map((tr,i)=>{const f=(.3+i*.7548777)%1,sz=Math.max(7,Math.round(th*(1-.1*f)*tall(tr.min)));return{tr,f,sz,x:Math.round(W*(m+(1-2*m)*((.5+i*.618034)%1))),y:Math.round(H*.94-(H*.94-hor-3)*f),dep:1-.38*f};});
  return{hor,items,order:items.slice().sort((a,b)=>b.f-a.f)};
}
// the field: yh horizon on screen, a camera height (0 at ground level, 1 up high), c zoom around world x fx shown at screen x xs
function field(lum,W,H,yh,hor,a,c,xs,fx){
  const top=Math.round(yh);
  for(let y=top;y<H;y++){const k=(y-yh)/(H-yh);for(let x=0;x<W;x++)lum[y*W+x]=.05+.15*k+.2*(noise(((x-xs)/c+fx)*.12/(.4+k),y*.5)-.5);}
  for(const[wy,v]of[[hor,.7],[hor+(H*.94-hor)*.5,.6],[H*.94,.75]])for(let x=0;x<W;x++){const wx=(x-xs)/c+fx,y=Math.round(yh+(wy-hor)*a+(noise(wx*.04+wy,2)-.5)*3);if(y>=0&&y<H){lum[y*W+x]=v;if(h2(Math.floor(wx*3),wy|0)<.28)for(let k=1;k<2+2*v;k++)if(y>=k)lum[(y-k)*W+x]=v*.8;}}
}
const sideOf=s=>s.p<.35?0:s.p<.65?1:2;
function forest(cv,trees,sel,t,sky){
  sky=sky||{p:.7};const side=sideOf(sky),W=cv.width,H=cv.height,lum=new Float32Array(W*H),au=new Uint8Array(W*H),hit=[];
  const L=layout(W,H,trees);
  heaven(lum,W,H,L.hor,sky,1,t||0);field(lum,W,H,L.hor,L.hor,1,1,0,0);
  for(const{tr,sz,x:x0,y:y0,dep}of L.order){const s=sprite(tr,sz,side);
    for(let y=0;y<s.H;y++)for(let x=0;x<s.W;x++){const q=y*s.W+x;if(s.zb[q]<-1e8)continue;const X=x0+x-(s.W>>1),Y=y0+y-s.gy;if(X<0||Y<0||X>=W||Y>=H)continue;lum[Y*W+X]=s.lum[q]*dep;au[Y*W+X]=s.au[q];}
    if(sel===tr.id)for(let x=-(sz>>2);x<=sz>>2;x++)for(const y of[3,4]){const X=x0+x,Y=y0+y;if(X>=0&&X<W&&Y<H){lum[Y*W+X]=1;au[Y*W+X]=1;}}
    hit.push({id:tr.id,x:x0,y:y0,w:sz*.5,h:sz});}
  const c=cv.getContext('2d'),im=c.createImageData(W,H);rgba({lum,au,W,H,L:1},im.data);c.putImageData(im,0,0);return hit;
}
// The move from a finished tree, over the garden, to the next seed: a real camera in a small world (1 unit = 1/100 of a 90-minute tree).
// Every tree stands farther out than the one before, so there is only open ground behind the newest one and behind the seed.
// Nothing fades: trees come and go because the camera flies over them, and the same ground runs through the whole move.
// Call step() until it answers true (it draws one tree a call), then start(live), then frame(cv,u,sky,t) with u 0..1.
function flight(W,H,trees,next,sky){
  const gy=Math.round(H*.7),base=Math.min(W/150,gy/118),side=sideOf(sky),n=trees.length,F=1.1*Math.min(W,H*1.2),wide=clamp(80*Math.sqrt(n),170,720),dz=5600/wide,skyY=H*.33;
  const size=t=>100*tall(t.min),near=t=>F*size(t)/(101*base),frac=i=>(.5+i*.618034)%1;
  const T=trees.map((tr,i)=>({tr,w:size(tr),x:wide*frac(i),z:i*dz})),A=T[n-1],roomG=105,pass=Math.max(...T.map(t=>t.w))*.95+34,roomA=Math.max(120,near(A.tr)*1.5,pass*F/(H*.5));
  if(n>1)A.z=T[n-2].z+roomA;
  const G={w:size(next),x:wide*((frac(n-1)+.42+.16*h2(next.seed,3))%1),z:A.z+roomG},dA=near(A.tr),dG=near(next)/3.3;
  const dist=Math.max(300,wide*F/W),up=Math.max(170,dist*.5),camZ=-dist;
  // camera at e (0 close to the target .. 1 above the garden)
  function leg(o,d0,room,hold){
    const far=o.z-camZ,N=240,raw=[];
    for(let i=0;i<=N;i++){const d=d0*Math.pow(far/d0,i/N),q=Math.log(d/d0)/Math.log(room*.88/d0),h=q<1?pass*Math.pow(q,1.5):pass+(up-pass)*Math.pow((d-room*.88)/Math.max(1,far-room*.88),.8),b=(d-d0)/(far-d0),sink=F/d-(gy-skyY)/up,most=hold&&sink>0?(H*.95-gy)/sink:1e9;raw.push([d,Math.min(h,most),o.x+(wide/2-o.x)*b]);}
    // rounded off, with both ends left exactly where they are
    const pts=raw.map((p,i)=>{const r=Math.min(14,i,N-i);let a=0,b=0,c=0;for(let k=-r;k<=r;k++){a+=raw[i+k][0];b+=raw[i+k][1];c+=raw[i+k][2];}const m=2*r+1;return[a/m,b/m,c/m];});
    return e=>{const v=clamp(e,0,1)*N,i=Math.min(N-1,Math.floor(v)),f=v-i,g=k=>pts[i][k]+(pts[i+1][k]-pts[i][k])*f,h=g(1);return{z:o.z-g(0),h,x:g(2),yh:gy+(skyY-gy)*Math.min(1,h/up),cut:F*h/(d0*.8)};};
  }
  const legA=leg(A,dA,roomA,true),legG=leg(G,dG,roomG),src=[];
  // how large each older tree ever gets on screen, so that it is drawn in enough detail
  const big=T.map(()=>0);for(const l of[legA,legG])for(let k=0;k<=80;k++){const c=l(k/80);T.forEach((o,i)=>{const d=o.z-c.z;if(d<8)return;const s=F/d,x=W/2+(o.x-c.x)*s,top=c.yh+(c.h-o.w*.95)*s,r=o.w*.5*s;if(top<H&&x+r>0&&x-r<W)big[i]=Math.max(big[i],o.w*s);});}
  let i=0,shotA=null,shotB=null,bareA=null;
  const shot=o=>render(Object.assign({w:W,h:H,light:1,sky,nosky:true},o));
  function step(){if(i>=n-1)return true;const o=T[i],th=clamp(big[i],20,230),b=th/101,w=Math.ceil(168*b),h=Math.ceil(118*b/.96);src[i]={r:render({w,h,g:1,light:1,t:1,yaw:(o.tr.seed%63)/10,seed:o.tr.seed,kind:o.tr.kind,min:o.tr.min,sky:{p:[.2,.5,.8][side]},bare:true,ground:.96}),cx:w>>1,gy:Math.round(h*.96),th};for(const c in cache)if(c!==keep)delete cache[c];i++;return i>=n-1;}
  function start(live){const a={g:1,yaw:live.yaw,t:live.t,seed:A.tr.seed,kind:A.tr.kind,min:A.tr.min};shotA=shot(a);bareA=shot(Object.assign({noroot:true},a));shotB=shot({g:0,yaw:.4,t:live.t,seed:next.seed});src[n-1]={r:shotA,cx:W/2,gy,th:101*base};}
  // draws a source picture into lum/au. part 0: the tree, 1: the soil and its grass
  function blit(lum,au,s,X,Y,k,dep,part){
    const r=s.r,x0=part?0:Math.max(0,Math.floor(X-s.cx*k)),x1=part?W:Math.min(W,Math.ceil(X+(r.W-s.cx)*k)),y0=Math.max(0,Math.floor(Y-s.gy*k)),y1=Math.min(H,Math.ceil(Y+(r.H-s.gy)*k)),m=clamp(Math.round(1/k),1,5);
    for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++){let hit=0,sum=0,mat=0;
      for(let v=0;v<m;v++)for(let u=0;u<m;u++){let sx=Math.floor((x+(u+.5)/m-X)/k+s.cx);if(part)sx=sx<0?-1-sx:sx>=r.W?2*r.W-1-sx:sx;const sy=Math.floor((y+(v+.5)/m-Y)/k+s.gy);if(sx<0||sy<0||sx>=r.W||sy>=r.H)continue;const q=sy*r.W+sx,z=r.zb[q],tree=z>-1e8&&z!==-500;
        if(part?(z===-500||(z<=-1e8&&r.lum[q]>0)):tree){hit++;sum+=r.lum[q];if(r.au[q])mat=r.au[q];}}
      if(hit*2.4<m*m)continue;const q=y*W+x;lum[q]=sum/hit*dep;au[q]=mat;}
  }
  // the ground, fixed in the world: the same soil tone as the cut below, with grass that stays where it grows
  function land(lum,c){
    const y0=Math.max(0,Math.ceil(c.yh));
    for(let y=y0;y<H;y++){const d=F*c.h/Math.max(.5,y+.5-c.yh),z=c.z+d,s=F/d,fine=clamp(s*3-.35,0,1),mid=clamp(s*9-.5,0,1);for(let x=0;x<W;x++){const X=c.x+(x-W/2)/s;lum[y*W+x]=.17+.2*mid*(noise(X*.055+40,z*.055)-.5)+.14*fine*(noise(X*.3+9,z*.3)-.5)-.05*(1-mid);}}
    const hy=Math.round(c.yh);if(hy>=0&&hy<H)for(let x=0;x<W;x++)lum[hy*W+x]=.8;
    if(c.h<1)return;
    const cell=22,z1=c.z+F*c.h/Math.max(1,H-c.yh),z2=Math.min(c.z+900,z1+1100);
    for(let b=Math.floor(z2/cell);b>=Math.floor(z1/cell)-1;b--){const s0=F/Math.max(4,b*cell-c.z),half=W/2/s0+cell;for(let a=Math.floor((c.x-half)/cell);a<=(c.x+half)/cell;a++){const r=h2(a+501,b+77);if(r>.42)continue;const z=(b+h2(a,b+9))*cell-c.z;if(z<5)continue;const s=F/z,x=Math.round(W/2+((a+h2(a+3,b))*cell-c.x)*s),y=Math.round(c.yh+c.h*s),tall=clamp((2+r*9)*s,1,9);
      for(let g=0;g<(s>.5?3:1);g++){const X=x+g*Math.max(1,Math.round(s*1.2))-1,t=tall*(g===1?1:.6);if(X<0||X>=W)continue;for(let k=0;k<t;k++){const Y=y-k;if(Y>=c.yh&&Y<H)lum[Y*W+X]=.8-.3*clamp(z/900,0,1);}}}}
  }
  const ease=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
  function frame(cv,u,sky,t){
    // the way out from the tree, a short stop above the garden, then the way in to the seed
    const out=u<.5,e=ease(out?clamp(u/.45,0,1):clamp((1-u)/.45,0,1)),c=(out?legA:legG)(e),lum=new Float32Array(W*H),au=new Uint8Array(W*H);
    heaven(lum,W,H,c.yh,sky,1,t);land(lum,c);
    for(let k=n-1;k>=0;k--){const o=T[k],d=o.z-c.z,s=src[k];if(d<8||!s)continue;const p=F/d;blit(lum,au,s,W/2+(o.x-c.x)*p,c.yh+c.h*p,o.w*p/s.th,1-.38*clamp((d-200)/900,0,1),0);}
    if(c.yh+c.cut<H+12){const X=W/2+((out?A:G).x-c.x)*F/((out?A:G).z-c.z),Y=c.yh+c.cut;
      // roots lie in the cut itself, so they go first as the cut moves away from the tree
      const go=ss(H*.004,H*.2,c.cut);let s=out?shotA:shotB;if(out&&go>0){s=Object.assign({},shotA,{lum:shotA.lum.slice(),au:shotA.au.slice()});for(let q=0;q<s.lum.length;q++)if(shotA.zb[q]===-500&&h2(q%W+5,(q/W|0)+91)<go){s.lum[q]=bareA.lum[q];s.au[q]=bareA.au[q];}}blit(lum,au,{r:s,cx:W/2,gy},X,Y,1,1,1);}
    const x=cv.getContext('2d'),im=x.createImageData(W,H);rgba({lum,au,W,H,L:1},im.data);x.putImageData(im,0,0);
  }
  return{step,start,frame,W,H};
}
root.SeedArt={KINDS:NAMES,forest,flight,render,rgba,draw,grow,stage,ST};
})(typeof window!=='undefined'?window:globalThis);

// Timer rules and blocklist matching. No screen code here, so it can be tested alone.
const Core = (() => {
  const AWAY = 15 * 60;
  const defaults = () => ({ list: [['youtube.com', 1], ['reddit.com', 1], ['instagram.com', 1], ['Steam', 1], ['Discord', 1]], allow: [], sound: true, motion: true,
    grace: 10, len: 50, pf: 25, pb: 5, pl: 15, pn: 4, top: true, at: 0 });
  const fresh = (mode) => ({ mode: mode || 'focus', phase: 'idle', len: 0, prog: 0, lost: 0, grace: 0, round: 1, left: 0, seed: 1 + Math.floor(Math.random() * 9999), paused: false, why: '' });

  const KINDS = ['linden', 'spruce', 'birch', 'cherry', 'maple', 'willow'];
  // every seed gets a random type, never the same one twice in a row
  function kind(last) { const k = KINDS.filter((x) => x !== last); return k[Math.floor(Math.random() * k.length)]; }
  function plant(s, c) {
    // a Pomodoro set shares one tree: only the first round gets a new one
    if (s.phase !== 'ready') { s.kind = kind(s.kind); s.round = 1; s.rounds = s.mode === 'pomo' ? c.pn : 1; s.mins = 0; s.gone = 0; if (s.used) s.seed = 1 + Math.floor(Math.random() * 9999); }
    Object.assign(s, { phase: 'focus', len: 60 * (s.mode === 'pomo' ? c.pf : c.len), prog: 0, lost: 0, grace: s.phase === 'ready' ? s.grace : 0, paused: false, why: 'grow' });
    s.used = true; if (!s.sid || s.round === 1) s.sid = Date.now().toString(36) + Math.floor(Math.random() * 46656).toString(36);
  }
  const REFILL = 300;
  // dt in seconds. sig: {blocked, away}. Returns the events that happened.
  function tick(s, c, dt, sig) {
    const ev = [];
    if (s.phase === 'focus') {
      if (s.paused) s.why = 'pause';
      else if (sig.away) s.why = 'away';
      else if (sig.blocked) {
        s.grace = Math.min(c.grace + 1, s.grace + dt);
        if (s.grace > c.grace) { s.why = 'wilt'; const d = Math.min(s.prog, dt); s.prog -= d; s.lost += d; } else s.why = 'grace';
      } else {
        s.why = 'grow'; s.grace = Math.max(0, s.grace - dt * Math.max(1, c.grace) / REFILL); // the grace comes back slowly, over five minutes, so short visits add up
        s.prog = Math.min(s.len, s.prog + dt);
        if (s.prog >= s.len - 0.001) {
          s.mins = (s.mins || 0) + s.len / 60; s.gone = (s.gone || 0) + s.lost;
          if (s.mode === 'pomo') { s.phase = 'break'; s.long = s.round >= (s.rounds || c.pn); s.left = 60 * (s.long ? c.pl : c.pb); } else s.phase = 'done';
          if (s.phase === 'done' || s.long) { ev.push({ tree: harvest(s) }); newSeed(s); } else ev.push({ round: s.round });
        }
      }
    } else if (s.phase === 'break') { s.left -= dt; if (s.left <= 0) { endBreak(s); ev.push({ breakOver: true }); } }
    return ev;
  }
  function endBreak(s) { s.left = 0; if (s.long) { s.round = 1; s.phase = 'idle'; s.long = false; } else { s.round++; s.phase = 'ready'; s.prog = 0; s.lost = 0; } }
  // the finished tree, or null when no round was completed
  function harvest(s) { return s.mins > 0 ? { seed: s.seed, kind: s.kind || 'linden', min: Math.round(s.mins), sid: s.sid, mode: s.mode, lost: Math.round(s.gone || 0) } : null; }
  // how much of the tree is grown, 0..1, counted over all rounds of a set
  function share(s) { if (s.phase === 'idle' || s.phase === 'done' || (s.phase === 'break' && s.long)) return 0; const n = s.rounds || 1; return s.phase === 'break' ? s.round / n : s.phase === 'ready' ? (s.round - 1) / n : (s.round - 1 + (s.len ? s.prog / s.len : 0)) / n; }
  function newSeed(s) { s.seed = 1 + Math.floor(Math.random() * 9999); s.used = false; s.prog = 0; s.lost = 0; s.mins = 0; s.gone = 0; }

  const clean = (u) => String(u || '').trim().toLowerCase().replace(/^[a-z]+:\/\//, '').replace(/^www\./, '');
  function host(u) { u = clean(u); if (!u || /\s/.test(u)) return ''; const h = u.split(/[/?#]/)[0].replace(/:\d+$/, ''); return h.includes('.') ? h : ''; }
  const isSite = (e) => /\./.test(e) && !/\.exe$/i.test(e.trim());
  const flat = (x) => String(x || '').toLowerCase().replace(/\.exe$/, '').replace(/[\s_-]/g, '');
  const BR = ['chrome', 'msedge', 'firefox', 'brave', 'opera', 'vivaldi', 'arc', 'chromium', 'thorium', 'librewolf', 'waterfox', 'floorp', 'zen', 'duckduckgo', 'mullvadbrowser', 'comet'];
  // exceptions: a link (playlist, video or page) or words from the window title
  const param = (u, k) => (String(u).match(new RegExp('[?&]' + k + '=([^&#]+)', 'i')) || [])[1] || '';
  function excused(allow, front) {
    if (!BR.includes(flat(front.proc))) return false;
    const u = String(front.url || '').trim(), h = host(u), full = clean(u).replace(/^m\./, ''), title = String(front.title || '').toLowerCase();
    return (allow || []).some((e) => {
      e = String(e).trim(); if (!e) return false; const eh = host(e);
      if (!eh) return title.includes(e.toLowerCase());
      if (!h || !(h === eh || h.endsWith('.' + eh))) return false;
      const list = param(e, 'list'), vid = param(e, 'v'); if (list) return param(u, 'list') === list; if (vid) return param(u, 'v') === vid;
      const w = clean(e).replace(/^m\./, '').replace(/\/$/, ''); return w === eh || full === w || /^[/?#]/.test(full.slice(w.length)) && full.startsWith(w);
    });
  }
  // front: {proc, title, url}. Returns the matching blocklist entry or ''.
  function match(list, front) {
    const proc = flat(front.proc), web = BR.includes(proc), h = host(front.url), full = clean(front.url);
    for (const [e, on] of list) {
      if (!on) continue;
      if (isSite(e)) {
        if (!web) continue;
        const w = clean(e).replace(/\/$/, ''), wh = w.split('/')[0];
        if (h) { if (w === wh ? h === wh || h.endsWith('.' + wh) : (full === w || full.startsWith(w + '/') || full.startsWith(w + '?'))) return e; }
        else if (w === wh) { // no address (full screen, or a browser that hides it): fall back to the site's name in the title
          const name = wh.split('.').slice(-2)[0];
          if (name.length >= 4 && new RegExp('(^|[^a-z0-9])' + name.replace(/[^a-z0-9]/g, '\\$&') + '([^a-z0-9]|$)', 'i').test(front.title || '')) return e;
        }
      } else {
        const w = flat(e); if (!w) continue;
        if (proc.startsWith(w)) return e;
        if (proc === 'applicationframehost' && flat(front.title).includes(w)) return e;
      }
    }
    return '';
  }
  function parse(line) { const a = line.replace(/\r$/, '').split('\t'); if (a.length !== 4 || !/^\d+$/.test(a[0])) return null; const d = (x) => { try { return decodeURIComponent(x); } catch { return ''; } }; return { idle: +a[0], proc: d(a[1]), title: d(a[2]), url: d(a[3]) }; }
  // share of the session done -> growth of the drawing, and the stage name
  const PG = [[0, 0, 'SEED'], [.04, .12, 'ROOT'], [.12, .24, 'SPROUT'], [.28, .42, 'SEEDLING'], [.5, .6, 'SAPLING'], [.75, .8, 'YOUNG TREE'], [1, 1, 'IN BLOOM']];
  function growth(p) { for (let i = 1; i < PG.length; i++) if (p < PG[i][0]) { const a = PG[i - 1], b = PG[i]; return a[1] + (b[1] - a[1]) * (p - a[0]) / (b[0] - a[0]); } return 1; }
  function stage(p) { let n = ''; for (const x of PG) if (p >= x[0]) n = x[2]; return n; }
  // Where the sun or moon stands now. The place is guessed from the computer's time zone alone; nothing is looked up.
  const PLACE = { Oslo: [59.9, 10.8], Stockholm: [59.3, 18.1], Copenhagen: [55.7, 12.6], Helsinki: [60.2, 24.9], Reykjavik: [64.1, -21.9], London: [51.5, -.1], Dublin: [53.3, -6.3], Paris: [48.9, 2.4], Berlin: [52.5, 13.4], Amsterdam: [52.4, 4.9], Brussels: [50.8, 4.4], Zurich: [47.4, 8.5], Vienna: [48.2, 16.4], Madrid: [40.4, -3.7], Lisbon: [38.7, -9.1], Rome: [41.9, 12.5], Athens: [38, 23.7], Warsaw: [52.2, 21], New_York: [40.7, -74], Chicago: [41.9, -87.6], Denver: [39.7, -105], Los_Angeles: [34.1, -118.2], Tokyo: [35.7, 139.7], Singapore: [1.4, 103.8], Sydney: [-33.9, 151.2], Auckland: [-36.8, 174.8] };
  function place(d, zone) {
    const p = PLACE[String(zone || '').split('/').pop()]; if (p) return p;
    const y = d.getFullYear(), off = -Math.max(new Date(y, 0, 1).getTimezoneOffset(), new Date(y, 6, 1).getTimezoneOffset()) / 60; return [45, off * 15];
  }
  function sunTimes(d, zone) {
    const [lat, lon] = place(d, zone), R = Math.PI / 180, day = Date.UTC(d.getFullYear(), d.getMonth(), d.getDate());
    const n = (day - Date.UTC(d.getFullYear(), 0, 0)) / 864e5, B = 2 * Math.PI * (n - 81) / 364, dec = -23.44 * R * Math.cos(2 * Math.PI * (n + 10) / 365.25);
    const eq = 9.87 * Math.sin(2 * B) - 7.53 * Math.cos(B) - 1.5 * Math.sin(B), noon = day + (12 - lon / 15 - eq / 60) * 36e5;
    const c = (Math.sin(-.833 * R) - Math.sin(lat * R) * Math.sin(dec)) / (Math.cos(lat * R) * Math.cos(dec)), half = Math.acos(Math.max(-.98, Math.min(.98, c))) / R / 15 * 36e5;
    return { rise: noon - half, set: noon + half };
  }
  // night: sun or moon; p: 0 rising on the left .. 1 setting on the right; phase: 0 new moon, .5 full
  function sky(d, zone) {
    const t = +d, { rise, set } = sunTimes(d, zone), night = t < rise || t >= set, a = night ? (t < rise ? set - 864e5 : set) : rise, b = night ? (t < rise ? rise : rise + 864e5) : set;
    return { night, p: Math.max(0, Math.min(1, (t - a) / (b - a))), phase: ((t - Date.UTC(2000, 0, 6, 18, 14)) / 864e5 / 29.530588853 % 1 + 1) % 1 };
  }
  return { excused, harvest, share, sky, sunTimes, KINDS, AWAY, defaults, fresh, plant, tick, endBreak, newSeed, match, host, parse, growth, stage, isSite, BR };
})();
window.FokusRegler = Core;
