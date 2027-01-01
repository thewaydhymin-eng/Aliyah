
(function(){
  var T = {
    en:{label:"Aliyah of the Day", now:"Do this now", go:"Open WhatsApp with this message", share:"Share today’s Aliyah", perma:"Permanent link and archive", start:"Start", done:"Three minutes. Amen.", read:"Read today’s Aliyah", days:["Sun","Mon","Tue","Wed","Thu","Fri","Shabbat"], ord:["1st","2nd","3rd","4th","5th","6th","7th"], aliyah:"Aliyah",
        action:"Action", aod:"Action of the Day", remember:"Take this with you", deeper:"Haftarah & Brit Chadashah", none:"The next Aliyah is on its way.", tg:"Join us on Telegram", wa:"Join the WhatsApp group",
        months:["January","February","March","April","May","June","July","August","September","October","November","December"], wd:["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Shabbat"]},
    af:{label:"Aliyah van die Dag", now:"Doen dit nou", go:"Maak WhatsApp oop met hierdie boodskap", share:"Deel vandag se Aliyah", perma:"Permanente skakel en argief", start:"Begin", done:"Drie minute. Amen.", read:"Lees vandag se Aliyah", days:["Son","Ma","Di","Wo","Do","Vr","Shabbat"], ord:["1ste","2de","3de","4de","5de","6de","7de"], aliyah:"Aliyah",
        action:"Aksie", aod:"Aksie van die Dag", remember:"Neem dit saam", deeper:"Haftarah & Brit Chadashah", none:"Die volgende Aliyah is op pad.", tg:"Sluit aan by Telegram", wa:"Sluit aan by die WhatsApp-groep",
        months:["Januarie","Februarie","Maart","April","Mei","Junie","Julie","Augustus","September","Oktober","November","Desember"], wd:["Sondag","Maandag","Dinsdag","Woensdag","Donderdag","Vrydag","Shabbat"]}
  };
  function $(id){return document.getElementById(id);}
  function esc(s){return String(s||"").replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c];});}
  // today's date in South Africa
  var today; try{ today = new Intl.DateTimeFormat("en-CA",{timeZone:"Africa/Johannesburg"}).format(new Date()); }catch(e){ today = new Date().toISOString().slice(0,10); }
  var live = ALIYOT.filter(function(a){return a && a.date <= today;}).sort(function(a,b){return a.date<b.date?-1:1;});
  var lang = "en"; try{ lang = localStorage.getItem("tw-lang") || "en"; }catch(e){}
  var current = live.length ? live[live.length-1] : null;

  function fmt(d,L){ var p=d.split("-"), dt=new Date(Date.UTC(+p[0],+p[1]-1,+p[2])); return T[L].wd[dt.getUTCDay()]+" "+(+p[2])+" "+T[L].months[+p[1]-1]+" "+p[0]; }

  // Hebrew names for the header; add the coming Parashot here as the year goes on
  var HEB={"Bereshit": "בְּרֵאשִׁית", "Noach": "נֹחַ", "Lech Lecha": "לֶךְ־לְךָ", "Vayera": "וַיֵּרָא", "Chayey Sarah": "חַיֵּי שָׂרָה", "Chayei Sarah": "חַיֵּי שָׂרָה", "Toldot": "תּוֹלְדֹת", "Vayetze": "וַיֵּצֵא", "Vayishlach": "וַיִּשְׁלַח", "Vayeshev": "וַיֵּשֶׁב", "Miketz": "מִקֵּץ", "Vayigash": "וַיִּגַּשׁ", "Vayechi": "וַיְחִי", "Shemot": "שְׁמוֹת", "Va’eira": "וָאֵרָא", "Bo": "בֹּא", "Beshalach": "בְּשַׁלַּח", "Yitro": "יִתְרוֹ", "Mishpatim": "מִשְׁפָּטִים", "Terumah": "תְּרוּמָה", "Tetzaveh": "תְּצַוֶּה", "Ki Tisa": "כִּי תִשָּׂא"};
  var MEAN={"Vayechi":["And He Lived","En Hy Het Geleef"],"Shemot":["Names","Name"],"Va’eira":["And I Appeared","En Ek Het Verskyn"],"Bo":["Come","Kom"],"Beshalach":["When He Let Go","Toe Hy Laat Gaan"]};
  var BOOK={"Bereishit":"Genesis","Bereshit":"Genesis","Shemot":"Exodus","Vayikra":"Leviticus","Bamidbar":"Numbers","Devarim":"Deuteronomy"};
  var tick=0;
  function mm(n){return Math.floor(n/60)+":"+("0"+n%60).slice(-2);}
  function torah(ref){ var m=/^(\S+) (\d+):(\d+)–(?:(\d+):)?(\d+)$/.exec(ref); return m&&BOOK[m[1]]?"https://www.sefaria.org/"+BOOK[m[1]]+"."+m[2]+"."+m[3]+"-"+(m[4]?m[4]+".":"")+m[5]+"?lang=bi":""; }
  function A(u,t,x,k){ return '<a class="'+(k||"")+'" href="'+esc(u)+'" target="_blank" rel="noopener">'+t+(x||"")+'</a>'; }

  function render(){
    clearInterval(tick);
    var L=T[lang];
    $("tw-aliyah").lang=lang;
    $("tw-en").setAttribute("aria-pressed", lang==="en"); $("tw-af").setAttribute("aria-pressed", lang==="af");
    $("tw-tg").textContent = L.tg; $("tw-wa").textContent = L.wa;
    // each week may name its own header photo (`photo` in the week data)
    var ph=(BASE||"")+"/assets/photo/"+((current&&current.photo)||"tallit-web.webp"), im=$("tw-photo");
    if(im.getAttribute("src")!==ph) im.src=ph;
    im.className="tw-photo"+(current&&current.photo?" wide":"");
    var wk = $("tw-week"); wk.innerHTML="";
    for(var i=1;i<=7;i++){
      var hit = current && live.filter(function(a){return a.parashah===current.parashah && a.aliyah===i;})[0];
      var b=document.createElement("button"); b.type="button"; b.className="tw-day";
      b.innerHTML=i+"<small>"+L.days[i-1]+"</small>";
      b.setAttribute("aria-label", L.ord[i-1]+" "+L.aliyah);
      if(!hit){ b.disabled=true; } else { (function(a){ b.onclick=function(){ current=a; render(); }; })(hit); }
      if(hit && hit===current) b.setAttribute("aria-current","true");
      wk.appendChild(b);
    }
    var card=$("tw-card");
    if(!current){ card.innerHTML='<p class="tw-empty">'+L.none+'</p>'; return; }
    var c=current[lang]||current.en, h="", mean=MEAN[current.parashah], p=current.parashah;
    $("tw-heb").textContent=HEB[p]||""; $("tw-name").textContent=mean?p+": "+mean[lang==="af"?1:0]:"Parashat "+p;
    $("tw-date").textContent=L.label+" · "+fmt(current.date,lang);
    h+='<div class="tw-in"><p class="tw-ref">Parashat '+esc(p)+' '+esc(current.year)+' · '+L.ord[current.aliyah-1]+' '+L.aliyah+' · '+esc(current.ref)+'</p>';
    if(c.blessing) h+='<p class="tw-bless">'+esc(c.blessing)+'</p>';
    h+='<h2 class="tw-hook">'+esc(c.hook)+'</h2><div class="tw-read"><p>'+esc(c.summary)+'</p><div>';
    var tu=torah(current.ref), hf=current.haftarah, br=current.brit;
    if(tu) h+=A(tu,'<b>'+L.read+'</b>','<span>'+esc(current.ref)+'</span>');
    if(hf) h+=A(hf.url,'<b>Haftarah</b>','<span>'+esc(hf.ref)+'</span>');
    if(br) h+=A(br.url,'<b>Brit Chadashah</b>','<span>'+esc(br[lang]||br.en)+'</span>');
    h+='</div></div>';
    (c.questions||[]).forEach(function(q){
      h+='<section class="tw-q"><div><h3>'+esc(q.q)+'</h3>'+(q.ref?'<small>'+esc(q.ref)+'</small>':'')+'</div><div>';
      if(q.now) h+='<p class="tw-now">'+esc(q.now)+'</p>';
      if(q.answer) h+='<p>'+esc(q.answer)+'</p>';
      (q.key||[]).forEach(function(k){ h+='<p class="tw-key">'+esc(k)+'</p>'; });
      if(q.action) h+='<p class="tw-act"><b>'+L.action+':</b> '+esc(q.action)+(q.detail?' '+esc(q.detail):'')+'</p>';
      h+='</div></section>';
    });
    if(c.deeper) h+='<div class="tw-deep"><h3>'+esc(L.deeper)+'</h3><p>'+esc(c.deeper)+'</p></div>';
    h+='</div><div class="tw-end"><div class="tw-in"><p class="tw-lab">'+(c.doNow?L.now:L.aod)+'</p><p class="tw-do">'+esc(c.doNow||c.actionOfDay)+'</p>';
    if(c.message) h+='<p class="tw-msg">'+esc(c.message)+'</p>'+A("https://wa.me/?text="+encodeURIComponent(c.message),L.go,"","tw-btn");
    if(c.say) h+='<p class="tw-say">“'+esc(c.say)+'”</p>';
    if(c.timer) h+='<button type="button" class="tw-btn tw-tm" id="tw-tm">'+L.start+' '+mm(c.timer)+'</button>';
    if(c.after||c.closing) h+='<p class="tw-after">'+esc(c.after||c.closing)+'</p>';
    var slug=(BASE||'')+'/'+current.year+'/'+String(p).toLowerCase().replace(/[^a-z0-9]+/g,'-')+'/'+current.aliyah+'/';
    var ld=(c.questions||[])[current.lead==null?4:current.lead];
    h+='<p class="tw-more">'+(current.quiet?'':A("https://wa.me/?text="+encodeURIComponent('*'+c.hook+'*\n\nParashat '+p+' · '+current.ref+(ld?'\n\n'+ld.q:'')+'\n\nhttps://thewayderech.co.za/aliyah-a-day'),L.share))+A(slug+(lang==="af"?"#af":""),L.perma)+'</p></div></div>';
    card.innerHTML=h;
    if(c.timer) $("tw-tm").onclick=function(){
      var btn=this,end=Date.now()+c.timer*1000; btn.disabled=true; btn.textContent=mm(c.timer);
      try{ var x=new (window.AudioContext||window.webkitAudioContext)(),t=x.currentTime+c.timer,o=x.createOscillator(),g=x.createGain();
        o.frequency.value=440; g.gain.value=0; g.gain.setValueAtTime(.3,t); g.gain.linearRampToValueAtTime(0,t+3); o.connect(g); g.connect(x.destination); o.start(); o.stop(t+3); }catch(e){}
      tick=setInterval(function(){ var r=Math.max(0,Math.ceil((end-Date.now())/1000)); btn.textContent=r?mm(r):(c.timerDone||L.done); if(!r) clearInterval(tick); },250);
    };
  }
  function setLang(l){ lang=l; try{ localStorage.setItem("tw-lang", l); }catch(e){} render(); }
  $("tw-en").onclick=function(){setLang("en");}; $("tw-af").onclick=function(){setLang("af");};
  render();
})();
