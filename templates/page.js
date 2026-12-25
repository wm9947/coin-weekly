const ZB=[['공포',0,10],['약세',10,30],['중립',30,70],['강세',70,90],['과열',90,100]];
const ZN={'방향 없음':'참고 지표'};
const F={zn:v=>ZN[v]||String(v),of100:v=>'100번 중 '+d3.format('.0f')(v)+'번',num:v=>num(v),won:v=>d3.format(',.0f')(v)+'원',sn:d3.format('+.1f'),p0:v=>d3.format('.0f')(v)+'%',text:v=>String(v),n0:d3.format('.0f'),int:d3.format(',d'),lvl:d3.format(',.2f'),sp:v=>d3.format('+.2f')(v)+'%',p1:v=>d3.format('.1f')(v)+'%',n1:d3.format('.1f')};
const ok=v=>v!==null&&v!==undefined&&v!=='';
const rowsOf=(id,m)=>{const g=dash.data(id);return {g,rows:g.status==='ok'?g.data.filter(r=>r.market===m):[]};};
function ready(el,g){if(g.status==='loading')return false;el.classList.remove('dash-skeleton');if(g.status!=='ok'){el.replaceChildren();const p=document.createElement('p');p.className='ms-err';p.textContent=g.status==='error'?'자료를 불러오지 못했습니다.':'—';el.append(p);return false;}return true;}
dash.draw('sv',el=>{const g=dash.data('summary');if(g.status==='loading')return;el.classList.remove('dash-skeleton');const r=g.status==='ok'&&g.data.find(r=>r.market===el.dataset.m),v=r?r[el.dataset.f]:null;el.textContent=ok(v)?F[el.dataset.fmt](v):'—';});
function bands(svg,x,y0,y1,labelY){
  svg.append('g').selectAll('line').data([0,10,30,70,90,100]).join('line').attr('x1',d=>x(d)).attr('x2',d=>x(d)).attr('y1',y0).attr('y2',y1).style('stroke','var(--cds-chart-grid)');
  if(labelY!=null)svg.append('g').selectAll('text').data(ZB).join('text').attr('x',d=>x((d[1]+d[2])/2)).attr('y',labelY).attr('text-anchor','middle').text(d=>d[0]);
}
dash.draw('gauge',el=>{const {g,rows}=rowsOf('summary',el.dataset.m);if(!ready(el,g))return;const r=rows[0];if(!r){el.textContent='—';return;}
  const W=Math.max(220,el.clientWidth),H=58,x=d3.scaleLinear([0,100],[8,W-8]);
  const svg=d3.create('svg').attr('viewBox',`0 0 ${W} ${H}`).attr('role','img').attr('aria-label',`점수 ${F.n1(r.comp_pct)}, ${r.zone} 구간`);
  bands(svg,x,18,34,50);svg.append('line').attr('x1',x(0)).attr('x2',x(100)).attr('y1',26).attr('y2',26).style('stroke','var(--cds-chart-axis)');
  svg.append('circle').attr('cx',x(r.comp_pct)).attr('cy',26).attr('r',7).style('fill',dash.colors[0]).style('stroke','var(--color-panel)').style('stroke-width',2);
  svg.append('text').attr('class','ms-k').attr('x',Math.min(W-14,Math.max(14,x(r.comp_pct)))).attr('y',11).attr('text-anchor','middle').text(F.n1(r.comp_pct));
  el.replaceChildren(svg.node());});
const valText=r=>!ok(r.value)?'—':(r.signed==='Y'?d3.format('+,.2f'):d3.format(',.2f'))(r.value)+r.unit;
function tipBox(el){const t=document.createElement('div');t.className='ms-tip';t.hidden=true;el.append(t);
  return {show(lines,px,py){t.replaceChildren();lines.forEach(([a,b],i)=>{const d=document.createElement('div');if(i===0){const s=document.createElement('b');s.textContent=a;d.append(s);}else{const s=document.createElement('span');s.textContent=a+' ';d.append(s,document.createTextNode(b));}t.append(d);});t.hidden=false;const w=t.offsetWidth,h=t.offsetHeight,W=el.clientWidth;t.style.left=Math.max(0,Math.min(W-w,px+12))+'px';t.style.top=Math.max(0,py-h-10)+'px';},hide(){t.hidden=true;}};}
dash.draw('strip',el=>{const {g,rows}=rowsOf('indicators',el.dataset.m);if(!ready(el,g))return;
  const R=rows.slice().sort((a,b)=>a.ord-b.ord),W=Math.max(260,el.clientWidth),x=d3.scaleLinear([0,100],[8,W-8]),RH=44,GH=30,TOP=22;let y=TOP;const pos=[];let grp=null;
  for(const r of R){if(r.grp!==grp){grp=r.grp;pos.push({h:r.grp_easy||r.grp,y});y+=GH;}pos.push({r,y});y+=RH;}
  const H=y+6,svg=d3.create('svg').attr('viewBox',`0 0 ${W} ${H}`).attr('role','img').attr('aria-label','지표별 백분위 위치. 왼쪽이 공포, 오른쪽이 과열');
  bands(svg,x,TOP-4,H-4,12);
  for(const p of pos){if(p.h){svg.append('text').attr('x',x(0)).attr('y',p.y+20).style('font-weight','var(--cds-font-weight-medium)').text(p.h);continue;}
    const r=p.r,s=ok(r.score)?r.score:r.pct,gg=svg.append('g');
    gg.append('text').attr('class','ms-k').attr('x',x(0)).attr('y',p.y+14).text(r.easy||r.name);
    gg.append('text').attr('class','ms-v').attr('x',x(100)).attr('y',p.y+14).attr('text-anchor','end').text(valText(r));
    gg.append('line').attr('x1',x(0)).attr('x2',x(100)).attr('y1',p.y+29).attr('y2',p.y+29).style('stroke','var(--cds-chart-axis)');
    gg.append('circle').attr('cx',x(s)).attr('cy',p.y+29).attr('r',6).style('fill',ok(r.score)?dash.colors[0]:'var(--color-panel)').style('stroke',ok(r.score)?'var(--color-panel)':'var(--cds-chart-muted)').style('stroke-width',2);
    gg.append('rect').attr('x',0).attr('y',p.y).attr('width',W).attr('height',RH).style('fill','transparent').datum(r);}
  const wrap=document.createElement('div');wrap.style.position='relative';wrap.append(svg.node());el.replaceChildren(wrap);const tip=tipBox(wrap);
  svg.selectAll('rect').on('pointermove',(ev,r)=>{const b=wrap.getBoundingClientRect();tip.show([[(r.easy||r.name)+' '+valText(r)],['설명',r.what||''],['백분위',F.n1(r.pct)+' · '+F.zn(r.zone)],['7일 전',valText({...r,value:r.prev})],['같은 위치',F.int(r.days)+'일 · 서로 다른 시기 '+r.episodes+'번'],['30일 뒤',F.sp(r.f30)+' · 상승 비율 '+F.p1(r.w30)],['90일 뒤',F.sp(r.f90)+' · 상승 비율 '+F.p1(r.w90)]],ev.clientX-b.left,ev.clientY-b.top);}).on('pointerleave',()=>tip.hide());});
function fillTable(tb,rows,cols,cls){tb.replaceChildren(...rows.map(r=>{const tr=document.createElement('tr');tr.dataset.key=r.id;if(cls&&cls(r))tr.className=cls(r);for(const [f,fmt,l] of cols){const td=document.createElement('td');if(l)td.className=l===2?'ms-what':'ms-l';td.textContent=typeof fmt==='function'?fmt(r):(ok(r[f])?F[fmt](r[f]):'—');tr.append(td);}return tr;}));}
dash.draw('indTable',el=>{const {g,rows}=rowsOf('indicators',el.dataset.m);if(g.status==='loading')return;
  fillTable(el,rows.slice().sort((a,b)=>a.ord-b.ord),[['easy','text',1],['what','text',2],['value',valText],['prev',r=>valText({...r,value:r.prev})],['pct','n1'],['zone','zn',1],['days','int'],['episodes','n0'],['f30','sp'],['w30','p1'],['f90','sp'],['w90','p1'],['p10_90','sp'],['p90_90','sp']]);});
dash.draw('zoneTable',el=>{const {g,rows}=rowsOf('zones',el.dataset.m);if(g.status==='loading')return;
  fillTable(el,rows,[['zone','zn',1],['lo',r=>r.lo+' ~ '+r.hi],['days','int'],['episodes','n0'],['f30','sp'],['w30','p1'],['f90','sp'],['w90','p1'],['p10_90','sp'],['p90_90','sp']],r=>r.current?'ms-now':'');});
dash.draw('anaTable',el=>{const {g,rows}=rowsOf('analogs',el.dataset.m);if(g.status==='loading')return;
  fillTable(el,rows.slice().sort((a,b)=>a.rank-b.rank),[['date','text',1],['level','num'],['dd365','sp'],['comp_pct','n1'],['f30','sp'],['f90','sp'],['f180','sp']]);});
dash.draw('hist',el=>{const {g,rows}=rowsOf('history',el.dataset.m);if(!ready(el,g))return;if(!rows.length){el.textContent='—';return;}
  const D=rows.map(r=>({...r,d:new Date(r.date+'T00:00:00Z')})).sort((a,b)=>a.d-b.d),W=Math.max(260,el.clientWidth),L=4,Rm=8,T1=40,H1=190,T2=T1+H1+62,H2=120,H=T2+H2+26;
  const x=d3.scaleUtc(d3.extent(D,d=>d.d),[L,W-Rm]),vals=D.flatMap(d=>[d.close,d.ma200]).filter(ok),y1=d3.scaleLinear(d3.extent(vals),[T1+H1,T1]).nice(4),y2=d3.scaleLinear([0,100],[T2+H2,T2]);
  const svg=d3.create('svg').attr('viewBox',`0 0 ${W} ${H}`).attr('role','img').attr('aria-label','최근 3년의 가격과 200일 이동평균, 종합 점수');
  const labs=[],grid=(yy,ticks,fmt)=>{const gq=svg.append('g');gq.selectAll('line').data(ticks).join('line').attr('x1',L).attr('x2',W-Rm).attr('y1',d=>yy(d)).attr('y2',d=>yy(d)).style('stroke','var(--cds-chart-grid)');labs.push([yy,ticks,fmt]);};
  grid(y1,y1.ticks(4),d3.format(','));grid(y2,[0,50,100],d=>d);
  svg.append('g').selectAll('line').data([10,90]).join('line').attr('x1',L).attr('x2',W-Rm).attr('y1',d=>y2(d)).attr('y2',d=>y2(d)).style('stroke','var(--cds-chart-reference)').style('stroke-dasharray','4 4');
  const tk=x.ticks(W<520?4:7),tf=d3.utcFormat('%Y.%m');svg.append('g').selectAll('text').data(tk).join('text').attr('x',d=>x(d)).attr('y',H-6).attr('text-anchor','middle').text(tf);
  const line=(f,yy)=>d3.line().defined(d=>ok(d[f])).x(d=>x(d.d)).y(d=>yy(d[f]));
  const path=(f,yy,col,w,dash_)=>svg.append('path').attr('d',line(f,yy)(D)).style('fill','none').style('stroke',col).style('stroke-width',w).style('stroke-linejoin','round').style('stroke-dasharray',dash_||null);
  path('ma200',y1,'var(--cds-chart-muted)',1.5);path('close',y1,dash.colors[0],2);path('comp_pct',y2,dash.colors[0],2);
  for(const [yy,ticks,fmt] of labs)svg.append('g').selectAll('text').data(ticks).join('text').attr('x',L).attr('y',d=>yy(d)-4).style('paint-order','stroke').style('stroke','var(--color-panel)').style('stroke-width','3px').text(fmt);
  const leg=(yy,items)=>{let lx=L;for(const [t,col] of items){svg.append('line').attr('x1',lx).attr('x2',lx+16).attr('y1',yy-4).attr('y2',yy-4).style('stroke',col).style('stroke-width',2);const tx=svg.append('text').attr('class','ms-k').attr('x',lx+20).attr('y',yy).text(t);lx+=20+t.length*12+14;}};
  leg(T1-26,[['종가(달러)',dash.colors[0]],['200일 이동평균','var(--cds-chart-muted)']]);leg(T2-26,[['점수',dash.colors[0]]]);
  const cur=svg.append('line').attr('y1',T1).attr('y2',T2+H2).style('stroke','var(--cds-chart-axis)').style('display','none');
  const wrap=document.createElement('div');wrap.style.position='relative';wrap.append(svg.node());el.replaceChildren(wrap);const tip=tipBox(wrap),bis=d3.bisector(d=>d.d).center;
  svg.append('rect').attr('x',L).attr('y',T1).attr('width',W-L-Rm).attr('height',T2+H2-T1).style('fill','transparent').on('pointermove',ev=>{const b=wrap.getBoundingClientRect(),sx=(ev.clientX-b.left)*W/b.width,d=D[bis(D,x.invert(sx))];if(!d)return;cur.attr('x1',x(d.d)).attr('x2',x(d.d)).style('display',null);
    tip.show([[d.date],['종가',num(d.close)+'달러'],['200일 이동평균',ok(d.ma200)?num(d.ma200):'—'],['점수',ok(d.comp_pct)?F.n1(d.comp_pct):'—']],x(d.d)*b.width/W,ev.clientY-b.top);}).on('pointerleave',()=>{tip.hide();cur.style('display','none');});});

const num=v=>Math.abs(v)>=1?d3.format(',.2f')(v):String(v);
dash.draw('movers',el=>{const g=dash.data('coins');if(!ready(el,g))return;const R=g.data.slice().sort((a,b)=>b.chg7-a.chg7);if(!R.length){el.textContent='—';return;}
  const W=Math.max(260,el.clientWidth),RH=26,NW=112,VW=62,H=R.length*RH+4,lo=Math.min(0,d3.min(R,r=>r.chg7)),hi=Math.max(0,d3.max(R,r=>r.chg7)),x=d3.scaleLinear([lo,hi],[NW+(lo<0?VW:6),W-(hi>0?VW:6)]);
  const svg=d3.create('svg').attr('viewBox',`0 0 ${W} ${H}`).attr('role','img').attr('aria-label',`코인 ${R.length}개의 7일 수익률. 가장 높은 코인 ${R[0].name} ${F.sp(R[0].chg7)}, 가장 낮은 코인 ${R.at(-1).name} ${F.sp(R.at(-1).chg7)}`);
  const gg=svg.selectAll('g').data(R).join('g').attr('transform',(d,i)=>`translate(0,${i*RH+2})`);
  gg.append('text').attr('class','ms-k').attr('x',0).attr('y',15).text(d=>d.name);
  gg.append('rect').attr('x',d=>x(Math.min(0,d.chg7))).attr('y',4).attr('width',d=>Math.max(1,Math.abs(x(d.chg7)-x(0)))).attr('height',RH-8).attr('rx',2).style('fill',d=>d.chg7>0?dash.colors[0]:'var(--cds-chart-muted)');
  gg.append('text').attr('x',d=>x(d.chg7)+(d.chg7>=0?5:-5)).attr('y',15).attr('text-anchor',d=>d.chg7>=0?'start':'end').text(d=>F.sp(d.chg7));
  svg.append('line').attr('x1',x(0)).attr('x2',x(0)).attr('y1',0).attr('y2',H).style('stroke','var(--cds-chart-axis)');
  gg.append('rect').attr('class','ms-hit').attr('width',W).attr('height',RH).style('fill','transparent');
  const wrap=document.createElement('div');wrap.style.position='relative';wrap.append(svg.node());el.replaceChildren(wrap);const tip=tipBox(wrap),o=v=>ok(v)?F.sp(v):'—';
  svg.selectAll('.ms-hit').on('pointermove',(ev,r)=>{const b=wrap.getBoundingClientRect();tip.show([[r.name+' ('+r.sym+')'],['가격',num(r.price)+'달러'],['7일',o(r.chg7)],['30일',o(r.chg30)],['90일',o(r.chg90)],['1년 고점 대비',o(r.dd365)]],ev.clientX-b.left,ev.clientY-b.top);}).on('pointerleave',()=>tip.hide());});
dash.draw('coinTable',el=>{const g=dash.data('coins');if(g.status==='loading')return;
  fillTable(el,g.status==='ok'?g.data.slice().sort((a,b)=>a.ord-b.ord):[],[['name',r=>r.name+' '+r.sym,1],['comp_pct',r=>ok(r.comp_pct)?F.n1(r.comp_pct)+(r.short?'*':''):'—'],['prev_pct','n1'],['zone','zn',1],['price',r=>num(r.price)],['krw',r=>r.krw>=1000?d3.format(',.0f')(r.krw):num(r.krw)],['chg7','sp'],['chg30','sp'],['chg90','sp'],['dd365','sp'],['d200','sp'],['since',r=>ok(r.since)?r.since.replace('-','.')+'부터':'—']],r=>r.leader?'ms-now':'');});
dash.draw('scores',el=>{const g=dash.data('coins');if(!ready(el,g))return;const R=g.data.filter(r=>ok(r.comp_pct)).sort((a,b)=>b.comp_pct-a.comp_pct);if(!R.length){el.textContent='—';return;}
  const W=Math.max(260,el.clientWidth),RH=26,NW=112,TOP=20,H=TOP+R.length*RH+4,x=d3.scaleLinear([0,100],[NW,W-48]);
  const svg=d3.create('svg').attr('viewBox',`0 0 ${W} ${H}`).attr('role','img').attr('aria-label',`코인 ${R.length}개의 종합 점수. 가장 높은 코인 ${R[0].name} ${F.n1(R[0].comp_pct)}, 가장 낮은 코인 ${R.at(-1).name} ${F.n1(R.at(-1).comp_pct)}`);
  bands(svg,x,TOP-4,H,11);const gg=svg.selectAll('g.r').data(R).join('g').attr('class','r').attr('transform',(d,i)=>`translate(0,${TOP+i*RH})`);
  gg.append('text').attr('class',d=>d.leader?'ms-v':'ms-k').attr('x',0).attr('y',17).text(d=>d.name);
  gg.append('line').attr('x1',d=>x(d.prev_pct??d.comp_pct)).attr('x2',d=>x(d.comp_pct)).attr('y1',13).attr('y2',13).style('stroke','var(--cds-chart-muted)').style('stroke-width',2);
  gg.append('circle').attr('cx',d=>x(d.comp_pct)).attr('cy',13).attr('r',5).style('fill',dash.colors[0]).style('stroke','var(--color-panel)').style('stroke-width',1.5);
  gg.append('text').attr('x',W).attr('y',17).attr('text-anchor','end').text(d=>F.n1(d.comp_pct)+(d.short?'*':''));
  gg.append('rect').attr('class','ms-hit').attr('width',W).attr('height',RH).style('fill','transparent');
  const wrap=document.createElement('div');wrap.style.position='relative';wrap.append(svg.node());el.replaceChildren(wrap);const tip=tipBox(wrap);
  svg.selectAll('.ms-hit').on('pointermove',(ev,r)=>{const b=wrap.getBoundingClientRect();tip.show([[r.name+' ('+r.sym+')'],['종합 점수',F.n1(r.comp_pct)+' · '+r.zone],['7일 전',ok(r.prev_pct)?F.n1(r.prev_pct):'—'],['7일 수익률',F.sp(r.chg7)],['점수 기록',r.since.replace('-','.')+'부터']],ev.clientX-b.left,ev.clientY-b.top);}).on('pointerleave',()=>tip.hide());});
const tabs=[...document.querySelectorAll('.ms-tab')],panes=[...document.querySelectorAll('.ms-pane')];let openTab='btc';
const show=id=>{openTab=id;tabs.forEach(t=>{const on=t.getAttribute('aria-controls')===id;t.setAttribute('aria-selected',on);t.tabIndex=on?0:-1;});panes.forEach(p=>{p.hidden=p.id!==id;});};
tabs.forEach((t,i)=>{t.addEventListener('click',()=>{const id=t.getAttribute('aria-controls');show(id);if(dash.setLink)dash.setLink(id);});t.addEventListener('keydown',e=>{const n={ArrowRight:1,ArrowLeft:-1}[e.key];if(!n)return;e.preventDefault();const u=tabs[(i+n+tabs.length)%tabs.length];u.focus();u.click();});});
const want=location.hash.slice(1);if(panes.some(p=>p.id===want))show(want);
addEventListener('beforeprint',()=>panes.forEach(p=>{p.hidden=false;}));addEventListener('afterprint',()=>show(openTab));
dash.onData(()=>{const g=dash.data('summary'),r=g.status==='ok'&&g.data.find(r=>r.market==='ENV');document.querySelectorAll('.ms-missing').forEach(e=>{e.hidden=!(r&&r.missing);});});
