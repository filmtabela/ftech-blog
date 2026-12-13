/* FortuneTech mobile helpers (loaded with defer on every page) */
(function(){
  var d=document,w=window,path=location.pathname.replace(/index\.html$/,'');
  var isHome=(path==='/'||path==='/es/'||path==='/pt/');

  // 1. Back button on every page except the home pages
  if(!isHome){
    var nav=d.querySelector('nav');
    if(nav&&!d.querySelector('.ft-back')){
      var fallback=/^\/blog\/.+/.test(path)?'/blog/':'/';
      var bar=d.createElement('div');bar.className='ft-back';
      var a=d.createElement('a');a.href=fallback;a.innerHTML='<span aria-hidden="true">←</span> Back';
      a.addEventListener('click',function(e){
        var sameSite=false;try{sameSite=d.referrer&&new URL(d.referrer).host===location.host}catch(x){}
        if(sameSite&&history.length>1){e.preventDefault();history.back()}
      });
      bar.appendChild(a);nav.insertAdjacentElement('afterend',bar);
    }
  }

  // 2. Back-to-top button
  var top=d.createElement('button');top.type='button';top.className='ft-top';top.setAttribute('aria-label','Back to top');
  top.innerHTML='<svg viewBox="0 0 24 24"><path d="M12 19V5M5 12l7-7 7 7"/></svg>';
  top.addEventListener('click',function(){w.scrollTo({top:0,behavior:'smooth'})});
  d.body.appendChild(top);
  var tick=false;
  function onScroll(){if(tick)return;tick=true;requestAnimationFrame(function(){top.classList.toggle('show',w.scrollY>500);tick=false})}
  w.addEventListener('scroll',onScroll,{passive:true});onScroll();

  // 3. Install as app: one slim dismissible bar (shown once), plus a footer link
  var standalone=(w.matchMedia&&w.matchMedia('(display-mode: standalone)').matches)||w.navigator.standalone;
  var ios=/iphone|ipad|ipod/i.test(navigator.userAgent);
  var deferred=null,bar2=null;
  function seen(){try{return localStorage.getItem('ft-install-dismissed')==='1'}catch(x){return false}}
  function dismiss(){try{localStorage.setItem('ft-install-dismissed','1')}catch(x){}if(bar2){bar2.remove();bar2=null}}
  function toast(msg){var t=d.createElement('div');t.className='ft-toast';t.textContent=msg;d.body.appendChild(t);setTimeout(function(){t.remove()},8000)}
  function doInstall(){
    if(deferred){deferred.prompt();deferred.userChoice.then(function(){deferred=null;dismiss()})}
    else if(ios){toast('In Safari: tap the Share button, then “Add to Home Screen”. (This will not work inside Google or Instagram in-app browsers; open in Safari first.)')}
    else{toast('Open your browser menu and choose “Install app” or “Add to Home screen”.')}
  }
  function showBar(){
    if(standalone||seen()||bar2||(!deferred&&!ios))return;
    bar2=d.createElement('div');bar2.className='ft-bar';
    bar2.innerHTML='<img src="/icon-192.png" alt="" width="40" height="40"><span>Add FortuneTech to your home screen</span><button type="button" class="ft-bar-go">Add</button><button type="button" class="ft-bar-x" aria-label="Dismiss">×</button>';
    bar2.querySelector('.ft-bar-go').addEventListener('click',doInstall);
    bar2.querySelector('.ft-bar-x').addEventListener('click',dismiss);
    d.body.appendChild(bar2);
  }
  function addLink(){
    if(standalone||d.querySelector('.ft-install'))return;
    var f=d.querySelector('footer .foot>div:last-child');if(!f)return;
    var b=d.createElement('button');b.type='button';b.className='ft-install';b.textContent='Install app';
    b.addEventListener('click',doInstall);f.appendChild(b);
  }
  w.addEventListener('beforeinstallprompt',function(e){e.preventDefault();deferred=e;addLink();setTimeout(showBar,8000)});
  w.addEventListener('appinstalled',function(){dismiss();var b=d.querySelector('.ft-install');if(b)b.remove()});
  if(ios){addLink();setTimeout(showBar,8000)}

  // 4. Service worker (makes the site installable)
  if('serviceWorker' in navigator){w.addEventListener('load',function(){navigator.serviceWorker.register('/sw.js').catch(function(){})})}
})();
