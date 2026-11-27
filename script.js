var JOBS=[],USER=null,APPLIED=[],HISTORY=[],CAT="";
var $=function(i){return document.getElementById(i)};
function esc(s){return String(s==null?"":s).replace(/[&<>"']/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]})}
function toast(t){var e=$("toast");e.textContent=t;e.classList.add("show");setTimeout(function(){e.classList.remove("show")},2500)}
function api(u,b){var o=b===undefined?{}:{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(b)};
 return fetch(u,o).then(function(r){return r.json().then(function(d){return{ok:r.ok,data:d}})})}
function count(id,to){var e=$(id),n=0,s=Math.max(1,Math.ceil(to/50));var iv=setInterval(function(){n+=s;if(n>=to){n=to;clearInterval(iv)}e.textContent=n},25)}

// So'z almashinuvi
var W=["dasturchi","dizayner","marketolog","buxgalter","menejer"],wi=0;
setInterval(function(){wi=(wi+1)%W.length;var e=$("word");e.style.opacity=0;setTimeout(function(){e.textContent=W[wi];e.style.opacity=1},300)},2200);
$("word").style.transition="opacity .3s";

function cats(){var s={};JOBS.forEach(function(j){(j.tags||"").split(",").forEach(function(t){t=t.trim();if(t)s[t]=1})});
 var h='<button class="'+(CAT?"":"on")+'" data-cat="">Hammasi</button>';
 Object.keys(s).forEach(function(t){h+='<button class="'+(CAT===t?"on":"")+'" data-cat="'+esc(t)+'">'+esc(t)+"</button>"});$("cats").innerHTML=h}
function renderJobs(){
 var q=$("q").value.toLowerCase(),h="";
 JOBS.filter(function(j){return(j.title+j.company+j.city+j.tags).toLowerCase().indexOf(q)>-1&&(!CAT||(j.tags||"").indexOf(CAT)>-1)}).forEach(function(j,i){
  var d=APPLIED.indexOf(j.id)>-1;
  var tg=(j.tags||"").split(",").filter(Boolean).map(function(t){return'<span class="tag">'+esc(t.trim())+"</span>"}).join("");
  h+='<div class="job" style="animation-delay:'+i*.08+'s"><h3>'+esc(j.title)+"</h3><small>🏢 "+esc(j.company)+" · 📍 "+esc(j.city)+"</small><div>"+tg+'</div><div class="price">'+esc(j.salary)+'</div><br><button class="'+(d?"done":"")+'" data-job="'+j.id+'">'+(d?"Ariza yuborilgan ✓":"Ariza yuborish")+"</button></div>"});
 $("jobs").innerHTML=h||'<p class="empty">Hech narsa topilmadi</p>'}
function renderNav(){$("auth").innerHTML=USER?"Salom, <b>"+esc(USER.name||USER.login)+'</b> <button class="ghost" id="outBtn">Chiqish</button>':'<button id="inBtn">Kirish</button>'}
function loadMe(){return api("/api/me").then(function(r){USER=r.data.user;APPLIED=r.data.applied||[];renderNav();renderJobs()})}
function openM(){$("m").classList.add("open")}function closeM(){$("m").classList.remove("open")}
function tab(n){$("p1").style.display=n===1?"":"none";$("p2").style.display=n===2?"":"none";$("t1").className=n===1?"":"ghost";$("t2").className=n===2?"":"ghost"}

document.addEventListener("click",function(e){var t=e.target;
 if(t.id==="m")closeM();if(t.id==="inBtn"){tab(1);openM()}
 if(t.id==="outBtn")api("/api/logout",{}).then(function(){USER=null;APPLIED=[];renderNav();renderJobs()});
 if(t.dataset&&t.dataset.tab)tab(Number(t.dataset.tab));
 if(t.dataset&&t.dataset.cat!==undefined&&t.parentNode.id==="cats"){CAT=t.dataset.cat;cats();renderJobs()}
 if(t.parentNode&&t.parentNode.id==="sugg"){$("chatInput").value=t.textContent;sendChat()}
 if(t.dataset&&t.dataset.job){if(!USER){tab(1);openM();return}var id=Number(t.dataset.job);
  api("/api/apply",{job_id:id}).then(function(r){if(r.ok){if(APPLIED.indexOf(id)<0)APPLIED.push(id);renderJobs();toast(r.data.new?"Ariza yuborildi! 🎉":"Avval yuborgansiz")}else toast(r.data.error||"Xatolik")})}});
$("q").addEventListener("input",renderJobs);
$("loginBtn").addEventListener("click",function(){api("/api/login",{login:$("lg").value,password:$("pw").value}).then(function(r){
 if(r.ok){$("msg").textContent="";$("pw").value="";closeM();loadMe();toast("Xush kelibsiz! 👋")}else $("msg").textContent=r.data.error||"Xatolik"})});
$("pw").addEventListener("keydown",function(e){if(e.key==="Enter")$("loginBtn").click()});

// Gemini chat
function bubble(t,w){var d=document.createElement("div");d.className="bub "+w;d.textContent=t;$("chatLog").appendChild(d);$("chatLog").scrollTop=1e9;return d}
function sendChat(){var m=$("chatInput").value.trim();if(!m)return;$("chatInput").value="";bubble(m,"me");
 var w=bubble("","ai");w.innerHTML='<span class="dots"><span></span><span></span><span></span></span>';
 api("/api/chat",{message:m,history:HISTORY}).then(function(r){
  w.textContent=r.data.reply||"Xatolik";
  if(r.data.debug){var s=document.createElement("small");s.textContent="⚠ "+r.data.debug;w.appendChild(s)}
  else{HISTORY.push({role:"user",text:m},{role:"model",text:w.textContent});HISTORY=HISTORY.slice(-10)}
 }).catch(function(){w.textContent="Server bilan aloqa yo‘q. Terminalda dastur ishlayotganini tekshiring."})}
$("chatSend").addEventListener("click",sendChat);
$("chatInput").addEventListener("keydown",function(e){if(e.key==="Enter")sendChat()});
bubble("Salom! 👋 Men Gemini AI karyera yordamchisiman. Rezyume, suhbat yoki kasb tanlash haqida so‘rang.","ai");

// Scroll animatsiya
var io=new IntersectionObserver(function(en){en.forEach(function(x){if(x.isIntersecting)x.target.classList.add("in")})},{threshold:.15});
document.querySelectorAll(".rv").forEach(function(el){io.observe(el)});

api("/api/config").then(function(r){var u=r.data.bot;$("botlink").href=u?"https://t.me/"+u:"#";
 count("c1",r.data.stats.jobs);count("c2",r.data.stats.companies);count("c3",r.data.stats.users)});
api("/api/jobs").then(function(r){JOBS=r.data;cats();renderComps();loadMe()});

function renderComps(){
 var m={};JOBS.forEach(function(x){if(!m[x.company])m[x.company]={n:0,city:x.city};m[x.company].n++});
 $("comps").innerHTML=Object.keys(m).map(function(k){
  return'<div class="co" data-co="'+esc(k)+'"><div class="av">'+esc(k.charAt(0).toUpperCase())+'</div><div><b>'+esc(k)+'</b><small>📍 '+esc(m[k].city)+' · '+m[k].n+' vakansiya</small></div></div>'}).join("")}
document.addEventListener("click",function(e){
 var t=e.target,co=t.closest?t.closest("[data-co]"):null;
 if(co){CAT="";cats();$("q").value=co.dataset.co;renderJobs();$("vak").scrollIntoView({behavior:"smooth"});toast(co.dataset.co+" vakansiyalari")}
 if(t.parentNode&&t.parentNode.id==="cats"&&t.dataset.cat===""){$("q").value="";renderJobs()}
});
