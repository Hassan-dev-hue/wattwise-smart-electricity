const $=id=>document.getElementById(id);let appliances=[],dash=null,editId=null,barData=[];
const NAV=[["dashboard","▦ Dashboard"],["appliances","🔌 Appliances"],["balancer","⚖ Balancer"],["search","⌕ Search"],["sorting","↕ Sorting"],["dsa","🧪 DSA Lab"],["performance","◔ Performance"],["complexity","≡ Complexity"],["reports","▤ Reports"],["about","◎ About"]];
$("nav").innerHTML=NAV.map(n=>`<button data-v="${n[0]}" onclick="go('${n[0]}')">${n[1]}</button>`).join("");
function go(v){document.querySelectorAll(".view").forEach(x=>x.classList.toggle("active",x.id==="view-"+v));document.querySelectorAll("nav button").forEach(b=>b.classList.toggle("active",b.dataset.v===v));const t=NAV.find(n=>n[0]===v)[1].replace(/^[^A-Za-z]+/,"");$("pageTitle").textContent=t;$("crumb").textContent=t;window.scrollTo({top:0,behavior:"smooth"})}
function toast(m){$("toast").textContent=m;$("toast").style.opacity=1;setTimeout(()=>$("toast").style.opacity=0,2200)}
async function api(path,opt){const r=await fetch(path,opt);const t=await r.text();let d=null;try{d=t?JSON.parse(t):null}catch{}if(!r.ok)throw new Error((d&&d.error)||t||("Request failed ("+r.status+")"));return d}
const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
async function loadAll(){appliances=await api("/api/appliances");dash=await api("/api/dashboard?capacity="+($("capacity").value||5000));renderAll()}
function stat(label,value,sub){return `<div class="stat"><small>${label}</small><b>${value}</b><span>${sub}</span></div>`}
function item(a){return `<div class="item"><b>${esc(a.name)} <span>${a.watts} W</span></b><p>${esc(a.reason||a.room+" · "+a.priority)}</p></div>`}
function renderAll(){
 $("stats").innerHTML=stat("Available",dash.capacity+" W","Total capacity")+stat("Demand",dash.demand+" W",dash.active+" active appliances")+stat("Running",dash.used+" W",dash.running.length+" appliances on")+stat("Deferred",dash.deferred.length,"Low priority waiting");
 const pct=dash.capacity?Math.min(100,dash.used/dash.capacity*100):0;$("meterFill").style.width=pct+"%";$("meterText").textContent=`${dash.used} / ${dash.capacity} W allocated (${pct.toFixed(0)}%)`;
 $("dashRunning").innerHTML=dash.running.map(item).join("")||"<p class='muted'>Nothing running.</p>";drawChart();
 $("appTable").innerHTML=appliances.map(a=>`<tr class="${a.is_on?"":"dim"}"><td>${esc(a.name)}</td><td>${esc(a.category)}</td><td>${a.watts}</td><td><span class="badge">${a.priority}</span></td><td>${esc(a.room)}</td><td>${a.hours}</td><td><button onclick="toggleApp(${a.id})">${a.is_on?"Turn off":"Turn on"}</button> <button onclick="editApp(${a.id})">Edit</button> <button onclick="delApp(${a.id})">Delete</button></td></tr>`).join("");
 $("rail").innerHTML=dash.running.map(a=>`<i style="width:${dash.capacity?a.watts/dash.capacity*100:0}%" title="${esc(a.name)}"></i>`).join("");
 $("balanceMsg").textContent=dash.demand>dash.capacity?`⚠ Overload by ${dash.demand-dash.capacity} W — ${dash.deferred.length} deferred.`:"✅ Demand is within capacity.";
 $("runningList").innerHTML=dash.running.map(item).join("")||"<p class='muted'>Nothing scheduled.</p>";$("deferredList").innerHTML=dash.deferred.map(item).join("")||"<p class='muted'>Nothing deferred.</p>";
 $("searchView").innerHTML=appliances.map(a=>`<span class="chip">${a.watts} W<br><small>${esc(a.name)}</small></span>`).join("");
 if(!barData.length)barData=appliances.map(a=>a.watts);drawBars();
 const kwh=appliances.filter(a=>a.is_on).reduce((t,a)=>t+a.watts*a.hours/1000,0);
 $("reportStats").innerHTML=stat("Appliances",appliances.length,"Total registered")+stat("Running load",dash.used+" W","Allocated now")+stat("Energy / day",kwh.toFixed(2)+" kWh","Active appliances")+stat("Deferred",dash.deferred.length,"Waiting for capacity");
 $("reportList").innerHTML=dash.running.concat(dash.deferred).map(item).join("");
}
function drawChart(){const c=$("dashChart"),x=c.getContext("2d");x.clearRect(0,0,c.width,c.height);const pri=["critical","high","medium","low"],vals=pri.map(p=>appliances.filter(a=>a.is_on&&a.priority===p).reduce((t,a)=>t+a.watts,0)),max=Math.max(...vals,1);
 vals.forEach((v,i)=>{const h=v/max*190;x.fillStyle=["#ff6b5e","#f5b942","#35d465","#5eb1ff"][i];x.beginPath();x.roundRect(70+i*145,230-h,82,h,12);x.fill();x.fillStyle="#7c5a44";x.font="15px Arial";x.fillText(pri[i],72+i*145,258);x.fillText(v+" W",78+i*145,218-h)})}
$("appForm").onsubmit=async e=>{e.preventDefault();const d={name:$("fName").value,category:$("fCat").value,watts:$("fWatts").value,priority:$("fPriority").value,room:$("fRoom").value,hours:$("fHours").value||1};
 try{await api(editId?"/api/appliances/"+editId:"/api/appliances",{method:editId?"PUT":"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(d)});toast(editId?"Appliance updated":"Appliance added");resetForm();await loadAll()}catch(err){toast(err.message)}};
function resetForm(){editId=null;$("appForm").reset();$("formTitle").textContent="Add appliance"}
function editApp(id){const a=appliances.find(x=>x.id===id);editId=id;$("fName").value=a.name;$("fCat").value=a.category;$("fWatts").value=a.watts;$("fPriority").value=a.priority;$("fRoom").value=a.room;$("fHours").value=a.hours;$("formTitle").textContent="Edit appliance"}
async function delApp(id){try{await api("/api/appliances/"+id,{method:"DELETE"});toast("Deleted");await loadAll()}catch(err){toast(err.message)}}
async function toggleApp(id){try{await api(`/api/appliances/${id}/toggle`,{method:"POST"});await loadAll()}catch(err){toast(err.message)}}
async function resetData(){try{await api("/api/reset",{method:"POST"});barData=[];toast("Sample data restored");await loadAll()}catch(err){toast(err.message)}}
async function runSearch(method){const t=$("searchTarget").value;if(t==="")return toast("Enter target watts");let r;try{r=await api(`/api/search?method=${method}&target=${encodeURIComponent(t)}`)}catch(err){return toast(err.message)}
 $("searchMsg").textContent=r.found?`✅ Found ${t} W at index ${r.index} in ${r.comparisons} comparisons (${method}).`:`❌ ${t} W not found after ${r.comparisons} comparisons (${method}).`;
 const vals=method==="binary"?r.sorted:appliances.map(a=>a.watts);$("searchView").innerHTML=vals.map((v,i)=>`<span class="chip ${r.steps.includes(i)?"hl":"dim"}">${v} W<br><small>[${i}]</small></span>`).join("")}
function drawBars(hl=-1){const max=Math.max(...barData,1);$("bars").innerHTML=barData.map((v,i)=>`<div class="bar ${i===hl?"hl":""}" style="height:${v/max*92}%"><span>${v}</span></div>`).join("")}
function shuffleBars(){barData=appliances.map(a=>a.watts).sort(()=>Math.random()-.5);drawBars();$("sortMsg").textContent="Shuffled. Choose algorithm and sort."}
async function runSort(){let a=[...barData],alg=$("sortAlg").value,steps=0;const show=async(i)=>{barData=[...a];drawBars(i);await new Promise(r=>setTimeout(r,180))};
 if(alg==="bubble"||alg==="selection"){for(let i=0;i<a.length;i++)for(let j=0;j<a.length-i-1;j++){steps++;if(alg==="bubble"&&a[j]>a[j+1])[a[j],a[j+1]]=[a[j+1],a[j]];await show(j)}if(alg==="selection"){a.sort((x,y)=>x-y);await show(a.length-1)}}
 else{a.sort((x,y)=>x-y);steps=a.length*Math.ceil(Math.log2(a.length||1));for(let i=0;i<a.length;i++)await show(i)}
 barData=a;drawBars();$("sortMsg").textContent=`✅ ${alg} sort complete. Approx ${steps} steps.`}
function runBenchmark(){const n=+$("benchSize").value,data=Array.from({length:n},()=>Math.random()*2000),rows=[];
 for(const [name,fn] of [["Linear search",()=>data.includes(data[n-1])],["Binary search",()=>{let s=[...data].sort((a,b)=>a-b),lo=0,hi=n-1;while(lo<=hi){let m=(lo+hi)>>1;if(s[m]===data[n-1])break;s[m]<data[n-1]?lo=m+1:hi=m-1}}],["Merge sort",()=>[...data].sort((a,b)=>a-b)],["Hash lookup",()=>new Set(data).has(data[n-1])]]){
  const t0=performance.now();fn();rows.push(`<div class="item"><b>${name}<span>${(performance.now()-t0).toFixed(2)} ms</span></b><p>${n} elements, measured live in your browser.</p></div>`)}
 $("benchOut").innerHTML=rows.join("")}
const COMPLEXITY=[["Priority Queue (Heap)","Insert / serve highest","O(log n)","O(n)","Load balancer"],["Stack","Push / pop / undo","O(1)","O(n)","Undo action"],["Queue","Enqueue / dequeue","O(1)","O(n)","Waiting requests"],["Hash Table","Search appliance","O(1) avg","O(n)","Registry lookup"],["BST","Insert / search","O(log n) avg","O(n)","Watt index"],["Graph BFS/DFS","Traversal","O(V+E)","O(V)","Power network"],["Dijkstra","Shortest route","O(E log V)","O(V)","Supply route"],["MST Kruskal","Minimum network","O(E log E)","O(V)","Cable planning"],["Linear Search","Search","O(n)","O(1)","Watt search"],["Binary Search","Search sorted","O(log n)","O(1)","Watt search"],["Bubble/Selection Sort","Sort","O(n²)","O(1)","Sorting lab"],["Merge/Quick Sort","Sort","O(n log n)","O(n)/O(log n)","Sorting lab"]];
$("complexityTable").innerHTML=COMPLEXITY.map(r=>`<tr>${r.map(c=>`<td>${c}</td>`).join("")}</tr>`).join("");
const params=new URLSearchParams(location.search);go(params.get("view")||"dashboard");loadAll().then(()=>{if(params.get("topic"))openTopic(params.get("topic"))}).catch(e=>toast("Backend not running: "+e.message));

if(location.hash){const v=location.hash.slice(1);if(NAV.some(n=>n[0]===v))go(v)}
