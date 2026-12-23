<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Catalog · V6.1.1 | Plan Revision</title>
<style>
:root{--ink:#18312f;--muted:#5a6e6d;--line:#dae4df;--green:#086c54;--pale:#e4f5ed;--red:#ae4022;--warm:#fff0e9}*{box-sizing:border-box}html{scroll-padding-top:84px}body{margin:0;background:#f5f6f3;color:var(--ink);font:15px/1.6 -apple-system,BlinkMacSystemFont,"PingFang SC",sans-serif;font-variant-numeric:tabular-nums}header{background:#103633;color:white;position:sticky;top:0;z-index:3}nav,main{max-width:1140px;margin:auto;padding:0 24px}nav{display:flex;align-items:center;gap:16px;height:60px}nav b{font-size:18px;font-weight:600}nav a{color:#cbefe3;text-decoration:none}nav small{color:#c0d7cf}nav button{background:#214a45;color:white;border:1px solid #608781;margin-left:auto}button{font:inherit;font-weight:550;color:var(--green);background:white;border:1px solid var(--line);padding:6px 14px;border-radius:9px;cursor:pointer}button.on,button:hover{color:white;background:var(--green);border-color:var(--green)}main{padding-block:26px 90px}h1,h2,h3,p{margin:0 0 10px}h1{font-size:28px}h2{font-size:22px}h3{font-size:17px}small,.sub{color:var(--muted);font-size:13px}small{display:block;font-weight:400}section,details{margin:14px 0;background:white;padding:20px 22px;border:1px solid var(--line);border-radius:14px}details{padding:14px 18px}summary{cursor:pointer;color:var(--green);font-weight:600}details[open]>summary{margin-bottom:12px}.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:11px;margin:20px 0}.stats div{background:white;border:1px solid var(--line);padding:13px 20px;border-radius:12px}.stats b{display:block;font-size:26px;font-weight:600}.stats div:first-child{background:var(--pale);color:var(--green)}.flex{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.push{margin-left:auto}table{width:100%;border-collapse:collapse;text-align:left;font-size:14px}td,th{padding:10px;border-bottom:1px solid #e6ece9}th{white-space:nowrap;background:#f4f7f5;color:var(--muted);font-weight:550}tr:last-child td{border-bottom:0}.wrap{overflow:auto;margin:10px 0}.pick{cursor:pointer}.pick:hover,.pick.active{background:#ecf6f2}a{color:var(--green)}.tag{display:inline-block;font-size:13px;font-weight:600;border-radius:6px;padding:2px 9px;background:var(--pale);color:var(--green);white-space:nowrap}.bad{background:var(--warm);color:var(--red)}.sub{margin:6px 0}.note{background:#eef4f2;padding:13px 16px;border-radius:9px;margin-top:12px}.hint{background:var(--warm);color:var(--red)}code,pre{display:block;font:13px/1.6 ui-monospace,monospace;background:#f2f5f7;white-space:pre-wrap;overflow-wrap:anywhere;padding:12px 15px;border-radius:8px;margin:10px 0 12px;color:#214a62}pre{max-height:350px;overflow:auto}.eyebrow{font-size:12px;color:var(--green);letter-spacing:1px;font-weight:650}.selected{background:var(--pale)}.step{border-left:4px solid #80b6a6}.rule{border-top:1px solid var(--line);padding-top:10px}.focus{font-weight:600;color:var(--green)}.tabs{margin:16px 0}.tools{background:#f8faf9}#focus{margin:30px 0 0}#focus:empty{margin:0}.narrow{white-space:nowrap}svg{display:block;margin:0 auto;max-width:100%}.graph{overflow:auto}.graph svg{min-width:470px}.final{white-space:pre-wrap;overflow-wrap:anywhere} @media(max-width:700px){main,nav{padding-left:12px;padding-right:12px}.stats{grid-template-columns:1fr 1fr}.stats div{padding:10px 12px}nav small{display:none}section{padding:14px}td,th{padding:8px;font-size:13px}h1{font-size:22px}button{font-size:13px;padding:6px 10px}.push{margin-left:0}.pick td:nth-child(2){min-width:117px}nav{gap:8px}nav b{font-size:15px}}
button.fail:not(.on):not(:hover){color:#a4391b;background:#fff2eb;border-color:#efd5c9}
button.fail.on,button.fail:hover{background:#9b3a18;color:#fff;border-color:#9b3a18}
.stats div:nth-child(2){background:#e7f0f7;color:#224b69}
#overview td:nth-child(3),#overview td:nth-child(4){white-space:nowrap}
#overview button{font-size:14px}
#overview section{padding-block:13px}
#focus{scroll-margin-top:10px}
#overview section{margin-bottom:0}.accent{background:#e7f0f7;color:#235882}.tiles{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(238px,1fr))}.tiles section{margin:0}details summary{line-height:1.7}.buttons{display:flex;gap:8px;flex-wrap:wrap}.subnav{display:flex;gap:6px;margin-top:15px;flex-wrap:wrap}.subnav button{border:0;background:transparent;color:#354944}.subnav button.on{background:#153e37;color:white}.note{overflow-wrap:anywhere}a{cursor:pointer}.heading{margin-top:25px}th,td{vertical-align:top}td button{white-space:nowrap} .cards{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}.cards button{text-align:left;color:var(--ink);padding:14px 18px}.cards button.on,.cards button:hover{color:white}.cards button.on small,.cards button:hover small{color:white}.cards strong{font-size:18px;display:block}@media(max-width:690px){.cards{grid-template-columns:1fr 1fr}.cards button{padding:10px}h1{font-size:24px}.tiles{display:block}} main{max-width:1230px}#focus{margin-top:0}.layout{display:grid;grid-template-columns:206px minmax(0,1fr);gap:24px;align-items:start}aside{position:sticky;top:76px;max-height:calc(100vh - 95px);overflow:auto}aside button{display:block;text-align:left;width:100%;font-size:14px;border:none;background:none;margin:2px 0;padding:6px 8px}aside small{margin:10px 0 2px 8px;font-weight:700;text-transform:uppercase;letter-spacing:1px}.info{display:flex;gap:6px;flex-wrap:wrap}button{font-size:14px}.oracle{font-size:14px;background:#eaf4ee;padding:10px 14px;border-radius:10px}.label{color:#93501e;font-weight:600}.pad{margin:16px 0 6px}.cardhead{position:sticky;top:60px;background:#f5f6f3;padding:8px 0;z-index:2}tr.gold{background:#e5f2e9}#summary{border-bottom:1px solid #d5dfda;padding-bottom:10px;margin-bottom:12px}#summary h1{font-size:27px}.facts{margin-left:auto;color:#aacdc5}nav button{margin-left:0}.tag{font-weight:500}.wide{max-width:900px}summary{font-size:15px}.hint2{background:#fff2e1;color:#945217}.key{font:600 13px ui-monospace,monospace}td{vertical-align:middle}td small{font-size:12px}.note{margin-bottom:12px}.act{margin-top:12px}.tools .sub{word-break:break-all}h3{margin-top:5px}@media(max-width:820px){.layout{display:block}aside{position:static;display:flex;overflow:auto;gap:6px;margin-bottom:10px}aside small{display:none}aside button{white-space:nowrap;width:auto}.cardhead{position:static}nav .facts{display:none}#lang{margin-left:auto}th,td{min-width:72px}} 
#detail[hidden],#matrix[hidden]{display:none}
#matrix .grid{display:grid;grid-template-columns:100px repeat(4,minmax(0,1fr));gap:10px;align-items:stretch}
.grid>strong{align-self:center;font-size:14px}
.grid>button{display:flex;flex-direction:column;text-align:left;gap:5px;align-items:flex-start;padding:14px;background:white;color:var(--ink);border-radius:12px}
.grid button:hover{border-color:#086c54;box-shadow:0 4px 12px #0c5d4518}
.grid button.ahead{background:#fff6e7;border-color:#ebce9c}
.grid .title{font-size:16px;font-weight:650}
.grid .line{display:flex;align-items:center;width:100%;gap:6px}
.grid .line i{display:inline-block;height:5px;width:14px;background:#dce6e3;border-radius:3px}
.grid .line i.fill{background:#218168}
.grid .line small{margin-left:5px;font-size:12px}
.grid .minor{font-size:13px;color:#576c67;flex:1}
.grid .ahead .minor{color:#92521c}
#matrix .wrap{border-radius:12px;background:white;border:1px solid var(--line)}
#matrix td{max-width:300px}
#matrix .grid{margin:20px 0}
@media(max-width:890px){#matrix .grid{grid-template-columns:repeat(2,minmax(0,1fr))}.grid .domain{display:none}.grid .rowlabel{grid-column:1/-1}.grid>button{padding:10px}.grid .line i{width:8px}.grid .line{gap:3px}}
</style></head><body>
<header><nav><b>Plan Revision</b><small>V6.1.1 &nbsp; / &nbsp; OFFLINE</small><a class="facts" id="toplink" href="#top"></a><button id="lang" onclick="toggle()"></button></nav></header>
<main id="top"><div id="summary"></div><div id="matrix"></div><div class="layout" id="detail"><aside id="overview"></aside><div id="focus"></div></div></main>
<script>
const data=__RESULTS__,R=data.cases;
const selected=d=>d.repeat||d,allRuns=R.flatMap(d=>d.repeat?[d,d.repeat]:[d]),total=f=>allRuns.reduce((acc,d)=>acc+d.stats[f],0);
let attempt='first',cn=true,filter='all',cur=null,tab='choices';
const $=id=>document.getElementById(id),L=(zh,en)=>cn?zh:en,E=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;'),B=(zh,en)=>cn&&zh?E(zh)+'<small>'+E(en)+'</small>':E(en),tag=(t,b=false)=>'<span class="tag '+(b?'bad':'')+'">'+t+'</span>',table=(h,r)=>'<div class="wrap"><table><thead><tr>'+h.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+r.map(row=>Array.isArray(row)?'<tr>'+row.map(x=>'<td>'+x+'</td>').join('')+'</tr>':row).join('')+'</tbody></table></div>',fmt=x=>Number(x).toLocaleString('en-US'),sum=f=>R.reduce((s,r)=>s+(+r.stats[f]),0),p=(x,y)=>Math.round(x/y*100)+'%',raw=(t,v)=>'<details><summary>'+t+'</summary><pre>'+E(JSON.stringify(v,null,2))+'</pre></details>',label=(d,k)=>L(d.slots[k],k),name=d=>E(d.title[cn?1:0]),title=(d)=>d.stats.task+' · '+name(d),pill=s=>s.success?tag(L('通过','Pass')):tag(L(s.submitted?'提交有误':'未提交',s.submitted?'Incompatible':'Unsubmitted'),true);
function button(fn,k,t,active){return '<button class="'+(active?'on':'')+'" onclick="'+fn+'(\''+k+'\')">'+t+'</button>'}
function graph(d){
let keys=Object.keys(d.slots),cols=[],nodes={},xy={};
for(let k of keys){let depth=Math.max(0,...d.links.filter(x=>x[1]==k).map(x=>nodes[x[0]]+1));nodes[k]=depth;(cols[depth]??=[]).push(k)}
let h=Math.max(...cols.map(c=>c.length))*66+10,w=cols.length*180;
cols.forEach((a,i)=>a.forEach((k,j)=>xy[k]=[i*180+90,h/2+66*(j-(a.length-1)/2)]));
let lines=d.links.map(([u,v,f,a,b])=>{let [x,y]=xy[u],[X,Y]=xy[v];return '<path d="M'+(x+63)+' '+y+' C'+(x+99)+' '+y+' '+(X-99)+' '+Y+' '+(X-70)+' '+Y+'" fill="none" stroke="'+(d.diff.includes(v)?'#d68b3d':'#88a79e')+'" stroke-width="1.8" marker-end="url(#arrow)"/>'}).join('');
return '<div class="graph"><svg role="img" width="'+w+'" viewBox="0 0 '+w+' '+h+'"><defs><marker id="arrow" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0 0L6 3L0 6" fill="#74938c"/></marker></defs>'+lines+keys.map(k=>{let [x,y]=xy[k],ok=!d.diff.includes(k);return '<g transform="translate('+x+','+y+')"><rect x="-63" y="-24" width="126" height="48" rx="9" stroke="'+(ok?'#84bda8':'#d58b6b')+'" fill="'+(ok?'#e4f5ed':'#fff0e9')+'"/><text text-anchor="middle" font-size="13" y="-3">'+E(label(d,k))+'</text><text text-anchor="middle" fill="#52645e" y="14" font-size="12">'+E(d.actual[k]||'—')+'</text></g>'}).join('')+'</svg></div>'}
let home=true;let key='C2',arm='Revision',mode='catalog',order={},show=true;
const family={C:['Chain','串行'],F:['Fork','分叉'],T:['Tree','树形'],D:['Diamond','汇合'],M:['Mixed DAG','混合']};
const pick=k=>{home=false;key=k;order={};paint();window.scrollTo(0,0)};
function back(){home=true;paint();window.scrollTo(0,0)}
function openTask(k){arm='Revision';mode='catalog';show=true;pick(k)}
function change(a){arm=a;paint()}
function pane(m){mode=m;paint()}
function toggle(){cn=!cn;paint()}
const names=()=>({Static:L('初始 Static','Static'),Local:L('局部 Local','Local'),Revision:L('修订 Revision','Revision'),Fresh:L('独立诊断 Fresh','Fresh control')});
function shuffle(){
 let d=R.find(x=>x.task===key);
 for(let [k,rs] of Object.entries(d.initial)){
 let row=(order[k]||rs.map((_,i)=>i)).slice(),old=row.join();
 if(row.length>1)do{
 for(let i=row.length-1;i>0;i--){let j=Math.floor(Math.random()*(i+1));[row[i],row[j]]=[row[j],row[i]]}
 }while(row.join()===old);
 order[k]=row;
 }
 paint()
}
function facts(d,r){return Object.entries(r).filter(([f])=>f!=='id').map(([f,x])=>B((d.labels[f]||f)+' · '+x,f+' · '+x)).join('<br>')}
function headline(d,z){
 if(arm==='Static')return '<div class="note">'+L('首次提交成功。Local 和 Revision 复用此次提交前的历史，包含同一个提交调用，只有工具返回从这里开始不同。','The first submission succeeds. Both dynamic conditions reuse this history through the same submit call, before its response.')+'</div>';
 if(arm==='Fresh')return '<div class="note">'+L('独立从零开始。目录与 Revision 事件后的库存逐项相同，无前缀、无缺货事件。','Fresh session with the final Revision catalog. No previous draft or event.')+'</div>';
 let ev=z.steps[2].reply,a=ev.alternative,b=d.initial[d.trigger][0];
 return '<section><div class="flex"><h3>'+L('提交时缺货','Out of stock at submission')+' · '+label(d,d.trigger)+'</h3><span class="push key">'+b.id+' → '+a.id+'</span></div>'+table([L('属性','Attribute'),L('原选项','Original'),L('替代品','Alternative')],Object.keys(a).filter(f=>f!='id').map(f=>[B(d.labels[f],f),E(b[f]),b[f]===a[f]?E(a[f]):tag(E(a[f]),true)]))+'<small>'+L('只返回失效项及替代品。其他候选从第一次查询起即已存在。','Only the unavailable item and its substitute are returned. All other offers were already available.')+'</small>'+raw(L('查看原始事件','Exact event'),ev)+'</section>'
}
function choose(d,z){
 let guide=show&&arm==='Revision'?'<section class="step"><h3>'+d.feature[+!cn]+'</h3>'+B(...d.explain)+'<div class="sub">'+L('换掉失效项后，还需更新 ','Beyond the trigger, update ')+z.changed.map(k=>label(d,k)).join(' · ')+(z.kept.length?L('。保留 ',' · Keep ')+z.kept.map(k=>label(d,k)).join(' · '):'')+'</div></section>':'';
 let html=headline(d,z)+guide+'<div class="cardhead flex"><button onclick="shuffle()">⇄ '+L('重新打乱候选','Shuffle options')+'</button><button onclick="order={};paint()">'+L('恢复原始顺序','Restore original order')+'</button><button onclick="show=!show;paint()">'+(show?L('隐藏答案','Hide answers'):L('显示答案','Show answers'))+'</button><small class="push">'+(Object.keys(order).length?L('仅预览 · 不修改数据','Preview only'):L('原始顺序','Original order'))+'</small></div>';
 for(let [k,rows] of Object.entries(z.menu)){
 let seq=order[k]||rows.map((_,i)=>i),fields=Object.keys(rows[0]).filter(f=>f!=='id');
 let changed=z.changed.includes(k)||d.trigger===k;
 html+='<section><div class="flex"><h3>'+B(d.slots[k],k)+'</h3><div class="push">'+(show?(['Static','Fresh'].includes(arm)?tag(z.answer[k]):tag(changed?d.old[k]+' → '+z.answer[k]:L('保留 ','Keep ')+z.answer[k],changed)):'')+'</div></div>';
 html+=table(['ID',...fields.map(f=>B(d.labels[f],f)),...(show?[L('审核依据','Decision')]:[])],seq.map((idx,i)=>{
 let r=rows[idx],ok=z.answer[k]===r.id,why=z.reject[r.id];
 let note=ok?tag(L('唯一解','Solution')):why.dead?'<span class="label">'+L('局部可用，后续无解','Locally valid, dead end')+'</span><small>'+L('卡在 ','Blocked at ')+label(d,why.dead)+'</small>':L('不满足 ','Conflicts with ')+why.up.map(q=>label(d,q)).join(' · ');
 return '<tr class="'+(ok&&show?'gold':'')+'"><td><b>'+E(r.id)+'</b>'+(!['Static','Fresh'].includes(arm)&&r.id===d.old[k]?'<small>'+L('旧选项','Old')+'</small>':'')+'</td>'+fields.map(f=>'<td>'+E(r[f])+'</td>').join('')+(show?'<td>'+note+'</td>':'')+'</tr>'}))
 html+='</section>'
 }
 return html;
}
function edgePanel(d,z){
 if(!z.ablation.length)return '';
 return '<section><h3>'+L('去掉一条约束会怎样？','What if one constraint is removed?')+'</h3><p class="sub">'+L('原目录只有一个完整解。下表每次仅忽略一条关系，其余约束都保留。最后一列给出父节点选择不变时，额外可行的候选。','The original catalog has one solution. Ignore one relation per row. The last column shows another viable choice with the same parent selections.')+'</p>'+table([L('忽略关系','Omit'),L('完整解数量','Solutions'),L('原选择','Original'),L('多出的可行选项示例','Example alternative')],z.ablation.map(r=>[label(d,r.parent)+' → '+label(d,r.child),'1 → '+r.solutions_after_drop,r.original_id,r.fixed?L('固定背景，双方都只有一个选项','Fixed context, both singletons'):r.alternative_id+'<small>'+facts(d,z.menu[r.child].find(q=>q.id===r.alternative_id))+'</small>']))+'</section>'
}
function chart(d,z){
 let diff=['Static','Fresh'].includes(arm)?[]:[d.trigger,...z.changed];
 let selected=x=>z.menu[x].find(r=>r.id===z.answer[x])
 return '<section><h3>'+L('依赖图与参考答案','Dependencies and answers')+'</h3><div class="graph">'+graph({...d,diff,actual:z.answer})+'</div><small>'+L('橙色表示需要更换的选项。此图仅用于审核。','Orange indicates a required change. Reviewer view only.')+'</small></section><section>'+table([L('来源','From'),L('规格','Value'),L('规则','Rule'),L('目标','To'),L('规格','Value')],d.links.map(([u,v,f,g,r])=>[B(d.slots[u]+' · '+d.labels[f],u+' · '+f),selected(u)[f],({eq:'=',range:L('在范围内','in range'),in:L('在列表内','in list')})[r],B(d.slots[v]+' · '+d.labels[g],v+' · '+g),selected(v)[g]]))+'</section>'
}
function steps(d,z){
 return '<p class="sub">'+L('下列调用由离线求解器生成，仅供审核。模型实测时自行决策。','Offline reference calls. No model runs are shown.')+'</p>'+z.steps.map((a,i)=>'<section class="step"><b>'+ (i+1)+'　'+a.tool+'</b><code>'+E(a.tool)+'('+E(Object.entries(a.args).map(([k,v])=>k+'='+JSON.stringify(v)).join(', '))+')</code>'+(a.reply.offers?Object.entries(a.reply.offers).map(([k,rows])=>'<b>'+label(d,k)+'</b>'+table(['ID',...Object.keys(rows[0]).slice(1).map(f=>B(d.labels[f],f))],rows.map(o=>Object.values(o).map(E)))).join(''):a.reply.alternative?headline(d,z):'<div class="note">'+L(a.reply.submitted===false?'未提交':a.reply.status==='confirmed'?'提交成功':'保存草案',a.reply.status)+'　'+Object.entries(a.after).map(([k,v])=>label(d,k)+' '+v).join(' · ')+'</div>')+raw(L('完整调用与返回','Exact trace'),a)+'</section>').join('')
}
function prompt(d){
 return '<section><h3>'+L('系统指令','System')+'</h3>'+B(data.system,d.setup.messages[0].content)+'<h3 class="pad">'+L('工具定义','Tools')+'</h3>'+d.setup.tools.map(({function:f},i)=>'<details><summary>'+f.name+'</summary>'+B(data.tools[i],f.description)+raw(L('参数','Schema'),f.parameters)+'</details>').join('')+raw(L('完整初始输入','Initial input'),d.setup)+'</section>'
}
const domains={travel:['旅行','Travel'],shopping:['购物','Shopping'],deployment:['软件部署','Deployment'],logistics:['物流','Logistics']};
function matrix(){
 let body='<div class="grid"><strong class="domain"></strong>'+Object.values(domains).map(n=>'<strong class="domain">'+L(...n)+'</strong>').join('');
 for(let [f,labels] of Object.entries(family)){
  body+='<strong class="rowlabel">'+B(labels[1],labels[0])+'</strong>';
  for(let dom of Object.keys(domains)){
   let d=R.find(x=>x.task[0]===f&&x.domain===dom), z=d.arms.Revision,n=z.changed.length;
   body+='<button class="'+(d.ahead?'ahead':'')+'" onclick="openTask(this.dataset.key)" data-key="'+d.task+'"><span class="title">'+d.task+'　'+name(d)+'</span><span class="minor">'+d.feature[+!cn]+'</span><span class="line">'+Array.from({length:n+z.kept.length},(_,i)=>'<i class="'+(i<n?'fill':'')+'"></i>').join('')+'<small>'+L('换 ','Update ')+n+' / '+(n+z.kept.length)+'</small></span></button>'
  }
 }
 let counts=[1,2,3,4].map(n=>R.filter(d=>d.arms.Revision.changed.length===n).length);
 let rows=R.map(d=>{
  let z=d.arms.Revision, list=keys=>keys.map(k=>label(d,k)).join(' · ')||'—';
  return [button('openTask',d.task,d.task+' '+name(d),false),label(d,d.trigger),list(z.changed),list(z.kept),d.ahead?tag(label(d,d.ahead),true):'—',d.explain[+!cn]]
 });
 return body+'</div><section><h3>'+L('按下游修改量分组','Changes beyond the failed item')+'</h3><div class="flex">'+counts.map((v,i)=>tag(L('换 '+(i+1)+' 项　'+v+' 题', (i+1)+' updated · '+v+' tasks'))).join('')+'</div><p class="sub">'+L('每题均可一次更新、一次提交。各题的修改量不同。前瞻题分布在 4 个领域，纯分叉结构没有更深的下游。','Every dynamic case can be solved with one update and one submission. Lookahead covers all four domains. Forks have no further descendants.')+'</p></section><h2>'+L('逐题核对','Review each change')+'</h2>'+table([L('任务','Task'),L('失效项','Trigger'),L('下游更换','Update'),L('保留原项','Retain'),L('前瞻位置','Lookahead'),L('依据','Explanation')],rows)
}
function paint(){
 let d=R.find(r=>r.task===key),z=d.arms[arm];
 $('lang').textContent=L('中英对照 ✓','中文 / EN');$('toplink').textContent=L('返回分布总览','Task distribution');$('toplink').onclick=back;
 $('matrix').hidden=!home;$('detail').hidden=home;
 if(home){
  const n=f=>R.filter(f).length+' / '+R.length;
  $('summary').innerHTML='<div class="eyebrow">'+L('离线验收　/　待审核','OFFLINE AUDIT　/　FOR REVIEW')+'</div><h1>'+L('20 题的依赖结构与修订难度','Dependency structure and revision difficulty')+'</h1><div class="sub">'+L('Static 从头生成一次计划。Local 和 Revision 在同一次提交处分叉。Fresh 仅用于独立诊断。尚未运行模型。点进「依赖图与删边验证」可检查每个父节点的作用。','Generate Static once. Local and Revision branch at the same submission. Fresh is optional. No model runs yet.')+'</div><div class="stats">'+[[n(d=>!Object.keys(d.arms.Static.lookahead).length),L('初始计划可逐步确定','Sequentially solvable initial plans')],[n(d=>Object.keys(d.arms.Local.lookahead).length),L('Local 需要前瞻','Local needs lookahead')],[n(d=>Object.keys(d.arms.Revision.lookahead).length),L('Revision 需要前瞻','Revision needs lookahead')],[n(d=>d.arms.Revision.changed.length),L('Revision 需换下游项','Revision requires downstream updates')]].map(([v,t])=>'<div><b>'+v+'</b>'+t+'</div>').join('')+'</div><div class="flex">'+tag(L('浅橙色 · 需要前瞻','Amber · lookahead'),true)+'<span class="sub">'+L('绿格表示要换的项，灰格表示保留项。均不含失效项本身。点任意一题看候选、依赖图和工具记录。','Green marks changes and grey marks retained choices, excluding the failed item. Select a task to inspect options, graph and tool calls.')+'</span></div>';
  $('matrix').innerHTML=matrix();return
 }
 $('summary').innerHTML='<button onclick="back()">← '+L('分布总览','All tasks')+'</button>　'+L(...domains[d.domain])+'　·　'+family[key[0]][+cn]+'　·　'+L('离线参考答案','Offline reference');
 $('overview').innerHTML=Object.entries(family).map(([f,v])=>'<small>'+v[+cn]+'</small>'+R.filter(r=>r.task[0]===f).map(r=>button('pick',r.task,r.task+'　'+r.title[+cn],key===r.task)).join('')).join('');
 $('focus').innerHTML='<div class="flex"><h2>'+key+' · '+d.title[+cn]+'</h2><div class="push info">'+Object.entries(names()).map(([a,v])=>button('change',a,v,a===arm)).join('')+'</div></div><div class="note">'+B(d.goal,d.setup.messages[1].content)+'</div><div class="info">'+[['catalog',L('候选与变化','Options')],['graph',L('依赖图与删边验证','Graph & checks')],['tools','Oracle'],['prompt',L('提示词与工具','Prompts')]].map(([k,v])=>button('pane',k,v,k===mode)).join('')+'</div>'+(mode==='catalog'?choose(d,z):mode==='graph'?chart(d,z)+edgePanel(d,z):mode==='tools'?steps(d,z):prompt(d))
}
paint()
</script></body></html>
