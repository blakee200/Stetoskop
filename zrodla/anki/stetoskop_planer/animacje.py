"""Animacje ataków w oknie gry: mała scena na <canvas>, rysowana w dużych pikselach. Sam obraz, niczego nie zmienia w stanie gry.

Dane sceny leżą w atrybucie data-bitwa (robi je widok_gry._bitwa): dr = bohaterowie {i: obrazek, zy: żywioł, um: rodzaj umiejętności, f: forma, n: nazwa ataku, d: obrażenia},
wr = przeciwnik {i, b: bok w pikselach sceny}, re = reakcje {"zywiol zywiol": nazwa}, be = obrazki przyzwanych bestii według żywiołu.
Każdy rodzaj umiejętności ma własny ruch, żywioł daje barwę i trafienie, a forma rozmach.
"""

JS = r"""
var ZY={ogien:['#fff0a0','#ff8a2e','#c8321e'],mroz:['#ffffff','#8fe4ff','#3c7ad0'],grom:['#ffffff','#ffe34d','#9a6cff'],wicher:['#f4fff0','#8ff0c0','#2f9a7a'],blask:['#ffffff','#ffe68a','#e0a030'],mrok:['#ecd0ff','#9a5cf0','#3a1a68']};
var bitwaNr=0;
function Bitwa(c,d){
var t=this;t.c=c;t.d=d;var b=Math.max(1,Math.min(Math.floor(c.clientHeight/88),c.clientWidth/150));t.W=Math.round(c.clientWidth/b);t.H=Math.round(c.clientHeight/b);c.width=t.W;c.height=t.H;
t.g=c.getContext('2d');t.g.imageSmoothingEnabled=false;t.cz=0;t.ost=0;t.sp=[];t.za=[];t.tw=[];t.ry=[];t.nap=[];t.trz=0;t.bl=0;t.znak=null;
var ile=d.dr.length,zi=t.H-11;
t.he=d.dr.map(function(h,i){return{d:h,bx:ile==1?Math.round(t.W*(d.jeden?.3:.2)):19+(ile-1-i)*(ile>3?20:25),by:zi-(i%2)*9+4,x:0,y:0,al:1,fa:i*1.7,im:t.obr(h.i)}});
t.he.forEach(function(h){h.x=h.bx;h.y=h.by});
t.wr={bx:d.jeden?Math.round(t.W*.7):t.W-8-d.wr.b/2,by:zi+3,x:0,y:0,b:d.wr.b,im:t.obr(d.wr.i),bi:0,al:1,fa:0};t.wr.x=t.wr.bx;t.wr.y=t.wr.by;
t.be={};for(var k in d.be||{})t.be[k]=t.obr(d.be[k]);}
Bitwa.prototype={
obr:function(a){var o={im:new Image(),kol:{}};o.im.src=a;return o},
barwa:function(o,k){if(o.kol[k])return o.kol[k];if(!o.im.complete||!o.im.width)return o.im;var c=document.createElement('canvas');c.width=o.im.width;c.height=o.im.height;var g=c.getContext('2d');g.drawImage(o.im,0,0);g.globalCompositeOperation='source-atop';g.fillStyle=k;g.fillRect(0,0,c.width,c.height);return o.kol[k]=c},
p:function(x,y,k,w,h){this.g.fillStyle=k;this.g.fillRect(Math.round(x),Math.round(y),w||1,h||1)},
po:function(ms,f){this.za.push([this.cz+ms,f])},
ruch:function(ms,f,ko){this.tw.push({od:this.cz,ms:ms,f:f,ko:ko})},
rys:function(ms,f){this.ry.push({od:this.cz,ms:ms,f:f})},
sypnij:function(n,x,y,k,o){o=o||{};for(var i=0;i<n;i++){var a=o.a==null?Math.random()*6.283:o.a+(Math.random()-.5)*(o.ro||1),v=(o.v||40)*(.4+Math.random()*.8);
this.sp.push({x:x+(Math.random()-.5)*(o.s||2),y:y+(Math.random()-.5)*(o.sy||o.s||2),vx:Math.cos(a)*v,vy:Math.sin(a)*v,g:o.g||0,t:0,z:(o.z||500)*(.6+Math.random()*.7),k:k[Math.floor(Math.random()*k.length)],w:Math.random()<.35?2:1})}},
linia:function(x0,y0,x1,y1,k,w){var n=Math.max(1,Math.ceil(Math.max(Math.abs(x1-x0),Math.abs(y1-y0))));for(var i=0;i<=n;i++)this.p(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n,k,w,w)},
luk:function(x,y,r,a0,a1,k,w,sp){var n=Math.ceil(Math.abs(a1-a0)*r)+1;for(var i=0;i<=n;i++){var a=a0+(a1-a0)*i/n;this.p(x+Math.cos(a)*r,y+Math.sin(a)*r*(sp||1),k,w,w)}},
piorun:function(x0,y0,x1,y1,k){var x=x0,y=y0,n=6;for(var i=1;i<=n;i++){var a=x0+(x1-x0)*i/n+(i<n?(Math.random()-.5)*14:0),b=y0+(y1-y0)*i/n;this.linia(x,y,a,b,k[1],2);this.linia(x,y,a,b,k[0]);x=a;y=b}},
ciecie:function(x,y,r,a,k,odw){this.rys(260,function(q,t){var s=a+(odw?-1:1)*(q*2.6-1.3);for(var j=0;j<4;j++)t.luk(x,y,r-j,s-(odw?-1:1)*(1.3-j*.25)*(1-q*.6),s,j==1?k[0]:j==3?k[2]:k[1],j==1?2:1)})},
trafienie:function(zy,m,x,y,ob){var t=this,w=t.wr,k=ZY[zy];x=x==null?w.x:x;y=y==null?w.y-w.b*.45:y;w.bi=m?80:40;t.trz=Math.max(t.trz,1+m);
t.ruch(180,function(q){w.ox=Math.sin(q*3.14)*(2+2*m)});
if(zy=='ogien'){t.sypnij(12+9*m,x,y+5,k,{a:-1.57,ro:1.6,v:45+12*m,s:12,z:600});t.rys(420,function(q,t){for(var i=-2-m;i<=2+m;i++){var h=(13+5*m)*(1-Math.abs(i)/(4+m))*Math.sin(q*3.14)*(0.8+Math.random()*.4);t.p(x+i*4-1,w.y-h,k[2],3,h);t.p(x+i*4,w.y-h*.75,k[1],2,h*.75);t.p(x+i*4,w.y-h*.35,k[0],1,h*.35)}})}
else if(zy=='mroz'){t.sypnij(9+6*m,x,y,k,{v:55,g:90,z:500});t.rys(620,function(q,t){var s=Math.min(1,q*5)*(q>.8?(1-q)*5:1);for(var i=-2-m;i<=2+m;i++){var h=(8+((i*7+21)%9)+4*m)*s;for(var j=0;j<h;j++)t.p(x+i*5+j*i*.12-1,w.y-j,j>h-3?k[0]:k[1],j<h*.6?3:1);t.p(x+i*5+1,w.y-h*.5,k[2],1,h*.5)}})}
else if(zy=='grom'){t.sypnij(8+6*m,x,y,k,{v:75,z:300});for(var b=0;b<=m;b++)t.po(b*90,function(){t.rys(170,function(q,t){if(Math.random()<.8)t.piorun(x+(Math.random()-.5)*26,0,x+(Math.random()-.5)*8,w.y-4,k)});t.bl=Math.max(t.bl,.14)})}
else if(zy=='wicher'){t.sypnij(8+6*m,x,y,k,{v:60,z:500});t.rys(480,function(q,t){for(var i=0;i<4+m*2;i++){var h=i/(3+m*2),r=(4+h*(13+4*m))*(1-q*.3),a=q*16+i*1.1;t.luk(x,w.y-3-h*(w.b*.8),r,a,a+2.2,i%2?k[1]:k[0],1,.35)}})}
else if(zy=='blask'){t.sypnij(8+6*m,x,y,k,{v:40,z:600});t.rys(430,function(q,t){var r=(8+7*m)*Math.min(1,q*3),n=8+4*m;for(var i=0;i<n;i++){var a=i*6.283/n+q,e=i%2?1:.6;t.linia(x+Math.cos(a)*r*.4,y+Math.sin(a)*r*.4,x+Math.cos(a)*r*(1+q)*e,y+Math.sin(a)*r*(1+q)*e,i%2?k[0]:k[1])}})}
else{t.rys(460,function(q,t){var n=14+8*m,r=(16+5*m)*(q<.5?1-q*1.7:.15+(q-.5)*2.4);for(var i=0;i<n;i++){var a=i*6.283/n+q*7;t.p(x+Math.cos(a)*r,y+Math.sin(a)*r,i%3?k[1]:k[0],2,2)}if(q<.55)for(var j=6+2*m;j>0;j--)t.luk(x,y,j*(1-q),0,6.283,j>4?k[1]:'#0c0616',2)});t.po(230,function(){t.sypnij(8+6*m,x,y,k,{v:70,z:450})})}
if(ob)t.napis(ob,x+(Math.random()-.5)*10,y-12,k[1],ob.length<5&&m>1?2:1)},
napis:function(s,x,y,k,duzy,ms){this.nap.push({s:s,x:x,y:y,k:k,t:0,z:ms||950,d:duzy||1})},
idz:function(h,x,y,ms,ko){var a=h.x,b=h.y;this.ruch(ms,function(q){q=q*q*(3-2*q);h.x=a+(x-a)*q;h.y=b+(y-b)*q},ko)},
wroc:function(h){this.idz(h,h.bx,h.by,260)},
// ------------ ruchy: każdy zwraca, ile trwa do powrotu
atak:function(nr){
var t=this,h=t.he[nr],d=h.d,k=ZY[d.zy],f=d.f,w=t.wr,ly=w.y-w.b*.45,przed=w.x-w.b/2-9,u=d.um,ob=d.d?String(d.d):'';
t.akt=nr;if(u=='kopia'){t.rys(420,function(q,t){for(var i=0;i<3+f*2;i++){var a=i*6.283/(3+f*2)+q*3,x=h.x+Math.cos(a)*17,y=h.y-16+Math.sin(a)*13;t.linia(x,y-5,x+3,y,k[0]);t.linia(x+3,y,x,y+5,k[1]);t.linia(x,y+5,x-3,y,k[1]);t.linia(x-3,y,x,y-5,k[0])}});var in_=t.poprz||'cios';t.po(420,function(){t.cios(h,k,f,in_=='cios'?'seria':'cios',ob)});return 1500}
t.poprz=u;
t.sypnij(8+5*f,h.x,h.y-2,k,{a:-1.57,ro:1,v:35,s:16,sy:3,z:450});
if(u=='cios'||u=='seria')return t.cios(h,k,f,u,ob);
if(u=='dobicie'){t.sypnij(16,h.x,h.y-14,['#5a5670','#8d8aa8','#3a3650'],{v:30,z:400});h.al=0;t.po(330,function(){h.x=w.x+w.b/2+3;h.y=w.y;h.al=1;h.lus=true;t.sypnij(8,h.x,h.y-14,['#5a5670','#3a3650'],{v:25,z:300})});
t.po(480,function(){for(var i=0;i<=f+1;i++)t.po(i*80,function(i){return function(){t.ciecie(w.x,ly,13+4*f,i%2?2.4:.8,k,i%2)}}(i))});t.po(620+80*f,function(){t.trafienie(d.zy,f,null,null,ob)});t.po(1000,function(){h.lus=false;h.x=h.bx;h.y=h.by;t.sypnij(8,h.x,h.y-14,['#5a5670','#3a3650'],{v:25,z:300})});return 1300}
if(u=='trucizna'){t.ruch(150,function(q){h.ox=q*4});t.po(160,function(){t.rys(900,function(q,t){var n=10+12*f;for(var i=0;i<n;i++){var pr=Math.max(0,Math.min(1,q*2-i/n*.6)),a=i*2.4+q*9,r=(w.b*.55)*(1-q*.35),cx=h.x+10+(w.x-h.x-10)*pr,cy=h.y-16+(ly-h.y+16)*pr-Math.sin(pr*3.14)*16;t.p(cx+Math.cos(a)*r*pr,cy+Math.sin(a)*r*.6*pr,i%3?'#e0405c':k[0],2,i%2?1:2)}})});
t.po(560,function(){t.trafienie(d.zy,0)});t.po(980,function(){for(var i=0;i<2+f;i++)t.ciecie(w.x+(i-1)*5,ly,12+3*f,i*1.3,['#ffffff','#ff8ab0','#8c1838'],i%2);t.trafienie(d.zy,f,null,null,ob);h.ox=0});return 1500}
if(u=='klony'){var n=2+2*f,im=t.barwa(h.im,k[2]);for(var i=0;i<n;i++)(function(i){var x0=h.x-4-(i%3)*9,y0=h.y-((i*11)%19);t.po(i*55,function(){t.sypnij(5,x0,y0-12,k,{v:25,z:250});
t.rys(900-i*20,function(q,t){var s=i/n*.35+.2,p=q<s?0:Math.min(1,(q-s)/.22),x=x0+(w.x-14-x0+(i%3)*9)*p,y=y0+(w.y-(i*9)%Math.max(8,w.b*.6)-y0)*p-Math.sin(p*3.14)*(12+(i*7)%16);if(q<.85){t.g.globalAlpha=.88;t.g.drawImage(h.im.im,Math.round(x-16),Math.round(y-32));t.g.globalAlpha=.16;t.g.drawImage(im,Math.round(x-16),Math.round(y-32));t.g.globalAlpha=1}})});
t.po(i*55+430+i/n*300,function(){t.trafienie(d.zy,0);t.ciecie(w.x+(i%3-1)*6,ly+(i%2)*6,9,i*1.9,k,i%2)})})(i);t.po(1000,function(){t.trafienie(d.zy,f,null,null,ob)});return 1600}
if(u=='przyzwij'){var b=t.be[d.zy],s=2+f*.5;t.rys(500,function(q,t){t.luk(h.x,h.y-1,8+8*q,0,6.283,k[1],1,.35);t.luk(h.x,h.y-1,5+12*q,0,6.283,k[0],1,.35)});
t.rys(1350,function(q,t){var p=q<.35?0:(q-.35)/.65,x=-10+(w.x+20)*p*p*1.05+20,y=t.H*.42-Math.sin(p*3.14)*12+Math.sin(q*12)*2;t.g.globalAlpha=Math.min(.85,q*4)*(q>.85?(1-q)*6.6:1);var z=32*s;t.g.drawImage(b.im,Math.round(x-z/2),Math.round(y-z*.3),z,z);t.g.globalAlpha=1;if(Math.random()<.6)t.sypnij(2,x-z*.3,y+8,k,{v:20,z:500,s:14})});
t.po(1080,function(){t.trafienie(d.zy,f,null,null,ob);t.trz=4+f});return 1700}
if(u=='skok'){t.sypnij(10,h.x,h.y,['#c8c4d8','#8d8aa8'],{a:-1.57,ro:2.4,v:40,z:350});t.ruch(260,function(q){h.y=h.by-q*q*(t.H+40)});t.rys(820,function(q,t){var r=3+10*q;for(var i=-r;i<=r;i+=1)t.p(w.x+i,w.y+1,'rgba(10,6,24,.55)',1,2)});
t.po(820,function(){h.x=w.x-4;t.ruch(130,function(q){h.y=-20+(w.y+14)*q-6;for(var i=0;i<2+f;i++)t.p(h.x-4+i*4,0,k[i%2],1,h.y-26)},function(){t.trafienie(d.zy,f,null,null,ob);t.trafienie(d.zy,Math.min(1,f),w.x-9);t.trz=6+f;t.bl=.2;t.rys(300,function(q,t){t.luk(w.x,w.y,6+34*q,3.14,6.283,k[0],2,.3);t.luk(w.x,w.y,3+28*q,3.14,6.283,k[1],1,.3)})})});t.po(1250,function(){t.wroc(h)});return 1650}
if(u=='brama'){for(var i=0;i<=f+1;i++)(function(i){t.po(i*110,function(){t.rys(520-i*40,function(q,t){var x=h.x-9-i*3,y=h.y-34-i*4,a=Math.min(1,q*4);t.p(x,h.y-(h.y-y)*a,k[i%2],2,(h.y-y)*a);t.p(h.x+8+i*3,h.y-(h.y-y)*a,k[i%2],2,(h.y-y)*a);if(a==1)t.p(x-2,y,k[0],22+i*6,2)});t.sypnij(8,h.x,h.y-10,k,{a:-1.57,ro:1,v:60,s:12,z:450})})})(i);
t.po(560+f*60,function(){t.idz(h,przed,w.y,110,function(){for(var i=0;i<4+3*f;i++)t.po(i*55,function(){t.trafienie(d.zy,0,w.x+(Math.random()-.5)*w.b*.5,ly+(Math.random()-.5)*w.b*.5);h.ox=(h.ox?0:4)});t.po(60+55*(4+3*f),function(){h.ox=0;t.trafienie(d.zy,f,null,null,ob);t.wroc(h)})})});return 1700}
if(u=='zryw'){t.rys(420,function(q,t){for(var i=0;i<3;i++)t.luk(h.x,h.y-14,6+18*q+i*2,0,6.283,i%2?k[0]:k[1],1,1)});t.trz=2;h.ol=k[1];t.po(400,function(){t.idz(h,przed+3,w.y,100,function(){for(var i=0;i<2+f;i++)(function(i){t.po(i*130,function(){t.rys(240,function(q,t){for(var j=-1;j<=1;j++){var s=i%2?-1:1,l=Math.min(1,q*2.2)*(w.b*.8);t.linia(w.x-s*w.b*.35+j*5,ly-w.b*.4,w.x-s*w.b*.35+j*5+s*l*.8,ly-w.b*.4+l,j?k[1]:k[0],q<.6?2:1)}});t.trafienie(d.zy,0)})})(i);t.po(140*(2+f),function(){t.trafienie(d.zy,f,null,null,ob);h.ol=null;t.wroc(h)})})});return 1550}
if(u=='oslab'){if(d.zy=='ogien'){for(var i=0;i<=f;i++)(function(i){t.po(i*140,function(){t.rys(430,function(q,t){var x=h.x+8+(w.x-h.x-8)*q,y=h.y-20+(ly-h.y+20)*q-Math.sin(q*3.14)*(26+i*6);t.p(x-2,y-2,'#2a2230',5,5);t.p(x-1,y-1,'#8d8aa8',1,1);t.p(x+2,y-4,Math.random()<.5?k[0]:k[1],2,2)});t.po(430,function(){t.sypnij(22,w.x,ly,['#fff0a0','#ff8a2e','#7cc050','#4a4458'],{v:75,z:600,g:30});t.trafienie('ogien',f);t.trz=4+f})})})(i);t.po(620+140*f,function(){t.napis(ob,w.x,ly-12,k[1])});return 1500+140*f}
t.rys(950,function(q,t){var o=Math.min(1,q*5)*(q>.85?(1-q)*6.6:1),x=w.x,y=Math.max(14,w.y-w.b-4),r=11+4*f;for(var i=-r;i<=r;i++){var h2=Math.sqrt(1-i*i/(r*r))*6.5*o;t.p(x+i,y-h2,k[0],1,h2*2);t.p(x+i,y-h2-1,k[2]);t.p(x+i,y+h2,k[2])}for(var c=-6;c<=6;c++){var z=Math.sqrt(37-c*c)*o*.95;t.p(x+c,y-z,Math.abs(c)>4?'#7c0c24':'#e02848',1,z*2)}t.p(x-1,y-5*o,'#14060e',2,10*o);t.p(x-4,y-4*o,'#ffffff',2,2);for(var j=0;j<=f;j++)t.p(x+(j-f/2)*8,y+7+((q*60+j*9)%22),'#e02848',2,4)});t.po(480,function(){t.trafienie(d.zy,f,null,null,ob)});return 1350}
if(u=='spowolnij'){if(d.zy=='mroz'){t.rys(1000,function(q,t){for(var i=0;i<16+12*f;i++){var x=(i*37+q*150)%(t.W*.75)+t.W*.25,y=(i*23+q*190)%t.H;t.p(x,y,i%2?'#ffffff':'#bfeaff',i%5?1:2,i%5?1:2)}})}else t.rys(1000,function(q,t){var n=4+3*f,a=Math.min(1,q*3)*(q>.85?(1-q)*6.6:1);for(var i=0;i<n;i++){var x=w.x+(i-(n-1)/2)*(w.b/n+1);for(var j=0;j<w.b*.75*a;j++)t.p(x+Math.sin(j*.35+i+q*4)*3,w.y-j,j%5?'#1a0c30':k[1],2)}});
w.ol=k[1];t.po(420,function(){t.trafienie(d.zy,f,null,null,ob)});t.po(1000,function(){w.ol=null});return 1400}
if(u=='przelam'){t.idz(h,przed-2,w.y,170,function(){t.ruch(200,function(q){h.oy=-14*Math.sin(q*3.14)},function(){t.bl=.24;t.trz=6+f;t.rys(360,function(q,t){var s=4+3*f;t.p(w.x-s*(1-q)/2-1,0,'#0c0616',s*(1-q)+2,w.y);t.p(w.x-s*(1-q)*.2,0,k[0],Math.max(1,s*(1-q)*.4),w.y);t.p(0,w.y+1,k[2],t.W,1)});t.trafienie(d.zy,f,null,null,ob);t.sypnij(14+8*f,w.x,ly,['#8fe4ff','#ffd84a','#ffffff'],{v:90,z:600,g:60});t.po(260,function(){t.wroc(h)})})});return 1300}
var wsp=function(kol,zn){t.he.forEach(function(x,i){t.po(i*70,function(){t.sypnij(7+4*f,x.x,x.y-4,kol,{a:-1.57,ro:.7,v:34,s:14,z:700});if(zn)zn(x,i)})})};
if(u=='wzmocnij'){t.ruch(200,function(q){h.oy=-7*Math.sin(q*3.14)},function(){t.trz=3;t.sypnij(16,h.x+10,h.y-2,k,{a:-1.57,ro:2.2,v:60,g:100,z:450});wsp(k,function(x){x.ol=k[1];t.rys(700,function(q,t){var y=x.y-40-q*4;t.p(x.x-2,y,k[0],5,1);t.p(x.x,y-2,k[1],1,6);t.p(x.x-2,y+3,k[1],1,1);t.p(x.x+2,y+3,k[1],1,1)});t.po(750,function(){x.ol=null})})});t.po(700,function(){t.trafienie(d.zy,f,null,null,ob)});return 1400}
if(u=='przyspiesz'){t.rys(900,function(q,t){var x=w.x*.5,y=t.H*.42,r=17+5*f,o=Math.min(1,q*5);t.luk(x,y,r*o,0,6.283,k[1],2);t.luk(x,y,(r-3)*o,0,6.283,k[2]);for(var i=0;i<12;i++)t.p(x+Math.cos(i*.5236)*(r-5)*o,y+Math.sin(i*.5236)*(r-5)*o,k[0],2,2);t.linia(x,y,x+Math.cos(-q*22)*r*.7,y+Math.sin(-q*22)*r*.7,k[0],2);t.linia(x,y,x+Math.cos(-q*4)*r*.45,y+Math.sin(-q*4)*r*.45,k[1],2)});t.po(250,function(){wsp(k,function(x){t.ruch(260,function(q){x.ox=Math.sin(q*9)*3})})});t.po(720,function(){t.trafienie(d.zy,f,null,null,ob)});return 1400}
if(u=='lecz'){var kol=d.zy=='wicher'?['#d8ffb0','#7fe07a','#f0a8c0']:['#ffffff','#ffe68a','#f0c040'];t.rys(900,function(q,t){var x=t.he.reduce(function(a,b){return a+b.bx},0)/t.he.length,y=t.H-10,hh=(26+10*f)*Math.min(1,q*2.5);t.p(x-1,y-hh,kol[2],2,hh);for(var i=0;i<26+20*f;i++){var a=i*2.4,r=(i%13)*(1+.3*f)*Math.min(1,q*2);t.p(x+Math.cos(a)*r*1.5,y-hh-4+Math.sin(a)*r*.6,kol[i%2],2,1)}t.luk(x,y+2,20+10*f,0,6.283,kol[1],1,.25)});wsp(kol);t.po(350,function(){t.napis('+'+(4+4*f),h.x,h.y-36,'#8ff08a')});t.po(780,function(){t.trafienie(d.zy,Math.min(1,f),null,null,ob)});return 1400}
if(u=='tarcza'){t.rys(950,function(q,t){var l=t.he[t.he.length-1].bx,p=t.he[0].bx,x=(l+p)/2,y=t.H-7,rx=((p-l)/2+22)*Math.min(1,q*4),sp=Math.max(.75,42/rx);if(q>.85&&q*40%2<1)return;t.g.globalAlpha=.16;for(var c=-rx;c<=rx;c++){var h=Math.sqrt(rx*rx-c*c)*sp;t.p(x+c,y-h,k[1],1,h)}t.g.globalAlpha=1;for(var i=0;i<=f;i++)t.luk(x,y,rx+i*3,-3.14,0,i%2?k[0]:k[1],i?1:2,sp);for(var j=0;j<7+3*f;j++){var a=-3.14*((j/(7+3*f)+q*.4)%1);t.p(x+Math.cos(a)*rx-1,y+Math.sin(a)*rx*sp-1,k[0],3,3)}t.luk(x,y,rx,0,3.14,k[2],1,.12)});t.po(430,function(){t.sypnij(8,t.he[0].bx+26,t.H-30,k,{v:40,z:300})});t.po(700,function(){t.trafienie(d.zy,f,null,null,ob)});return 1400}
return t.cios(h,k,f,'cios',ob)},
cios:function(h,k,f,u,ob){var t=this,w=t.wr,d=h.d,ly=w.y-w.b*.45;
if(u=='seria'){var n=3+3*f;t.ruch(200,function(q){h.oy=-3*Math.sin(q*3.14)});for(var i=0;i<n;i++)(function(i){var kk=d.zy=='ogien'&&d.um=='seria'?[ZY.ogien,ZY.mroz,ZY.grom][i%3]:k,a=(i%3-1)*16-6*(i%2);t.po(120+i*75,function(){t.rys(330,function(q,t){for(var j=0;j<5;j++){var p=Math.max(0,q-j*.05),x=h.x+8+(w.x-h.x-8)*p,y=h.y-18+(ly-h.y+18)*p-Math.sin(p*3.14)*a;t.p(x,y,j?j<3?kk[1]:kk[2]:kk[0],j<2?3:2,j<2?2:1)}});t.po(330,function(){t.trafienie(kk==k?d.zy:['ogien','mroz','grom'][i%3],0,w.x+(Math.random()-.5)*w.b*.4,ly+(Math.random()-.5)*w.b*.4)})})})(i);t.po(480+n*75,function(){t.trafienie(d.zy,f,null,null,ob)});return 1050+n*75}
t.idz(h,w.x-w.b/2-9,w.y,150,function(){for(var i=0;i<=f;i++)(function(i){t.po(i*130,function(){t.ciecie(w.x-4,ly,w.b*.45+6+4*f,i%2?2.6:.3,k,i%2);t.trafienie(d.zy,i==f?f:0,null,null,i==f?ob:'');if(f>1&&i==f){t.bl=.2;t.rys(500,function(q,t){t.g.globalAlpha=1-q;t.luk(w.x,ly,w.b*.62+q*8,-2.2,1.4,k[0],3);t.luk(w.x+3,ly,w.b*.62+q*8-3,-2.0,1.2,k[1],2);t.g.globalAlpha=1})}})})(i);t.po(200+130*f,function(){t.wroc(h)})});return 1100+130*f},
// ------------ pętla
kolej:function(){var t=this,nr=t.d.jeden!=null?0:bitwaNr++%t.he.length,d=t.he[nr].d,ms;t.pod=d.n;t.podk=ZY[d.zy][1];t.podt=t.cz;ms=t.atak(nr);
var z=t.znak;if(z&&z!=d.zy&&t.d.re){var r=t.d.re[z+' '+d.zy]||t.d.re[d.zy+' '+z];if(r)t.po(ms-420,function(){t.napis(r,t.wr.x,Math.max(16,t.wr.y-t.wr.b-2),ZY[d.zy][0],1,1300);t.trafienie(z,1);t.trafienie(d.zy,1)});t.znak=null}else t.znak=d.zy;
t.po(ms+(t.d.jeden!=null?900:650),function(){t.kolej()})},
krok:function(dt){var t=this;t.cz+=dt;t.trz=Math.max(0,t.trz-dt/45);t.bl=Math.max(0,t.bl-dt/500);t.wr.bi-=dt;
var z=t.za.filter(function(x){return x[0]<=t.cz});t.za=t.za.filter(function(x){return x[0]>t.cz});z.forEach(function(x){x[1]()});
var tw=t.tw;t.tw=[];tw=tw.filter(function(x){var q=Math.min(1,(t.cz-x.od)/x.ms);x.f(q);if(q==1&&x.ko)x.ko();return q<1});t.tw=tw.concat(t.tw);
t.sp=t.sp.filter(function(p){p.t+=dt;p.x+=p.vx*dt/1000;p.y+=p.vy*dt/1000;p.vy+=p.g*dt/1000;return p.t<p.z});
t.nap=t.nap.filter(function(n){n.t+=dt;return n.t<n.z})},
aktor:function(a,sz,bob){var t=this,g=t.g,y=Math.round(a.y+(a.oy||0)-sz+(bob?Math.round(Math.sin(t.cz/330+a.fa)*.8):0)),x=Math.round(a.x+(a.ox||0)-sz/2);if(!a.al)return;
g.fillStyle='rgba(10,6,24,.35)';if(a.y<=a.by+30&&a.y>a.by-20)g.fillRect(Math.round(a.x-sz*.32),Math.round(a.by)-1,Math.round(sz*.64),2);
if(a.ol){var o=t.barwa(a.im,a.ol);[[1,0],[-1,0],[0,1],[0,-1]].forEach(function(q){g.drawImage(o,x+q[0],y+q[1],sz,sz)})}
var im=a.bi>0?t.barwa(a.im,'#ffffff'):a.im.im;if(a.lus){g.save();g.translate(x+sz,y);g.scale(-1,1);g.drawImage(im,0,0,sz,sz);g.restore()}else g.drawImage(im,x,y,sz,sz)},
obraz:function(){var t=this,g=t.g;g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,t.W,t.H);if(t.trz>.2)g.translate(Math.round((Math.random()-.5)*t.trz),Math.round((Math.random()-.5)*t.trz*.6));
t.aktor(t.wr,t.wr.b,true);t.he.slice().sort(function(a,b){return a.y-b.y}).forEach(function(h){t.aktor(h,32,true)});
t.ry=t.ry.filter(function(r){var q=(t.cz-r.od)/r.ms;if(q>=1)return false;r.f(Math.max(0,q),t);return true});g.globalAlpha=1;
t.sp.forEach(function(p){t.p(p.x,p.y,p.k,p.w,p.w)});
if(t.bl>0){g.fillStyle='rgba(255,255,255,'+t.bl+')';g.fillRect(-9,-9,t.W+18,t.H+18)}
t.nap.forEach(function(n){g.font=(n.d>1?18:12)+"px 'Jersey 15'";g.textAlign='center';var x=Math.max(18,Math.min(t.W-18,Math.round(n.x)));var m=g.measureText(n.s).width/2+2;x=Math.max(m,Math.min(t.W-m,x));var y=Math.round(n.y-Math.min(1,n.t/250)*7);g.fillStyle='#120c1e';[[1,0],[-1,0],[0,1],[0,-1]].forEach(function(q){g.fillText(n.s,x+q[0],y+q[1])});g.fillStyle=n.k;g.fillText(n.s,x,y)})},
start:function(){var t=this,pod=t.c.parentNode.querySelector('.atk'),ruch=!matchMedia('(prefers-reduced-motion:reduce)').matches,img=[t.wr.im].concat(t.he.map(function(h){return h.im}));
if(!ruch){var f=function(){t.obraz()};img.forEach(function(o){o.im.complete?0:o.im.onload=f});f();setTimeout(f,60);return}
t.po(500,function(){t.kolej()});
function kl(ms){if(!t.c.isConnected)return;requestAnimationFrame(kl);if(ms-t.ost<30)return;var dt=Math.min(60,t.ost?ms-t.ost:16);t.ost=ms;t.krok(dt);t.obraz();if(pod&&pod.textContent!=(t.pod||'')){pod.textContent=t.pod||'';pod.style.color=t.podk}}
requestAnimationFrame(kl)}};
function bitwy(){document.querySelectorAll('canvas[data-bitwa]').forEach(function(c){if(!c.bitwa){c.bitwa=new Bitwa(c,JSON.parse(c.dataset.bitwa));c.bitwa.start()}})}
"""
