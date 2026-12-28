// Icon set of the approved drafts: 24-unit grid, isometric solids. The colour says what a command does to the material.
export const SEM={dark:{n:['#D5DCE6','#9EA9B8','#717D8D'],add:['#9CCBFF','#4C97FF','#2B6CD4'],cut:['#FFB3A8','#FF6F61','#CF4437'],mod:['#FFE59A','#FFC93D','#D39A12'],ref:['#94EBD3','#35C9A3','#1C9477'],ln:'#C3CBD6'},
 light:{n:['#E9EDF2','#BCC6D2','#8E9AAA'],add:['#8CBEFF','#2F7DF0','#1C58B8'],cut:['#FFA79B','#EE5344','#B33327'],mod:['#FFDD7A','#F2B41C','#B37F08'],ref:['#7FDCC2','#17A683','#0D7359'],ln:'#4A5665'}};
export const r=n=>Math.round(n*100)/100;
export const P=(x,y,z,o=[12,12])=>[r(o[0]+(x-y)*.866),r(o[1]+(x+y)*.5-z)];
export const poly=(pts,f,s,w=.5)=>`<path d="M${pts.map(p=>p.join(' ')).join('L')}Z" fill="${f}" stroke="${s??f}" stroke-width="${w}" stroke-linejoin="round"/>`;
export const box=(x,y,z,w,d,h,c,o)=>{const q=(a,b,e)=>P(x+a,y+b,z+e,o);return poly([q(0,0,h),q(w,0,h),q(w,d,h),q(0,d,h)],c[0])+poly([q(0,d,h),q(w,d,h),q(w,d,0),q(0,d,0)],c[1])+poly([q(w,0,h),q(w,d,h),q(w,d,0),q(w,0,0)],c[2])};
export const prism=(prof,D,cols,n,o)=>{let s='';for(let i=0;i<prof.length-1;i++){const[a,b]=prof[i],[c,e]=prof[i+1];if(cols[i])s+=poly([P(a,0,b,o),P(c,0,e,o),P(c,D,e,o),P(a,D,b,o)],cols[i])}return s+poly(prof.map(([a,b])=>P(a,D,b,o)),n[1])};
export const L=(d,c,w=1.6,x='')=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${x}/>`;
export const E=(cx,cy,a,b,f,s='none',w=0)=>`<ellipse cx="${cx}" cy="${cy}" rx="${a}" ry="${b}" fill="${f}" stroke="${s}" stroke-width="${w}"/>`;
export const cyl=(cx,cy,a,b,h,c)=>`<path d="M${cx-a} ${cy}v${h}a${a} ${b} 0 0 0 ${2*a} 0v${-h}z" fill="${c[1]}"/><path d="M${cx+a*.25} ${cy}v${h+b*.97}a${a} ${b} 0 0 0 ${a*.75} ${-b*.97}v${-h}z" fill="${c[2]}"/>`+E(cx,cy,a,b,c[0]);
export const pit=(cx,cy,a,b,d,c)=>{const x=a*(1-d/(2*b)),m=[r(cx),r(cy+d-b)];return poly([[cx,cy-b],[cx+a,cy],[r(cx+x),r(cy+d/2)],m],c[2],c[2],.2)+poly([[cx,cy-b],[cx-a,cy],[r(cx-x),r(cy+d/2)],m],c[1],c[1],.2)+poly([m,[r(cx+x),r(cy+d/2)],[cx,cy+b],[r(cx-x),r(cy+d/2)]],c[0],c[0],.2)};
const path=(pts)=>'M'+pts.map(p=>r(p[0])+' '+r(p[1])).join('L')+'Z';
const eo=(a,b,f)=>`<path fill-rule="evenodd" d="${path(a)}${path(b)}" fill="${f}"/>`;
const arc=(a,b,n,f)=>Array.from({length:n+1},(_,i)=>f(a+(b-a)*i/n));
const inside=(p,q)=>{let c=false;for(let i=0,j=q.length-1;i<q.length;j=i++){const[a,b]=q[i],[d,e]=q[j];if((b>p[1])!==(e>p[1])&&p[0]<(d-a)*(p[1]-b)/(e-b)+a)c=!c}return c};
const meet=(a,b)=>{const t=[...a.filter(p=>inside(p,b)),...b.filter(p=>inside(p,a))],m=[t.reduce((s,p)=>s+p[0],0)/t.length,t.reduce((s,p)=>s+p[1],0)/t.length];return t.sort((p,q)=>Math.atan2(p[1]-m[1],p[0]-m[0])-Math.atan2(q[1]-m[1],q[0]-m[0]))};
const TAU=2*Math.PI, rad=d=>d*Math.PI/180;
const hole=(w,d,h,R,o,s)=>{const c=y=>arc(0,TAU,72,t=>P(w/2+R*Math.cos(t),y,h/2+R*Math.sin(t),o)).slice(0,-1),A=c(d),B=c(0);
 return poly([P(0,0,h,o),P(w,0,h,o),P(w,d,h,o),P(0,d,h,o)],s.n[0])+poly([P(w,0,h,o),P(w,d,h,o),P(w,d,0,o),P(w,0,0,o)],s.n[2])+eo(A,meet(A,B),s.cut[1])+eo([P(0,d,h,o),P(w,d,h,o),P(w,d,0,o),P(0,d,0,o)],A,s.n[1])};
const wash=(R,q,h,k,cx,cy,a,b,s)=>{const p=(ρ,d,z)=>[r(cx+ρ*Math.cos(rad(d))),r(cy+ρ*k*Math.sin(rad(d))-z)];
 return poly([...arc(180,360,30,d=>p(q,d,h)),...arc(360,180,30,d=>p(q,d,0))],s.add[2],s.add[2],.2)
 +poly([p(q,b,0),p(R,b,0),p(R,b,h),p(q,b,h)],s.add[0],s.add[0],.3)+poly([p(q,a,0),p(R,a,0),p(R,a,h),p(q,a,h)],s.add[0],s.add[0],.3)
 +(a>0?poly([...arc(0,a,10,d=>p(R,d,h)),...arc(a,0,10,d=>p(R,d,0))],s.add[2],s.add[2],.2):'')
 +poly([...arc(b,180,20,d=>p(R,d,h)),...arc(180,b,20,d=>p(R,d,0))],s.add[1],s.add[1],.2)
 +poly([...arc(b,360+a,60,d=>p(R,d,h)),...arc(360+a,b,60,d=>p(q,d,h))],s.add[1].replace(/.*/,s.add[1]),s.add[1],.2)};
const tip=(x,y,d,c,z=2.6)=>{const a=rad(d);return poly([[r(x+z*Math.cos(a)),r(y+z*Math.sin(a))],[r(x+z*.8*Math.cos(a+2.3)),r(y+z*.8*Math.sin(a+2.3))],[r(x+z*.8*Math.cos(a-2.3)),r(y+z*.8*Math.sin(a-2.3))]],c,c,.6)};
const pencil=(x,y,z,s)=>`<g transform="translate(${x} ${y}) rotate(45) scale(${z})">`+poly([[-1.5,-9.4],[1.5,-9.4],[1.5,-3],[-1.5,-3]],s.mod[1],s.mod[1],.3)+poly([[0,-9.4],[1.5,-9.4],[1.5,-3],[0,-3]],s.mod[2],s.mod[2],.3)+poly([[-1.5,-3],[1.5,-3],[0,0]],s.n[0],s.n[0],.3)+poly([[-1.5,-11.4],[1.5,-11.4],[1.5,-9.8],[-1.5,-9.8]],s.cut[1],s.cut[1],.3)+'</g>';
const dot=(x,y,c,q=1.7)=>`<circle cx="${x}" cy="${y}" r="${q}" fill="${c}"/>`;
const ball=(x,y,R,c)=>`<circle cx="${x}" cy="${y}" r="${R}" fill="${c[1]}"/>`+`<path d="M${r(x+R*.35)} ${r(y-R*.937)}A${R} ${R} 0 0 1 ${r(x-R*.6)} ${r(y+R*.8)}A${r(R*1.35)} ${r(R*1.35)} 0 0 0 ${r(x+R*.35)} ${r(y-R*.937)}z" fill="${c[2]}"/>`+`<ellipse cx="${r(x-R*.34)}" cy="${r(y-R*.42)}" rx="${r(R*.3)}" ry="${r(R*.2)}" fill="${c[0]}" transform="rotate(-38 ${r(x-R*.34)} ${r(y-R*.42)})"/>`;
const O=[12,9];
export const T={ // tool icons: (s)=svg
 uzat:s=>box(0,0,0,12,12,1.6,s.n,[12,8.6])+box(2.6,2.6,1.6,6.8,6.8,8,s.add,[12,8.6]),
 kes:s=>box(0,0,0,12,12,7,s.n,[12,10])+pit(12,9,5.8,3.35,3.4,s.cut),
 dondur:s=>wash(9.4,3.6,5.4,.46,12,18,15,100,s)+L('M12 .9v18.4',s.ln,1.3)+L('M6.2 6.6a6.4 2.7 0 0 1 11-2.2',s.mod[1],1.7)+tip(18.2,5.7,55,s.mod[1],2.3),
 delik:s=>hole(14,4.6,13,5.3,[7.9,14],s),
 yuvarla:s=>{const a=[];for(let i=0;i<=8;i++){const t=i/8*Math.PI/2;a.push([5+7*Math.sin(t),3+7*Math.cos(t)])}return prism([[0,0],[0,10],...a,[12,0]],9,[null,s.n[0],...Array(8).fill(0).map((_,i)=>i<4?s.mod[0]:s.mod[1]),s.n[2]],s.n,[10.4,11.6])},
 pah:s=>prism([[0,0],[0,10],[8,10],[12,6],[12,0]],9,[null,s.n[0],s.mod[1],s.n[2]],s.n,[10.4,11.6]),
 kabuk:s=>{const o=[12,9.4],w=12,t=1.7,h=9,q=(x,y,z)=>P(x,y,z,o),m=s.mod;return box(0,0,0,w,w,t,[m[0],s.n[1],s.n[2]],o)+poly([q(t,t,h),q(w,t,h),q(w,t,t),q(t,t,t)],m[1])+poly([q(t,t,h),q(t,w,h),q(t,w,t),q(t,t,t)],m[2])+poly([q(0,0,h),q(w,0,h),q(w,t,h),q(t,t,h),q(t,w,h),q(0,w,h)],s.n[0])+poly([q(w,0,h),q(w,t,h),q(w,t,0),q(w,0,0)],s.n[2])+poly([q(0,w,h),q(t,w,h),q(t,w,0),q(0,w,0)],s.n[1])},
 egim:s=>{const o=[12,9.6],h=9.4,i=2.7,w=12;const q=(x,y,z)=>P(x,y,z,o),t=[q(i,i,h),q(w-i,i,h),q(w-i,w-i,h),q(i,w-i,h)];return poly([t[3],t[2],q(w,w,0),q(0,w,0)],s.mod[1])+poly([t[1],t[2],q(w,w,0),q(w,0,0)],s.mod[2])+poly(t,s.n[0])+L(`M${q(0,w,0).join(' ')}V${r(q(0,w,h)[1])}M${q(w,0,0).join(' ')}V${r(q(w,0,h)[1])}`,s.ln,1.2,'stroke-dasharray="1.9 1.7"')},
 kaburga:s=>box(0,0,0,12,11,1.8,s.n,[11.6,10.4])+box(0,0,1.8,2,11,9,s.n,[11.6,10.4])+prism([[2,1.8],[2,9],[10,1.8]],2.6,[null,s.add[0]],[0,s.add[1]],[8,12.6]),
 supur:s=>`<path d="M5.6 18.4C5.6 9.5 9 7 18 6.6" fill="none" stroke="${s.add[1]}" stroke-width="6.4"/><path d="M4.1 18C4.1 8.6 8 5.4 18 5" fill="none" stroke="${s.add[0]}" stroke-width="2.4"/>`+E(5.6,18.6,3.2,1.8,s.add[2])+E(18.2,6.6,1.7,3.2,s.n[0]),
 gecis:s=>poly([[8.4,5.2],[15.6,5.2],[20.6,18],[3.4,18]],s.add[1])+poly([[15.6,5.2],[20.6,18],[14.4,18],[13,5.2]],s.add[2],s.add[2],.2)+E(12,5.2,3.6,1.7,s.n[0])+`<path d="M3.4 18a8.6 3.2 0 0 0 17.2 0z" fill="${s.add[1]}"/><path d="M14 21.1a8.6 3.2 0 0 0 6.6-3.1h-6.2z" fill="${s.add[2]}"/>`,
 ayna:s=>poly([[9.4,6],[9.4,18.4],[2.4,18.4]],s.n[1])+poly([[14.6,6],[14.6,18.4],[21.6,18.4]],s.add[1])+L('M12 2.6v18.8',s.ref[1],1.5,'stroke-dasharray="2.6 2.4"'),
 dizi:s=>box(0,0,0,5,5,5,s.n,[5.4,14])+box(0,0,0,5,5,5,s.add,[12.2,10.6])+box(0,0,0,5,5,5,s.add,[19,7.2].map((v,i)=>i?v:18.6)),
 dairesel:s=>L('M12 4.4a7.6 7.6 0 1 1-.01 0',s.ln,1,'stroke-dasharray="1.4 2.2" opacity=".7"')+[0,1,2,3,4,5].map(i=>{const a=i*Math.PI/3-Math.PI/2;return`<circle cx="${r(12+7.6*Math.cos(a))}" cy="${r(12+7.6*Math.sin(a))}" r="2.7" fill="${i?s.add[1]:s.n[1]}"/>`}).join(''),
 birlestir:s=>{const lens=(a,b,R,c,d,Q)=>{const A=arc(0,TAU,90,t=>[a+R*Math.cos(t),b+R*Math.sin(t)]).slice(0,-1),B=arc(0,TAU,90,t=>[c+Q*Math.cos(t),d+Q*Math.sin(t)]).slice(0,-1);return meet(A,B).map(p=>p.map(r))};return ball(15.4,8.6,7,s.n)+ball(8.6,15.4,7,s.add)+poly(lens(15.4,8.6,7,8.6,15.4,7),s.mod[1],s.mod[1],.3)},
 eskiz:s=>`<rect x="2" y="4.2" width="16.6" height="16.6" rx="2" fill="${s.ref[1]}" fill-opacity=".2" stroke="${s.ref[1]}" stroke-width="1.3"/>`+L('M5.6 17.2V10a3 3 0 0 1 3-3H12M5.6 17.2H15V12.6',s.add[1],1.7)+dot(5.6,17.2,s.ln)+dot(15,17.2,s.ln)+pencil(12.8,11.2,.98,s),
 duzlem:s=>{const o=[12,13.2];return box(0,0,0,9.4,9.4,3.4,s.n,o)+poly([[12,3],[22.4,9],[12,15],[1.6,9]],s.ref[1],s.ref[1],.6).replace('fill="'+s.ref[1]+'"','fill="'+s.ref[1]+'" fill-opacity=".8"')+L('M12 9.4V3',s.ln,1.6)+tip(12,3.2,-90,s.ln,2.2)},
 olc:s=>`<g transform="rotate(-38 12 12)"><rect x="1.6" y="8" width="20.8" height="8" rx="1.4" fill="${s.ref[1]}"/>${[5,8,11,14,17,20].map((x,i)=>`<path d="M${x-.5} 8v${i%2?4.6:3}" stroke="#fff" stroke-width="1.2" opacity=".95"/>`).join('')}</g>`,
 kesit:s=>box(0,0,0,12,12,9,s.n,[12,10])+poly([P(12,0,9,[12,10]),P(12,12,9,[12,10]),P(12,12,0,[12,10]),P(12,0,0,[12,10])],s.cut[1])+[2,5,8].map(i=>L(`M${P(12,i+3,9,[12,10]).join(' ')}L${P(12,i,1,[12,10]).join(' ')}`,'#fff',.9,'opacity=".8"')).join(''),
 mafsal:s=>box(0,0,0,7,7,6,s.n,[7.4,12])+box(0,0,0,7,7,6,s.add,[16.6,6.4])+`<circle cx="12" cy="12.4" r="3.1" fill="${s.mod[1]}"/>`+E(12,12.4,1.1,1.1,'#fff'),
 cizim:s=>`<rect x="2.6" y="4" width="18.8" height="16" rx="1.8" fill="${s.n[0]}" stroke="${s.n[2]}" stroke-width=".8"/>`+L('M5.6 8h6v5h-6zM14.4 8h4M14.4 10.5h4',s.add[2],1.3)+`<rect x="13.4" y="15" width="6" height="3" fill="${s.add[1]}"/>`,
 uretim:s=>box(0,0,0,11,11,4.5,s.n,[12,12.4])+`<path d="M10 1.6h4v7l-2 3.4-2-3.4z" fill="${s.cut[1]}"/><path d="M12 1.6h2v7l-2 3.4z" fill="${s.cut[2]}"/>`,
 yuzey:s=>`<path d="M2.4 14.6C6 8 9 10 12 7.4s6-4 9.6-1.6c-2 4-1.6 6-3.6 9.4s-6 1.4-8.6 3.4-5 .4-7-4z" fill="${s.add[1]}"/>`+L('M7 9.6c1 3 1.6 5.4 3 8.4M14.4 5.6c.6 3 .8 6 1.6 10.4M4.6 11.4c5 2 10 .6 15.6-3',s.add[0],1),
 govde:s=>box(0,0,0,10.4,10.4,9.6,s.add,[12,11.4]),parca:s=>box(0,0,0,10.4,10.4,9.6,s.n,[12,11.4]),
 malzeme:s=>`<circle cx="12" cy="12" r="9" fill="${s.n[1]}"/><path d="M12 3a9 9 0 0 1 0 18c4-3 5-14 0-18z" fill="${s.n[2]}"/>`+E(8.6,8,2.6,1.8,'#fff').replace('/>',' opacity=".75" transform="rotate(-35 8.6 8)"/>'),
 degisken:s=>`<rect x="2.6" y="4.4" width="18.8" height="15.2" rx="3" fill="${s.ref[1]}"/>`+L('M11 8c-2.4-.6-2.6 1-3 4s-.8 4.4-2.4 4M6.6 11.4h4M13 11l4.6 5M17.6 11L13 16','#fff',1.4),
 iceal:s=>`<path d="M3 13.6h5l1.6 2.6h4.8l1.6-2.6h5V18a2.4 2.4 0 0 1-2.4 2.4H5.4A2.4 2.4 0 0 1 3 18z" fill="${s.n[1]}"/>`+L('M12 3v8.6M8.4 8.4L12 12l3.6-3.6',s.add[1],2),
 cizgi:s=>L('M5 19L19 5',s.ln,1.8)+`<circle cx="5" cy="19" r="2.4" fill="${s.add[1]}"/><circle cx="19" cy="5" r="2.4" fill="${s.add[1]}"/>`,
 dikdortgen:s=>L('M4 6.4h16v11.2H4z',s.ln,1.8)+`<circle cx="4" cy="6.4" r="2.2" fill="${s.add[1]}"/><circle cx="20" cy="17.6" r="2.2" fill="${s.add[1]}"/>`,
 daire:s=>L('M12 4a8 8 0 1 1-.01 0',s.ln,1.8)+`<circle cx="12" cy="12" r="2.2" fill="${s.add[1]}"/>`,
 olcu:s=>L('M4 5v14M20 5v14M6 12h12M8.6 9.4L6 12l2.6 2.6M15.4 9.4L18 12l-2.6 2.6',s.mod[1],1.7),
};
export const U={geri:'M8 5L4 9l4 4M4 9h10a6 6 0 0 1 0 12h-3',ileri:'M16 5l4 4-4 4M20 9H10a6 6 0 0 0 0 12h3',kaydet:'M5 4h11l3 3v13H5zM8 4v5h7V4M8 20v-6h8v6',ara:'M10.5 4a6.5 6.5 0 1 1-.01 0M15.4 15.4L20 20',goz:'M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12zM12 9.2a2.8 2.8 0 1 1-.01 0',gozyok:'M4 4l16 16M9.6 5.8A9 9 0 0 1 12 5.5c6 0 9.5 6.5 9.5 6.5a16 16 0 0 1-3 3.7M6 7.6A16 16 0 0 0 2.5 12S6 18.5 12 18.5a9 9 0 0 0 3.6-.8',asagi:'M6 9l6 6 6-6',sag:'M9 6l6 6-6 6',yukari:'M6 15l6-6 6 6',arti:'M12 5v14M5 12h14',carpi:'M6 6l12 12M18 6L6 18',tamam:'M4.5 12.5l5 5 10-11',gunes:'M12 8a4 4 0 1 1-.01 0M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M18.7 5.3l-1.4 1.4M6.7 17.3l-1.4 1.4',ay:'M19.5 14.5A8 8 0 0 1 9.5 4.5a8 8 0 1 0 10 10z',menu:'M4 7h16M4 12h16M4 17h16',izgara:'M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z',klasor:'M3 6h6l2 2.5h10V19H3z',ev:'M4 11l8-7 8 7v9h-5v-6H9v6H4z',ayar:'M4 7h9M17 7h3M15 5v4M4 17h3M11 17h9M9 15v4',ipucu:'M9 18h6M10 21h4M12 3a6 6 0 0 0-3.6 10.8c.6.5.9 1.2.9 2.2h5.4c0-1 .3-1.700.9-2.200A6 6 0 0 0 12 3z',basa:'M18 6l-8 6 8 6zM6 6v12',sona:'M6 6l8 6-8 6zM18 6v12',oynat:'M7 5l12 7-12 7z',sigdir:'M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5',orbit:'M12 5a7 7 0 1 1-.01 0M3 12c0 2 4 3.600 9 3.600s9-1.600 9-3.600',pan:'M12 3v18M3 12h18M9.500 5.500L12 3l2.500 2.500M9.500 18.500L12 21l2.500-2.500M5.500 9.500L3 12l2.500 2.500M18.500 9.500L21 12l-2.500 2.500',tek:'M4 19h16M12 16V5M8 9l4-4 4 4',cift:'M4 12h16M12 9V3M9 6l3-3 3 3M12 15v6M9 18l3 3 3-3',simetrik:'M4 12h16M12 9.500V3M12 14.500V21M8.500 5h7M8.500 19h7',nokta:'M5 12h.01M12 12h.01M19 12h.01',imlec:'M5 3l14 8-6 1.600L10 19z'};
export const icon=(n,sz,mode,col)=>{const b=`<svg width="${sz}" height="${sz}" viewBox="0 0 24 24" aria-hidden="true" style="display: block; flex: none">`;return T[n]?b+T[n](SEM[mode])+'</svg>':b+L(U[n]??(()=>{throw Error('ikon yok '+n)})(),col??'currentColor',n==='nokta'?2.6:1.7)+'</svg>'};
export const toolNames=Object.keys(T);
