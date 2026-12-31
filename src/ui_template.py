r"""
Moduł: ui_template.py
Opis: Szablon interfejsu użytkownika z wyrównaną siatką lotnisk i kalendarza,
      przyciskiem czyszczenia kierunku (X) oraz dwoma niezależnymi przełącznikami języka.
r"""
import json
from datetime import date
from config import KIERUNKI_Z_LOTNISKA
from geo_data import LOTNISKA_LISTA
from emergency_kit import generuj_tryb_awaryjny_i_waluty_html
from travel_assistant import UI_TLUMACZENIA, generuj_panel_asystenta_html, generuj_tlumacz_na_zywo_html

def opcje_miesiecy_html():
    """Dokumentacja funkcji opcje_miesiecy_html."""
    d = date.today()
    nazwy = ["Sty","Lut","Mar","Kwi","Maj","Cze","Lip","Sie","Wrz","Paź","Lis","Gru"]
    return "".join([
        f"<label class='chk-grid'><input type='checkbox' value='{d.year+(d.month+i-1)//12}-{(d.month+i-1)%12+1:02d}' class='m-item' onchange='setMMode(\"CUSTOM\")'><span>{nazwy[(d.month+i-1)%12]} {d.year+(d.month+i-1)//12}</span></label>"
        for i in range(18)
    ])


def pobierz_pasek_i_skrypt_filtrow(statyczny=False):
    """Dokumentacja funkcji pobierz_pasek_i_skrypt_filtrow."""
    disp = "flex" if statyczny else "none"
    hist_btn = "" if statyczny else "<button type='button' class='pill' onclick='pokazHistorie(this)'>📚 Historia</button>"
    html_bar = f"""<div id='tabBar' style='display:{disp};gap:6px;flex-wrap:wrap;margin-bottom:10px;align-items:center'>
  <button type='button' class='pill active' onclick='filtrujSekcje("ALL",this)'>📋 Wszystkie</button>
  <button type='button' class='pill' onclick='filtrujSekcje("DLUGIE",this)'>✈️ 3-4 dni</button>
  <button type='button' class='pill' onclick='filtrujSekcje("CB",this)'>⚡ City Break</button>
  <button type='button' class='pill' onclick='filtrujSekcje("ROBOCZE",this)'>🔥 Robocze</button>
  <button type='button' class='pill' onclick='filtrujSekcje("WAK",this)'>🌴 Urlop</button>
  {hist_btn}
  <div style='width:100%;display:flex;flex-wrap:wrap;gap:6px;align-items:center;background:#0d1117;border:1px solid #30363d;padding:6px 8px;border-radius:10px;margin-top:4px'>
    <label class='chk-grid' style='margin:0;padding:4px 7px'><input type='checkbox' id='fErrFare' onchange='zastosujWidok()'><span>🔥 Błąd taryfowy (-35%)</span></label>
    <label class='chk-grid' style='margin:0;padding:4px 7px'><input type='checkbox' id='fFav' onchange='zastosujWidok()'><span>⭐ Ulubione</span><span onclick='event.preventDefault();pokazOpisOpcji("fav")' style='color:#58a6ff;font-weight:bold;padding:0 4px'>ℹ️</span></label><button type='button' class='pill' style='padding:4px 8px;font-size:0.74rem' onclick='porownajUlubione()'>📊 Porównaj ⭐</button><button type='button' class='pill' style='padding:4px 8px;font-size:0.74rem' onclick='pokazMojeZwiedzanie()'>🗺️ Moje Zwiedzanie</button><button type='button' class='pill' style='padding:4px 8px;font-size:0.74rem' onclick='uruchomAudytUI()'>🧪 Audyt danych</button>
    <label class='chk-grid' style='margin:0;padding:4px 7px'><input type='checkbox' id='fBagaz' onchange='zastosujWidok()'><span>🧳 +Bagaż (140 zł)</span><span onclick='event.preventDefault();pokazOpisOpcji("bag")' style='color:#58a6ff;font-weight:bold;padding:0 4px'>ℹ️</span></label>
    <label class='chk-grid' style='margin:0;padding:4px 7px'><input type='checkbox' id='fMaxPobyt' onchange='zastosujWidok()'><span>⏳ 1 najdłuższy/okres</span><span onclick='event.preventDefault();pokazOpisOpcji("max")' style='color:#58a6ff;font-weight:bold;padding:0 4px'>ℹ️</span></label>
    <label class='chk-grid' style='margin:0;padding:4px 7px'><input type='checkbox' id='fBezKol' onchange='zastosujWidok()'><span>✅ Bez kolizji</span><span onclick='event.preventDefault();pokazOpisOpcji("kol")' style='color:#58a6ff;font-weight:bold;padding:0 4px'>ℹ️</span></label>
    <label class='chk-grid' style='margin:0;padding:4px 7px'><input type='checkbox' id='fLoty' checked onchange='zastosujWidok()'><span>✈️ Loty</span><span onclick='event.preventDefault();pokazOpisOpcji("lot")' style='color:#58a6ff;font-weight:bold;padding:0 4px'>ℹ️</span></label>
    <label class='chk-grid' style='margin:0;padding:4px 7px'><input type='checkbox' id='fLad' checked onchange='zastosujWidok()'><span>🚆 Lądowe</span><span onclick='event.preventDefault();pokazOpisOpcji("lad")' style='color:#58a6ff;font-weight:bold;padding:0 4px'>ℹ️</span></label>
    <select id='sortSelect' onchange='zastosujWidok()' style='width:auto;margin:0;padding:5px 8px;font-size:0.76rem;border-radius:8px'>
      <option value='cena_asc'>💰 Najtańsze</option>
      <option value='cena_desc'>💎 Najdroższe</option>
      <option value='data_asc'>📅 Data: najbliższe</option>
      <option value='data_desc'>📅 Data: najdalsze</option>
      <option value='pobyt_desc'>⏳ Pobyt: najdłuższy</option>
      <option value='miasto'>🌍 Miasto A-Z</option>
    </select><span onclick='pokazOpisOpcji("sort")' style='color:#58a6ff;font-weight:bold;cursor:pointer;padding:4px'>ℹ️</span><input id='fMaxBudzet' type='number' placeholder='🎚️ Max budżet całk. (zł)' oninput='zastosujWidok()' style='width:145px;margin:0;padding:5px 7px;font-size:0.75rem'><span onclick='pokazOpisOpcji("bud")' style='color:#58a6ff;font-weight:bold;cursor:pointer;padding:4px'>ℹ️</span>
    <div id='flagBar' style='width:100%;display:flex;flex-wrap:wrap;gap:5px;margin-top:4px'></div><div id='zwiedzanieBox' style='display:none;width:100%;background:#161b22;padding:8px;border-radius:8px;border:1px solid #58a6ff;margin-top:4px'></div><div id='porownajBox' style='display:none;width:100%;overflow-x:auto;background:#161b22;padding:8px;border-radius:8px;border:1px solid #ffd166;margin-top:4px'></div><div id='opisOpcjiBox' style='display:none;width:100%;font-size:0.75rem;color:#74c69d;background:#161b22;padding:6px 8px;border-radius:6px;border-left:3px solid #58a6ff'></div>
  </div>
</div>"""
    js_bar = """window.pobierzZwiedzone=function(){return JSON.parse(localStorage.getItem('skaner_zwiedzone')||'{}');};
window.oznaczZwiedzone=function(chk,miasto,aid){let z=pobierzZwiedzone();z[miasto]=z[miasto]||[];if(chk.checked){if(!z[miasto].includes(aid))z[miasto].push(aid);}else{z[miasto]=z[miasto].filter(x=>x!==aid);}localStorage.setItem('skaner_zwiedzone',JSON.stringify(z));odswiezPlanZwiedzania();};
window.nowePropozycjeZwiedzania=function(btn){let box=btn.closest('div[data-kat]');if(!box)return;box.dataset.showAll='0';let vb=box.querySelector('button[onclick*="pokazZwiedzoneToggle"]');if(vb)vb.innerText='👁️ Zwiedzone';odswiezPlanZwiedzania();};
window.pokazZwiedzoneToggle=function(btn){let box=btn.closest('div[data-kat]');if(!box)return;box.dataset.showAll=(box.dataset.showAll==='1'?'0':'1');btn.innerText=(box.dataset.showAll==='1'?'🙈 Ukryj zwiedzone':'👁️ Pokaż zwiedzone');odswiezPlanZwiedzania();};
window.odswiezPlanZwiedzania=function(){let z=pobierzZwiedzone();document.querySelectorAll('div[data-kat]').forEach(box=>{let m=box.dataset.miasto||'',ile=parseInt(box.dataset.ile||'3'),showAll=box.dataset.showAll==='1',odw=z[m]||[],pokazano=0;box.querySelectorAll('.atr-item').forEach(li=>{let aid=li.dataset.aid,isDone=odw.includes(aid),chk=li.querySelector('.atr-chk');if(chk)chk.checked=isDone;li.style.opacity=isDone?'0.55':'1';li.style.textDecoration=isDone?'line-through':'none';if(isDone){li.style.display=showAll?'block':'none';}else if(pokazano<ile){li.style.display='block';pokazano++;}else{li.style.display=showAll?'block':'none';}});});};
window.otworzTraseSzpilki=function(el){let box=el.closest('div[data-kat]');if(!box)return;let z=pobierzZwiedzone(),m=box.dataset.miasto||'',odw=z[m]||[];let pts=[...box.querySelectorAll('.atr-item')].filter(li=>!odw.includes(li.dataset.aid)).slice(0,parseInt(box.dataset.ile||'3')).map(li=>li.dataset.gps);if(!pts.length)pts=[...box.querySelectorAll('.atr-item')].map(li=>li.dataset.gps);let st=box.dataset.start||pts[0],dest=pts[pts.length-1],wps=(box.dataset.start?pts.slice(0,-1):pts.slice(1,-1)).join('|'),tm=box.dataset.tryb||'walking';let q='api=1&origin='+encodeURIComponent(st)+'&destination='+encodeURIComponent(dest)+(wps?'&waypoints='+encodeURIComponent(wps):'')+'&travelmode='+tm;let h='https://www.google.'+'com/maps/dir/?'+q;if(/Android/i.test(navigator.userAgent)){window.location.href='intent://www.google.'+'com/maps/dir/?'+q+'#Intent;scheme=https;package=com.google.android.apps.maps;S.browser_fallback_url='+encodeURIComponent(h)+';end';}else{window.open(h,'_blank');}};
window.przeliczWalute=function(){let kw=parseFloat(document.getElementById('walKwota')?.value||0),kr=parseFloat(document.getElementById('walKurs')?.value||4.3),el=document.getElementById('walWynik');if(el)el.innerText=(kw*kr).toFixed(2)+' zł';};
window.udostepnijOferte=function(btn){let k=btn.closest('.row-box');if(!k)return;let cel=k.querySelectorAll('b')[1]?.innerText||'',dt=(k.innerText.match(/(20[0-9]{2}-[0-9]{2}-[0-9]{2} [/] 20[0-9]{2}-[0-9]{2}-[0-9]{2})/)||[''])[0],cena=k.querySelector('div[style*="text-align:right"] b')?.innerText||'',czas=k.querySelector('div[style*="text-align:right"] div')?.innerText||'',pog=k.querySelector('span[style*="border-radius:10px"]')?.innerText||'',lk=k.querySelector('a.btn')?.href||'';let txt='✈️ Wyjazd: '+cel+' | Termin: '+dt+' | Koszt: '+cena+' ('+czas+') | Pogoda: '+pog+' | Bilety: '+lk;if(navigator.share){navigator.share({title:'Wyjazd: '+cel,text:txt}).catch(()=>{});}else if(navigator.clipboard){navigator.clipboard.writeText(txt);alert('📋 Skopiowano podsumowanie wyjazdu!');}else{prompt('Skopiuj opis:',txt);}};
window.uruchomAudytUI=async function(){let box=document.getElementById('zwiedzanieBox');if(!box)return;if(box.dataset.mode==='audyt'&&box.style.display==='block'){box.style.display='none';box.dataset.mode='';return;}box.style.display='block';box.dataset.mode='audyt';box.innerHTML='⏳ Trwa weryfikacja kalendarza 4/4, fizyki czasu i cen...';try{let r=await(await fetch('/api/audyt')).json();box.innerHTML=`<div style='display:flex;justify-content:space-between;margin-bottom:6px'><b>🛡️ Wynik Audytu Prawdziwości:</b><button type='button' class='btn-x' style='padding:2px 7px' onclick="document.getElementById('zwiedzanieBox').style.display='none'">✕</button></div><div style='font-size:0.78rem;line-height:1.5'>${r.html}</div>`;}catch(e){box.innerHTML='ℹ️ Tryb statyczny (GitHub Pages): użyj komendy <b>/audyt</b> w Telegramie, aby wykonać kontrolę live API.';}};
window.pokazMojeZwiedzanie=function(){let box=document.getElementById('zwiedzanieBox');if(!box)return;if(box.style.display==='block'){box.style.display='none';return;}let z=pobierzZwiedzone(),miasta=Object.keys(z).filter(m=>z[m]&&z[m].length);box.style.display='block';if(!miasta.length){box.innerHTML='🗺️ <b>Moje Zwiedzanie:</b> Nie odhaczyłeś jeszcze żadnej atrakcji. Rozwiń dowolną ofertę i zaznacz ☑️ odwiedzone punkty — zapiszą się tutaj na stałe!';return;}let h=miasta.map(m=>`<div style='padding:4px 0;border-bottom:1px solid #30363d;display:flex;justify-content:space-between;align-items:center'><span>📍 <b>${m}</b>: zwiedzono <b>${z[m].length}</b> pkt (kolejne czekają na liście)</span><button type='button' class='btn-x' style='padding:2px 6px;font-size:0.7rem' onclick="let z=pobierzZwiedzone();delete z['${m}'];localStorage.setItem('skaner_zwiedzone',JSON.stringify(z));odswiezPlanZwiedzania();pokazMojeZwiedzanie();">Resetuj</button></div>`).join('');box.innerHTML=`<div style='display:flex;justify-content:space-between;margin-bottom:6px'><b>🗺️ Historia mojego zwiedzania (${miasta.length} miast):</b><button type='button' class='btn-x' style='padding:2px 7px' onclick="document.getElementById('zwiedzanieBox').style.display='none'">✕</button></div>`+h;};
window.zmienPlanZwiedzania=function(uid,kat,btn){btn.parentElement.querySelectorAll('.pill').forEach(b=>b.classList.remove('active'));btn.classList.add('active');document.querySelectorAll('.plan-kat-'+uid).forEach(d=>{d.style.display=(d.getAttribute('data-kat')===kat)?'block':'none';});};window.porownajUlubione=function(){let box=document.getElementById('porownajBox');if(!box)return;if(box.style.display==='block'){box.style.display='none';return;}let favs=JSON.parse(localStorage.getItem('skaner_favs')||'[]');let karty=[...document.querySelectorAll('.row-box')].filter(k=>favs.includes(k.querySelector('.fav-btn')?.dataset.fav||''));if(!karty.length){box.style.display='block';box.innerHTML='⭐ Najpierw oznacz gwiazdką (☆) minimum 1–2 oferty na kartach poniżej, aby je porównać.';return;}let rows=karty.map(k=>{let cel=k.querySelectorAll('b')[1]?.innerText||'?';let dt=(k.innerText.match(/(20[0-9]{2}-[0-9]{2}-[0-9]{2} [/] 20[0-9]{2}-[0-9]{2}-[0-9]{2})/)||['?'])[0];let cena=k.querySelector('div[style*="text-align:right"] b')?.innerText||'?';let czas=k.querySelector('div[style*="text-align:right"] div')?.innerText||'?';let pog=(k.innerText.match(/[☀️🌤️⛅🧥]+ ~[-0-9]+°C/)||['-'])[0];let lk=k.querySelector('a.btn')?.href||'#';return `<tr><td style='padding:5px;border-bottom:1px solid #30363d'><b>${cel}</b></td><td style='padding:5px;border-bottom:1px solid #30363d'>${dt}</td><td style='padding:5px;border-bottom:1px solid #30363d;color:#74c69d'><b>${cena}</b></td><td style='padding:5px;border-bottom:1px solid #30363d'>${czas}</td><td style='padding:5px;border-bottom:1px solid #30363d'>${pog}</td><td style='padding:5px;border-bottom:1px solid #30363d'><a href='${lk}' target='_blank' style='color:#58a6ff'>Kup ↗</a></td></tr>`;}).join('');box.style.display='block';box.innerHTML=`<div style='display:flex;justify-content:space-between;margin-bottom:6px'><b>📊 Porównanie ulubionych (${karty.length}):</b><button type='button' class='btn-x' style='padding:2px 7px' onclick="document.getElementById('porownajBox').style.display='none'">✕</button></div><table style='width:100%;border-collapse:collapse;font-size:0.75rem'><thead><tr style='color:#8b949e;text-align:left'><th>Kierunek</th><th>Termin</th><th>Koszt</th><th>Pobyt</th><th>Pogoda</th><th>Link</th></tr></thead><tbody>${rows}</tbody></table>`;};window.pokazOpisOpcji=function(k){const op={fav:"⭐ Ulubione: Pokazuje wyłącznie wyjazdy oznaczone gwiazdką (☆) na kartach.",bag:"🧳 +Bagaż (140 zł): Dolicza szacowany koszt bagażu kabinowego/10kg do każdego lotu.",max:"⏳ 1 najdłuższy/okres: Zostawia tylko 1 wariant z najdłuższym czasem na miejscu dla każdego miasta w danym wolnym okresie.",kol:"✅ Bez kolizji: Ukrywa terminy kolidujące z prywatnymi wydarzeniami w Shifterze lub Kalendarzu Google.",lot:"✈️ Loty: Pokazuje lub ukrywa połączenia lotnicze.",lad:"🚆 Lądowe: Pokazuje lub ukrywa pociągi i autobusy z Wrocławia.",sort:"🔃 Kolejność: Sortuje karty według ceny, daty wylotu, czasu pobytu lub miasta A-Z.",bud:"🎚️ Max budżet całk. (zł): Ukrywa wyjazdy, których pełny koszt (transport + noclegi + kieszonkowe) przekracza wpisaną kwotę."};let b=document.getElementById('opisOpcjiBox');if(!b)return;b.style.display=(b.dataset.cur===k&&b.style.display==='block')?'none':'block';b.dataset.cur=k;b.innerText=op[k]||'';};window.toggleFav=function(btn,id){let favs=JSON.parse(localStorage.getItem('skaner_favs')||'[]');let i=favs.indexOf(id);if(i>=0){favs.splice(i,1);btn.innerText='☆';btn.style.color='';}else{favs.push(id);btn.innerText='⭐';btn.style.color='#ffd166';}localStorage.setItem('skaner_favs',JSON.stringify(favs));zastosujWidok();};window.odswiezGwiazdki=function(){let favs=JSON.parse(localStorage.getItem('skaner_favs')||'[]');document.querySelectorAll('.fav-btn').forEach(b=>{let on=favs.includes(b.dataset.fav);b.innerText=on?'⭐':'☆';b.style.color=on?'#ffd166':'';});};window._wybranaFlaga='';
window.odswiezPasekFlag=function(cnt){let fb=document.getElementById('flagBar');if(!fb)return;const nazwy={'🇪🇸':'Hiszpania','🇮🇹':'Włochy','🇬🇧':'Wlk. Brytania','🇵🇹':'Portugalia','🇬🇷':'Grecja','🇫🇷':'Francja','🇩🇪':'Niemcy','🇳🇱':'Holandia','🇧🇪':'Belgia','🇱🇺':'Luksemburg','🇳🇴':'Norwegia','🇸🇪':'Szwecja','🇩🇰':'Dania','🇫🇮':'Finlandia','🇮🇸':'Islandia','🇮🇪':'Irlandia','🇲🇹':'Malta','🇨🇾':'Cypr','🇭🇷':'Chorwacja','🇸🇮':'Słowenia','🇧🇦':'Bośnia i Herc.','🇷🇸':'Serbia','🇲🇪':'Czarnogóra','🇦🇱':'Albania','🇲🇰':'Mac. Płn.','🇧🇬':'Bułgaria','🇷🇴':'Rumunia','🇲🇩':'Mołdawia','🇺🇦':'Ukraina','🇭🇺':'Węgry','🇦🇹':'Austria','🇨🇿':'Czechy','🇸🇰':'Słowacja','🇨🇭':'Szwajcaria','🇱🇻':'Łotwa','🇱🇹':'Litwa','🇪🇪':'Estonia','🇵🇱':'Polska','🇹🇷':'Turcja','🇬🇪':'Gruzja','🇦🇲':'Armenia','🇦🇿':'Azerbejdżan','🇲🇦':'Maroko','🇹🇳':'Tunezja','🇪🇬':'Egipt','🇮🇱':'Izrael','🇯🇴':'Jordania','🇦🇪':'ZEA'};cnt=cnt||{};let keys=Object.keys(cnt).sort((x,y)=>cnt[y]-cnt[x]);if(!keys.length){fb.innerHTML='';return;}let html=`<button type='button' class='pill ${!window._wybranaFlaga?'active':''}' style='padding:4px 8px;font-size:0.73rem' onclick="wybierzFlage('')">🌍 Wszystkie kraje</button>`;keys.forEach(fl=>{let act=(window._wybranaFlaga===fl)?'active':'';html+=`<button type='button' class='pill ${act}' style='padding:4px 8px;font-size:0.73rem' onclick="wybierzFlage('${fl}')">${fl} ${nazwy[fl]||''} (${cnt[fl]})</button>`;});fb.innerHTML=html;};
window.wybierzFlage=function(fl){window._wybranaFlaga=(window._wybranaFlaga===fl)?'':fl;zastosujWidok();};
window.zastosujWidok=function(){odswiezGwiazdki();odswiezPlanZwiedzania();let m=document.getElementById('sortSelect')?.value||'cena_asc',ofv=document.getElementById('fFav')?.checked||false,oef=document.getElementById('fErrFare')?.checked||false,obg=document.getElementById('fBagaz')?.checked||false,om=document.getElementById('fMaxPobyt')?.checked||false,nc=document.getElementById('fBezKol')?.checked||false,sl=document.getElementById('fLoty')?document.getElementById('fLoty').checked:true,sd=document.getElementById('fLad')?document.getElementById('fLad').checked:true,favs=JSON.parse(localStorage.getItem('skaner_favs')||'[]'),maxB=parseInt(document.getElementById('fMaxBudzet')?.value||0);let mp=k=>{let x=k.innerText.match(/~([0-9]+)h[ ]*([0-9]+)m/);if(x)return parseInt(x[1])*60+parseInt(x[2]);let d=k.innerText.match(/~([0-9]+)[ ]*dni/);return d?parseInt(d[1])*1440:0;},gd=k=>(k.innerText.match(/(20[0-9]{2}-[0-9]{2}-[0-9]{2})/)||['9999-99-99'])[1],gl=k=>(k.querySelectorAll('b')[1]?.innerText||'').trim(),gc=k=>{let b=k.querySelector('div[style*="text-align:right"] b');if(!b)return 99999;if(!b.dataset.base)b.dataset.base=parseInt(b.innerText)||0;let il=(k.dataset.kind==='land')||(!k.dataset.kind&&(k.querySelectorAll('b')[1]?.innerText||'').match(/Pociąg|Autobus/));let c=parseInt(b.dataset.base)+((obg&&!il)?140:0);b.innerText=c+' zł';return c;};let dostepneFlagi={},kandydaci=[];document.querySelectorAll('.sekcja-box').forEach(sec=>{let sekWid=(sec.style.display!=='none');let ks=[...sec.querySelectorAll('.row-box,.karta')];if(!ks.length)return;ks.forEach(k=>{gc(k);if(!k.dataset.flaga){let m=(k.querySelector('.row-main')?.innerHTML||'').match(/➔\\s*([^<\\s]+)/);k.dataset.flaga=m?m[1]:'';}});let bm={};if(om)ks.forEach(k=>{let dMs=Date.parse(gd(k))||0,kl=gl(k)+'_'+Math.floor(dMs/(5*86400000)),p=mp(k);if(!bm[kl]||p>bm[kl].p)bm[kl]={p,el:k};});let pr=ks[0].parentElement;ks.sort((a,b)=>m==='cena_desc'?gc(b)-gc(a):(m==='data_asc'?gd(a).localeCompare(gd(b)):(m==='data_desc'?gd(b).localeCompare(gd(a)):(m==='pobyt_desc'?mp(b)-mp(a):(m==='miasto'?gl(a).localeCompare(gl(b),'pl'):gc(a)-gc(b))))));ks.forEach(k=>{pr.appendChild(k);let il=(k.dataset.kind==='land')||(!k.dataset.kind&&(k.querySelectorAll('b')[1]?.innerText||'').match(/Pociąg|Autobus/));let fid=k.querySelector('.fav-btn')?.dataset.fav||'';let kl=gl(k)+'_'+Math.floor((Date.parse(gd(k))||0)/(5*86400000));let calkM=k.innerText.match(/wszystko wliczone\\): ~([0-9]+)/);let calkC=calkM?parseInt(calkM[1]):gc(k);let baseOk=((il&&sd)||(!il&&sl))&&(!nc||!k.innerText.includes('Kolizja'))&&(!ofv||favs.includes(fid))&&(!oef||((parseInt((k.innerText.match(/-([0-9]+)% vs/)||[0,0])[1])||0)>=35))&&(!om||(bm[kl]?.el===k))&&(!maxB||calkC<=maxB);if(sekWid&&baseOk&&k.dataset.flaga)dostepneFlagi[k.dataset.flaga]=(dostepneFlagi[k.dataset.flaga]||0)+1;kandydaci.push({k,baseOk});});});if(window._wybranaFlaga&&!dostepneFlagi[window._wybranaFlaga])window._wybranaFlaga='';kandydaci.forEach(({k,baseOk})=>{k.style.display=(baseOk&&(!window._wybranaFlaga||k.dataset.flaga===window._wybranaFlaga))?'':'none';});odswiezPasekFlag(dostepneFlagi);};
window.sortujKarty=window.zastosujWidok;

window.sprawdzIntegralnosciUI = function(){
    var bledy = [];
    var wymaganeFn = ['zastosujWidok','odswiezPasekFlag','wybierzFlage','filtrujSekcje','odswiezBudzet','toggleDet','pobierzICS'];
    wymaganeFn.forEach(function(fn){
        if(typeof window[fn] !== 'function') bledy.push('Brak funkcji: ' + fn);
    });
    var karty = document.querySelectorAll('.row-box');
    var fb = document.getElementById('flagBar');
    if(karty.length > 0 && fb && fb.querySelectorAll('button').length === 0){
        bledy.push('Pasek flag (#flagBar) jest pusty mimo obecności ' + karty.length + ' ofert!');
    }
    var bezFlagi = 0;
    karty.forEach(function(k){ if(!k.dataset.flaga) bezFlagi++; });
    if(bezFlagi > 0) bledy.push(bezFlagi + ' ofert nie ma przypisanej flagi kraju (data-flaga).');
    var ex = document.getElementById('watchdogBanner');
    if(bledy.length > 0){
        if(!ex){
            ex = document.createElement('div');
            ex.id = 'watchdogBanner';
            ex.style = 'background:#da3633;color:#fff;padding:8px 12px;font-size:0.78rem;font-weight:bold;position:sticky;top:0;z-index:9999;border-bottom:2px solid #ffd166';
            document.body.prepend(ex);
        }
        ex.innerHTML = '🚨 <b>Strażnik UI wykrył usterkę:</b> ' + bledy.join(' • ');
    } else if(ex){
        ex.remove();
    }
};
var _origZast = window.zastosujWidok;
window.zastosujWidok = function(){
    try { _origZast(); } catch(e) {
        var b = document.createElement('div');
        b.style = 'background:#da3633;color:#fff;padding:8px;font-weight:bold;position:fixed;top:0;left:0;right:0;z-index:9999';
        b.innerText = '🚨 Błąd w zastosujWidok(): ' + e.message;
        document.body.prepend(b);
    }
    window.sprawdzIntegralnosciUI();
};
"""
    return html_bar, js_bar

def buduj_strone_glowna():
    """Dokumentacja funkcji buduj_strone_glowna."""
    lot_html = "".join([
        f"<label class='chk-grid'><input type='checkbox' value='{k}' {'checked' if k=='WRO' else ''} onchange='setAirPreset(\"CUSTOM\");odswiezKierunki();policzKosztSkanu()'><span>{k} - {n}</span></label>"
        for k, n in LOTNISKA_LISTA
    ])
    pasek_html, _ = pobierz_pasek_i_skrypt_filtrow(False)
    return f"""<!DOCTYPE html><html lang='pl'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1.0'><title>Skaner Podróży Pro</title><style>
body{{background:radial-gradient(circle at top,#161b22,#090c10);color:#e6edf3;font-family:system-ui,-apple-system,sans-serif;margin:10px;}}
h1{{font-size:1.15rem;background:linear-gradient(90deg,#58a6ff,#74c69d);-webkit-background-clip:text;-webkit-text-fill-color:transparent;margin:0;}}
h2{{font-size:1rem;margin-top:20px;border-bottom:1px solid #30363d;padding-bottom:5px;}}
.panel{{background:rgba(22,27,34,0.88);backdrop-filter:blur(10px);border:1px solid #30363d;border-radius:14px;padding:12px;margin-bottom:14px;}}
.token-bar{{background:#0d1117;border:1px solid #30363d;border-radius:8px;padding:8px 10px;margin-bottom:10px;font-size:0.78rem;display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px;}}
.pill-row{{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 8px 0;}}
.pill{{background:#161b22;color:#c9d1d9;border:1px solid #30363d;padding:7px 11px;border-radius:8px;font-size:0.78rem;font-weight:bold;cursor:pointer;}}
.pill.active{{background:#238636;color:#fff;border-color:#2ea043;box-shadow:0 0 10px rgba(46,160,67,0.4);}}
details{{background:#0d1117;border:1px solid #30363d;border-radius:8px;padding:7px 10px;margin-bottom:10px;}}
summary{{font-size:0.78rem;color:#58a6ff;cursor:pointer;font-weight:bold;}}
.grid-check{{display:grid;grid-template-columns:repeat(auto-fill,minmax(145px,1fr));gap:6px;margin-top:8px;}}
.chk-grid{{background:#161b22;border:1px solid #30363d;padding:6px 8px;border-radius:6px;font-size:0.75rem;display:flex;align-items:center;gap:6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}}
.chk-grid input{{width:auto;margin:0;flex-shrink:0;}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:8px;margin-bottom:10px;}}
label{{font-size:0.73rem;color:#8b949e;display:block;margin-bottom:3px;}}
input,select{{width:100%;box-sizing:border-box;background:#0d1117;color:#fff;border:1px solid #30363d;padding:7px;border-radius:8px;font-size:0.82rem;}}
.dest-wrap{{display:flex;gap:4px;align-items:center;}}
.btn-x{{background:#30363d;color:#fff;border:none;border-radius:8px;padding:7px 10px;font-weight:bold;cursor:pointer;flex-shrink:0;}}
button.go{{background:linear-gradient(135deg,#238636,#2ea043);color:#fff;border:none;padding:10px 18px;border-radius:8px;font-weight:bold;cursor:pointer;font-size:0.85rem;}}
button.stop{{background:linear-gradient(135deg,#da3633,#f85149);color:#fff;border:none;padding:10px 16px;border-radius:8px;font-weight:bold;cursor:pointer;font-size:0.85rem;}}
button.sec{{background:#1f6feb;color:#fff;border:none;border-radius:6px;font-weight:bold;cursor:pointer;}}
.p-wrap{{background:#0d1117;border-radius:8px;height:10px;overflow:hidden;margin-top:8px;border:1px solid #30363d;}}
.p-fill{{background:linear-gradient(90deg,#1f6feb,#74c69d);height:100%;width:0%;transition:width 0.4s ease;}}
.card{{border-radius:12px;padding:10px;margin-bottom:12px;border:1px solid #30363d;}}
.row-box{{background:rgba(13,17,23,0.92);border:1px solid #21262d;border-radius:10px;padding:10px;margin-bottom:8px;}}
.row-main{{display:flex;justify-content:space-between;align-items:flex-start;gap:8px;}}
.det-box{{margin-top:8px;padding-top:8px;border-top:1px dashed #30363d;font-size:0.78rem;line-height:1.5;}}
.btn{{background:#238636;color:#fff;padding:5px 10px;border-radius:6px;text-decoration:none;font-weight:bold;font-size:0.75rem;display:inline-block;}}
.warn{{background:#ffd16622;color:#ffd166;padding:3px 6px;border-radius:5px;font-size:0.72rem;margin-top:4px;display:inline-block;}}
body.theme-cyber{{background:radial-gradient(circle at 20% 0%,#0b192c,#04070d 70%);color:#e0f7fa;}}
body.theme-cyber .panel{{background:rgba(10,22,40,0.85);border:1px solid #00e5ff44;}}
body.theme-cyber .boarding-pass{{background:linear-gradient(135deg,#0a1628,#070e1a);border:1px solid #00e5ff55;border-left:4px solid #00e5ff;}}
</style></head><body>
<div style="background:#0b0f17;border-bottom:1px solid #30363d;padding:6px 12px;display:flex;justify-content:space-between;align-items:center;font-family:system-ui,sans-serif"><a href="http://127.0.0.1:5050" style="background:#1f6feb;color:#fff;padding:4px 10px;border-radius:6px;text-decoration:none;font-size:12px;font-weight:700">⬅️ Pulpit :5050</a><span style="color:#64748b;font-size:11px">OMNIA ECOSYSTEM</span></div>
<div class='panel'>
  <div style='display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;flex-wrap:wrap'>
    <h1 id='uiTitle'>✈️🚆 Skaner Podróży Pro</h1>
    <div style='display:flex;gap:6px'>
      <select onchange='zmienStyl(this.value)' style='width:auto;padding:4px 6px;font-size:0.75rem'><option value=''>🌑 Klasyczny</option><option value='theme-cyber'>🌌 Cyberpunk</option></select>
      <select onchange='zmienJezykUI(this.value)' style='width:auto;padding:4px 6px;font-size:0.75rem'><option value='pl'>🇵🇱 PL</option><option value='en'>🇬🇧 EN</option><option value='it'>🇮🇹 IT</option><option value='es'>🇪🇸 ES</option><option value='de'>🇩🇪 DE</option></select>
    </div>
  </div>
  <div class='token-bar'>
    <span>🎟️ Pula: <b id='pulaEtykieta' style='color:#74c69d'>...</b></span>
    <label style='display:inline-flex;align-items:center;gap:4px;margin:0;color:#ffd166'><input type='checkbox' id='odblokujRezerwe' onchange='odswiezBudzet();policzKosztSkanu()' style='width:auto'> 🔓 Odblokuj rezerwę (160)</label>
  </div>
  <details style='margin-bottom:8px'><summary id='uiAssistBtn'>🗣️ Asystent Trasy & Rozmówki (Etapy 1-5)</summary>{generuj_tryb_awaryjny_i_waluty_html()}{generuj_tlumacz_na_zywo_html()}{generuj_panel_asystenta_html()}</details>
  <label id='lblAir'><b>1. Lotniska wylotu (Wrocław pierwszy):</b></label>
  <div class='pill-row' id='airPills'>
    <button type='button' id='pWro' class='pill active' onclick='setAirPreset("WRO",this)'>Tylko Wrocław (WRO)</button>
    <button type='button' id='pNear' class='pill' onclick='setAirPreset("NEAR",this)'>WRO + Berlin + Praga</button>
    <button type='button' id='pAllPl' class='pill' onclick='setAirPreset("ALLPL",this)'>Cała Polska (15)</button>
    <button type='button' class='pill' style='background:#7c3aed;color:#fff' onclick='setAirPreset("WRO",document.getElementById("pWro"));document.getElementById("tryb").value="2";startSkan();'>⚡ City-Break (WRO)</button>
  </div>
  <details><summary id='sumAir'>▼ Rozwiń pełną listę lotnisk</summary><div class='grid-check' id='lbox'>{lot_html}</div></details>
  <label id='lblTime'><b>2. Zakres czasu:</b></label>
  <div class='pill-row' id='mPills'>
    <button type='button' id='p3m' class='pill active' onclick='setMPreset("3M",this)'>Najbliższe 3 mies.</button>
    <button type='button' id='p6m' class='pill' onclick='setMPreset("6M",this)'>Najbliższe 6 mies.</button>
    <button type='button' id='p18m' class='pill' onclick='setMPreset("ALL",this)'>Cały horyzont (18m)</button>
  </div>
  <details><summary id='sumCal'>▼ Rozwiń kalendarz miesięcy</summary><div class='grid-check'>{opcje_miesiecy_html()}</div></details>
  <div class='grid'>
    <div><label id='lblMode'>Tryb wyjazdu</label><select id='tryb'><option value='3'>Wszystkie (3-4d + CB + Urlop)</option><option value='1'>Wyjazd 3-4 dni</option><option value='2'>City Break</option><option value='4'>Urlop (6-14 dni)</option></select></div>
    <div><label id='lblDest'>Miasto / Państwo</label><div class='dest-wrap'><input id='cel' list='kierunkiList' value='ALL'><button type='button' class='btn-x' onclick='wyczyscCel()'>✕</button></div><datalist id='kierunkiList'></datalist></div>
    <div><label id='lblStops'>Przesiadki lot</label><select id='stops'><option value='1'>Bezpośrednie</option><option value='2'>Max 1 przesiadka</option></select></div>
    <div><label>Budżet 3-4d (zł)</label><input id='max_w' type='number' value='450'></div>
    <div><label>Budżet CB (zł)</label><input id='max_cb' type='number' value='250'></div>
    <div><label>Budżet Robocze (zł)</label><input id='max_r' type='number' value='150'></div>
  </div>
  <div style='display:flex;flex-wrap:wrap;gap:8px;margin-bottom:10px'>
    <label class='chk-grid'><input type='checkbox' id='samoloty' checked onchange='policzKosztSkanu()'><span>✈️ Samoloty (API)</span></label>
    <label class='chk-grid'><input type='checkbox' id='pociagi' checked><span>🚆 Pociągi z WRO</span></label>
    <label class='chk-grid'><input type='checkbox' id='autobusy' checked><span>🚌 Autobusy z WRO</span></label>
  </div>
  <div id='kosztBox' style='background:#0d1117;border:1px solid #2ea043;border-radius:8px;padding:7px 10px;font-size:0.78rem;margin-bottom:10px'>🧮 Obliczam koszt...</div>
  <div style='display:flex;gap:8px'><button type='button' id='btnStartSkan' class='go' onclick='startSkan()'>🔍 Szukaj połączeń</button><button type='button' class='stop' onclick='stopSkan()'>⏹ Przerwij</button></div>
  <div class='p-wrap'><div id='pFill' class='p-fill'></div></div>
  <div id='stat' style='font-size:0.78rem;color:#8b949e;margin-top:6px'>Gotowy.</div>
</div>
{pasek_html}
<div id='histBox' class='panel' style='display:none;border-color:#58a6ff'></div>
<div id='wyniki'></div>
"""

def buduj_skrypt_js():
    """Dokumentacja funkcji buduj_skrypt_js."""
    return """<script>
const UI_LANG = """ + json.dumps(UI_TLUMACZENIA, ensure_ascii=False) + """;
const MAPA_KIER = """ + json.dumps(KIERUNKI_Z_LOTNISKA, ensure_ascii=False) + """;
let ostatniaWersja = -1, _tickBudzet = 0, mTryb = "3M";
function zmienStyl(cls){document.body.className=cls;}
function zmienJezykUI(lang){
  let t = UI_LANG[lang] || UI_LANG['pl'];
  document.getElementById('uiTitle').innerText = '✈️🚆 ' + t.title;
  document.getElementById('uiAssistBtn').innerText = t.assist_btn;
  document.getElementById('lblAir').innerHTML = '<b>' + t.lbl_air + '</b>';
  document.getElementById('pWro').innerText = t.p_wro;
  document.getElementById('pNear').innerText = t.p_near;
  document.getElementById('pAllPl').innerText = t.p_allpl;
  document.getElementById('sumAir').innerText = t.sum_air;
  document.getElementById('lblTime').innerHTML = '<b>' + t.lbl_time + '</b>';
  document.getElementById('p3m').innerText = t.p_3m;
  document.getElementById('p6m').innerText = t.p_6m;
  document.getElementById('p18m').innerText = t.p_18m;
  document.getElementById('sumCal').innerText = t.sum_cal;
  document.getElementById('lblMode').innerText = t.lbl_mode;
  document.getElementById('lblDest').innerText = t.lbl_dest;
  document.getElementById('lblStops').innerText = t.lbl_stops;
  document.getElementById('lblBus').innerText = t.lbl_bus;
  document.getElementById('btnStartSkan').innerText = t.search;
  document.querySelector('button.stop').innerText = t.stop;
}
function zmienJezykPomocy(lang){
  document.querySelectorAll('.lang-item').forEach(el => el.style.display = (el.getAttribute('data-lang') === lang) ? 'block' : 'none');
}
function wyczyscCel(){
  let el=document.getElementById('cel');el.value='';el.focus();if(typeof policzKosztSkanu==='function')policzKosztSkanu();
}
function sluchajRozmowy(kier){
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if(!SR) return alert('Twoja przeglądarka nie wspiera rozpoznawania mowy.');
  let obcy = document.getElementById('assistLangSel').value || 'en';
  let glosy = {'en':'en-US','it':'it-IT','es':'es-ES','de':'de-DE'};
  let rec = new SR(); rec.interimResults = false; rec.maxAlternatives = 1;
  rec.lang = (kier==='PL_TO_OBCY') ? 'pl-PL' : (glosy[obcy] || 'en-US');
  document.getElementById('liveChatBox').innerHTML = (kier==='PL_TO_OBCY') ? '🎙️ <b>Nagrywanie PL... Mów po polsku!</b>' : '🎙️ <b>Nagrywanie ' + obcy.toUpperCase() + '... Mów w języku obcym!</b>';
  rec.onresult = async (e) => {
    let tekst = e.results[0][0].transcript;
    let sl = (kier==='PL_TO_OBCY') ? 'pl' : obcy;
    let tl = (kier==='PL_TO_OBCY') ? obcy : 'pl';
    let r = await(await fetch('/tlumacz',{method:'POST',body:JSON.stringify({txt:tekst,sl:sl,tl:tl})})).json();
    document.getElementById('liveChatBox').innerHTML = `<div style='color:#8b949e;font-size:0.75rem'>Usłyszano: ${tekst}</div><div style='color:#74c69d;font-size:1rem;font-weight:bold;margin-top:3px'>${r.wynik}</div>`;
    mow(r.wynik, (kier==='PL_TO_OBCY') ? (glosy[obcy]||'en-US') : 'pl-PL');
  };
  rec.start();
}
function mow(txt, glos){
  if('speechSynthesis' in window){ window.speechSynthesis.cancel(); let u = new SpeechSynthesisUtterance(txt); u.lang = glos; u.rate = 0.92; window.speechSynthesis.speak(u); }
  else { alert(txt); }
}
function setAirPreset(mode, btn){
  if(mode==="CUSTOM"){document.querySelectorAll('#airPills .pill').forEach(b=>b.classList.remove('active'));return;}
  let wasAct = btn && btn.classList.contains('active');
  document.querySelectorAll('#airPills .pill').forEach(b=>b.classList.remove('active'));
  if(wasAct){document.querySelectorAll('#lbox input').forEach(e=>e.checked=false);}
  else{if(btn)btn.classList.add('active');document.querySelectorAll('#lbox input').forEach((e,i)=>e.checked=(mode==="WRO"?e.value==="WRO":(mode==="NEAR"?["WRO","BER","PRG"].includes(e.value):(i<15||e.value==="WRO"))));}
  odswiezKierunki();if(typeof policzKosztSkanu==='function')policzKosztSkanu();
}
function setMPreset(mode, btn){
  let wasAct = btn && btn.classList.contains('active');
  document.querySelectorAll('#mPills .pill').forEach(b=>b.classList.remove('active'));
  if(wasAct){
    mTryb = "CUSTOM";
    document.querySelectorAll('.m-item').forEach(el=>el.checked=false);
  }else{
    mTryb = mode;
    if(btn) btn.classList.add('active');
    document.querySelectorAll('.m-item').forEach((el,idx)=>el.checked=(mode==="3M"?idx<3:(mode==="6M"?idx<6:true)));
  }
  setTimeout(()=>{if(typeof policzKosztSkanu==='function')policzKosztSkanu();},30);
}
function setMMode(mode){mTryb=mode;document.querySelectorAll('#mPills .pill').forEach(b=>b.classList.remove('active'));if(typeof policzKosztSkanu==='function')policzKosztSkanu();}
function odswiezKierunki(){
  let wyb=[...document.querySelectorAll('#lbox input:checked')].map(e=>e.value), zbior=new Set(['ALL']);
  wyb.forEach(k=>(MAPA_KIER[k]||[]).forEach(c=>zbior.add(c)));
  document.getElementById('kierunkiList').innerHTML=[...zbior].map(c=>`<option value='${c}'>`).join('');
}
function toggleDet(id){let el=document.getElementById('det_'+id);el.style.display=el.style.display==='none'?'block':'none';}
async function dociagnijGodz(uid,st,kod,w,p,gw,gp,stops){
  let gBox=document.getElementById('godz_'+uid);
  gBox.dataset.prev=gBox.innerHTML;
  gBox.innerHTML='⏳ Pobieram świeży rozkład i przeliczam całą kartę...';
  let r=await(await fetch('/godz',{method:'POST',body:JSON.stringify({st,kod,w,p,gw,gp,stops})})).json();
  if(!r.ok){let prev=gBox.dataset.prev||'';gBox.innerHTML=prev+' <span style="color:#ffd166">(⚠️ Brak kursu bezpośredniego w Google Maps — sprawdź link przewoźnika ↗)</span>';return;}
  let cenaTxt=(r.cena!==undefined&&r.cena!==null)?` | <b style='color:#74c69d'>Bilet: ${r.cena} zł</b>`:'';
  let btnRefresh=` <button type='button' class='sec' style='padding:4px 8px;font-size:0.75rem;background:#d97706' onclick="dociagnijGodz('${uid}','${st}','${kod}','${w}','${p}','${gw}','${gp}',${stops})">🔄 Odśwież kurs (1 token)</button>`;
  gBox.innerHTML=`<b>🟢 TAM:</b> ${r.gt} &nbsp;|&nbsp; <b>POWRÓT:</b> ${r.gp}${cenaTxt}${btnRefresh}`;
  let karta=gBox.closest('.row-box');
  if(karta){
    let staraCena=parseInt(karta.querySelector('div[style*="text-align:right"] b')?.dataset.base||0);
    if(r.netto){
      let pobEl=karta.querySelector('div[style*="text-align:right"] div');
      if(pobEl)pobEl.innerText=r.netto;
    }
    if(r.cena){
      let cEl=karta.querySelector('div[style*="text-align:right"] b');
      if(cEl){cEl.dataset.base=r.cena;cEl.innerText=r.cena+' zł';}
    }
    karta.querySelectorAll('span').forEach(sp=>{
      if(sp.innerText.includes('Szacunek')||sp.innerText.includes('Cache')){
        sp.style.background='#1b4332';sp.style.color='#74c69d';sp.innerText='🟢 LIVE';
      }
    });
    let det=document.getElementById('det_'+uid);
    if(det){
      if(r.cena&&staraCena&&r.cena!==staraCena){
        let diff=r.cena-staraCena;
        det.innerHTML=det.innerHTML.replace(new RegExp('Bilet '+staraCena+' zł','g'),'Bilet '+r.cena+' zł')
          .replace(new RegExp('= <b>'+staraCena+' zł</b>','g'),'= <b>'+r.cena+' zł</b>')
          .replace(new RegExp('koszt: <b>'+staraCena+' zł','g'),'koszt: <b>'+r.cena+' zł');
        det.querySelectorAll('b').forEach(bEl=>{
          let m=bEl.innerText.match(/wszystko wliczone\\): ~(\\d+) zł/);
          if(m)bEl.innerText='Całkowity koszt wyjazdu (wszystko wliczone): ~'+(parseInt(m[1])+diff)+' zł';
          let m2=bEl.innerText.match(/Pełny budżet z noclegiem: ~(\\d+) zł/);
          if(m2)bEl.innerText='Pełny budżet z noclegiem: ~'+(parseInt(m2[1])+diff)+' zł';
        });
      }
      if(r.pobyt_h){
        det.querySelectorAll('b').forEach(bEl=>{
          if(bEl.innerText.includes('Plan zwiedzania (~'))bEl.innerText=bEl.innerText.replace(/~\\d+h/,'~'+r.pobyt_h+'h');
        });
      }
      let links=det.querySelectorAll('a[href*="https://google.com"]');
      if(r.lk_utr&&links[0])links[0].href=r.lk_utr;
      if(r.lk_str&&links[1])links[1].href=r.lk_str;
    }
  }
  window.zastosujWidok();
  window.odswiezBudzet();
}
async function startSkan(){
  document.getElementById('stat').innerText='⏳ Uruchamiam skanowanie...';document.getElementById('pFill').style.width='8%';
  await policzKosztSkanu();

  let lotniska=[...document.querySelectorAll('#lbox input:checked')].map(e=>e.value);
  let miesiace=(mTryb==="ALL")?["ALL"]:[...document.querySelectorAll('.m-item:checked')].map(e=>e.value);
  let celVal=document.getElementById('cel').value.trim() || 'ALL';
  let unl=document.getElementById('odblokujRezerwe')&&document.getElementById('odblokujRezerwe').checked;
  let dane={lotniska,miesiace,tryb:document.getElementById('tryb').value,cel:celVal,stops:document.getElementById('stops').value,max_w:document.getElementById('max_w').value,max_cb:document.getElementById('max_cb').value,max_r:document.getElementById('max_r').value,samoloty:document.getElementById('samoloty').checked,pociagi:document.getElementById('pociagi').checked,autobusy:document.getElementById('autobusy').checked,ladowe:true,odblokuj:unl,samoloty:document.getElementById('samoloty')?document.getElementById('samoloty').checked:true};
  await fetch('/szukaj',{method:'POST',body:JSON.stringify(dane)});
}
async function stopSkan(){await fetch('/stop',{method:'POST'});}
async function pokazHistorie(btn){
  document.querySelectorAll('#tabBar .pill').forEach(b=>b.classList.remove('active')); if(btn)btn.classList.add('active');
  let hb=document.getElementById('histBox'); hb.style.display='block'; hb.innerHTML='⏳ Ładuję zapisane skany...';
  let lst=await(await fetch('/api/historia')).json();
  hb.innerHTML=lst.length?'<b>📚 Zapisane raporty (7 dni — 0 tokenów):</b><div style="display:flex;flex-direction:column;gap:6px;margin-top:8px">'+lst.map(x=>`<button type='button' class='pill' style='text-align:left' onclick="wczytajHist('${x.id}')">📄 ${x.etykieta}</button>`).join('')+'</div>':'📭 Brak zapisanych skanów z ostatnich 7 dni.';
}
async function wczytajHist(id){await fetch('/api/historia/wczytaj',{method:'POST',body:JSON.stringify({id})});document.getElementById('histBox').style.display='none';document.getElementById('tabBar').style.display='flex';let b0=document.querySelector('#tabBar .pill');if(b0)window.filtrujSekcje('ALL',b0);}
async function ladujTokeny(){
  window.odswiezBudzet();
}
async function policzKosztSkanu(){
  let lotniska=[...document.querySelectorAll('#lbox input:checked')].map(e=>e.value);
  let miesiace=(mTryb==="ALL")?["ALL"]:[...document.querySelectorAll('.m-item:checked')].map(e=>e.value);
  let unl=document.getElementById('odblokujRezerwe')&&document.getElementById('odblokujRezerwe').checked;
  let sam=document.getElementById('samoloty')?document.getElementById('samoloty').checked:true;let dane={lotniska,miesiace,tryb:document.getElementById('tryb').value,stops:document.getElementById('stops').value,max_r:document.getElementById('max_r').value,cel:document.getElementById('cel').value,odblokuj:unl,samoloty:sam};
  let k=await(await fetch('/api/koszt',{method:'POST',body:JSON.stringify(dane)})).json();
  let box=document.getElementById('kosztBox');
  if(!box||!k.ok) return;
  window._ostatniKoszt=k;
  let btn=document.getElementById('btnStartSkan');
  let sek=k.szac_sek||1, czasTxt=sek>=60?`~${Math.floor(sek/60)}m ${sek%60}s`:`~${sek}s`;
  if(k.wystarczy){
    box.style.borderColor='#2ea043';
    box.innerHTML=`🧮 Koszt: <b style='color:#74c69d'>~${k.szac_koszt} tok.</b> | Czas: <b style='color:#58a6ff'>${czasTxt}</b> (cache: ${k.z_cache}, nowe: ${k.nowe_zapytania})`;
    if(btn){btn.style.background='';btn.innerText=`🔍 Szukaj (~${k.szac_koszt} tok. • ${czasTxt})`;}
  }else{
    box.style.borderColor='#da3633';
    box.innerHTML=`⚠️ <b>Brak wolnych tokenów na nowe loty API</b> (${k.szac_koszt} > ${k.wolne}) — skan obejmie <b>pociągi, autobusy oraz cache</b> (nowe loty wyłączone).`;
    if(btn){btn.style.background='';btn.innerText='🔍 Szukaj (Pociągi/Bus + Cache)';}
  }
}
setMPreset("3M", document.getElementById('p3m')); odswiezKierunki();if(typeof policzKosztSkanu==='function')policzKosztSkanu(); ladujTokeny();
setInterval(async()=>{
  let r=await(await fetch('/status')).json();
  document.getElementById('stat').innerText=r.postep; document.getElementById('pFill').style.width=r.procent+'%';if(r.szuka){_tickBudzet++;if(_tickBudzet%2===0)window.odswiezBudzet();}
  function filtrujSekcje(kat, btn){
        document.querySelectorAll('#tabBar .pill').forEach(b => b.classList.remove('active'));
        if(btn) btn.classList.add('active');
        document.querySelectorAll('.sekcja-box').forEach(s => {
            s.style.display = (kat === 'ALL' || s.getAttribute('data-sek') === kat) ? 'block' : 'none';
        });
    }
if(r.wersja !== ostatniaWersja){ostatniaWersja=r.wersja;document.getElementById('wyniki').innerHTML=r.html;zastosujWidok();document.getElementById('tabBar').style.display='flex';if(document.getElementById('tryb').value==='4'){let bw=[...document.querySelectorAll('#tabBar .pill')].find(b=>b.innerText.includes('Urlop'));if(bw)window.filtrujSekcje('WAK',bw);}ladujTokeny();}
},1500);

""" + pobierz_pasek_i_skrypt_filtrow(False)[1] + """
window.filtrujSekcje = function(kat, btn){let hb=document.getElementById('histBox');if(hb)hb.style.display='none';
    document.querySelectorAll('#tabBar .pill').forEach(function(b){ b.classList.remove('active'); });
    if(btn){ btn.classList.add('active'); }
    document.querySelectorAll('.sekcja-box').forEach(function(s){
        var ds = s.getAttribute('data-sek');
        s.style.display = (kat === 'ALL' || ds === kat) ? 'block' : 'none';
    });
    zastosujWidok();
};

window.pobierzICS = function(tytul, startD, endD, opis){
    var s = startD.replace(/-/g, '');
    var e = endD.replace(/-/g, '');
    var nl = String.fromCharCode(13, 10);
    var ics = 'BEGIN:VCALENDAR' + nl + 'VERSION:2.0' + nl + 'PRODID:-//SkanerPro//PL' + nl +
              'BEGIN:VEVENT' + nl + 'DTSTART;VALUE=DATE:' + s + nl + 'DTEND;VALUE=DATE:' + e + nl +
              'SUMMARY:' + tytul + nl + 'DESCRIPTION:' + opis + nl + 'END:VEVENT' + nl + 'END:VCALENDAR';
    var blob = new Blob([ics], {type: 'text/calendar;charset=utf-8'});
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'wyjazd_' + startD + '.ics';
    a.click();
};
window.onerror = function(msg, url, line){
    var b = document.createElement('div');
    b.style = 'background:#da3633;color:#fff;padding:8px;font-weight:bold;position:fixed;top:0;left:0;right:0;z-index:9999';
    b.innerText = '⚠️ Błąd JS (linia ' + line + '): ' + msg;
    document.body.prepend(b);
};

window.odswiezBudzet = function(){
    var unl = document.getElementById('odblokujRezerwe') && document.getElementById('odblokujRezerwe').checked ? 1 : 0;
    fetch('/api/budzet?unlock=' + unl).then(r => r.json()).then(d => {
        var el = document.getElementById('pulaEtykieta');
        if(el) el.innerText = d.etykieta;
        window._wolneTokeny = d.wolne;
    });
};
setTimeout(()=>{window.odswiezBudzet();policzKosztSkanu();}, 400);['tryb','stops','max_r','cel'].forEach(id=>{let el=document.getElementById(id);if(el){el.addEventListener('change',policzKosztSkanu);el.addEventListener('input',policzKosztSkanu);}});
</script>
<!-- HOLO_3026_SKIN -->
<style>
  @import url("https://googleapis.com");
  body { background: radial-gradient(circle at 50% 0%, #061836 0%, #020611 80%) !important; color: #e2e8f0 !important; font-family: "Orbitron", "Courier New", monospace !important; padding-bottom: 78px !important; }
  #holo-bg-3026 { position:fixed; inset:0; z-index:-10; pointer-events:none !important; }
  #nexus-fab-3026 { position:fixed; bottom:10px; left:50%; transform:translateX(-50%); z-index:9999; background:linear-gradient(90deg,#040d21,#0f294a,#040d21); color:#38bdf8; border:1px solid #38bdf8; border-radius:20px; padding:9px 20px; font-family:"Orbitron",monospace; font-weight:bold; font-size:10px; letter-spacing:2px; text-decoration:none; box-shadow:0 0 20px #38bdf866; }
  .card, .panel, .box, section { background: rgba(6, 15, 34, 0.88) !important; border: 1px solid #38bdf866 !important; box-shadow: 0 0 18px #38bdf822 !important; }
  h1, h2, h3 { color: #38bdf8 !important; text-shadow: 0 0 10px #38bdf888 !important; }
  button, .btn { border: 1px solid #fbbf24 !important; box-shadow: 0 0 10px #fbbf2444 !important; cursor: pointer !important; touch-action: manipulation !important; }
  input, select { background: rgba(2, 6, 17, 0.92) !important; border: 1px solid #38bdf866 !important; color: #f8fafc !important; }
</style>
<canvas id="holo-bg-3026"></canvas>
<a id="nexus-fab-3026" href="http://127.0.0.1:5555">◈ VIATOR ASTRO // BRIDGE ◈</a>
<script>
(function(){
  const c=document.getElementById("holo-bg-3026"),ctx=c.getContext("2d");
  let W,H,t=0; function rs(){W=c.width=innerWidth;H=c.height=innerHeight} addEventListener("resize",rs);rs();
  const mode="viator";
  const pts=Array.from({length:70},()=>({x:(Math.random()-.5)*2,y:(Math.random()-.5)*2,z:Math.random()*2+0.1}));
  function loop(){
    t+=0.015; ctx.fillStyle="rgba(2,6,17,0.28)"; ctx.fillRect(0,0,W,H);
    const cx=W/2, cy=H/2;
    const col = mode==="crypto" ? "#fbbf24" : (mode==="genesis" ? "#2dd4bf" : "#38bdf8");
    pts.forEach(s=>{ const oz=s.z; s.z-=0.014; if(s.z<=0.05){s.z=2.0;s.x=(Math.random()-.5)*2;s.y=(Math.random()-.5)*2;} ctx.strokeStyle=col; ctx.lineWidth=1.4; ctx.beginPath(); ctx.moveTo(cx+(s.x/oz)*W*0.45,cy+(s.y/oz)*H*0.45); ctx.lineTo(cx+(s.x/s.z)*W*0.45,cy+(s.y/s.z)*H*0.45); ctx.stroke(); });
    requestAnimationFrame(loop);
  }
  loop();
})();
</script>

</body></html>"""

STRONA_GLOWNA = buduj_strone_glowna() + buduj_skrypt_js()
