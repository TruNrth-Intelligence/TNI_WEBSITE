/* TruNrth Intelligence — shared page behaviour (v2). No dependencies. */
(function(){
  'use strict';
  var doc = document, body = doc.body;
  try{ sessionStorage.setItem('tn_seen','1'); }catch(e){}   /* any page view marks the visit — home skips the intro next time (refresh still plays it) */
  var nav = doc.querySelector('.nav');

  /* ── Nav: scrolled state + light/dark contrast over dark bands ── */
  var darkBands = [].slice.call(doc.querySelectorAll('[data-nav="dark"]'));
  function navState(){
    if(!nav) return;
    var y = window.scrollY || 0;
    nav.classList.toggle('scrolled', y > 24);
    var probe = nav.offsetHeight / 2, overDark = false;
    for(var i=0;i<darkBands.length;i++){
      var r = darkBands[i].getBoundingClientRect();
      if(r.top <= probe && r.bottom > probe){ overDark = true; break; }
    }
    nav.classList.toggle('over-dark', overDark);
  }
  var ticking = false;
  window.addEventListener('scroll', function(){
    if(ticking) return; ticking = true;
    requestAnimationFrame(function(){ ticking = false; navState(); });
  }, {passive:true});
  window.addEventListener('resize', navState);
  navState();

  /* ── Mobile menu ── */
  var burger = doc.querySelector('.burger'), menu = doc.getElementById('menu');
  function setMenu(open){
    body.classList.toggle('menu-open', open);
    if(burger) burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    if(menu) menu.setAttribute('aria-hidden', open ? 'false' : 'true');
  }
  if(burger) burger.addEventListener('click', function(){ setMenu(!body.classList.contains('menu-open')); });
  if(menu) menu.addEventListener('click', function(e){ if(e.target.closest('a,button')) setMenu(false); });

  /* ── Contact modal ── */
  var overlay = doc.getElementById('modal'), lastFocus = null;
  function openModal(){
    if(!overlay) return;
    lastFocus = doc.activeElement;
    overlay.classList.add('open'); overlay.setAttribute('aria-hidden','false');
    body.style.overflow = 'hidden';
    var f = overlay.querySelector('input:not([type=hidden]),button'); if(f) setTimeout(function(){ f.focus(); }, 60);
  }
  function closeModal(){
    if(!overlay) return;
    overlay.classList.remove('open'); overlay.setAttribute('aria-hidden','true');
    body.style.overflow = '';
    if(lastFocus && lastFocus.focus) lastFocus.focus();
  }
  window.openModal = openModal; window.closeModal = closeModal;
  doc.addEventListener('click', function(e){
    var t = e.target.closest('[data-open-modal]');
    if(t){ if(!overlay) return; e.preventDefault(); openModal(); return; }   /* no modal on /contact: follow the link to the inline form */
    if(e.target.closest('[data-close-modal]') || e.target === overlay) closeModal();
  });
  doc.addEventListener('keydown', function(e){ if(e.key === 'Escape'){ closeModal(); setMenu(false); } });
  if(location.hash === '#talk') openModal();

  /* ── Netlify form, with an email fallback ── */
  var form = doc.querySelector('form[name="contact"]');
  if(form) form.addEventListener('submit', function(e){
    e.preventDefault();
    var data = new FormData(form);
    function fallback(){
      var n = data.get('name')||'', co = data.get('company')||'', f = data.get('focus')||'', ch = data.get('challenge')||'';
      location.href = 'mailto:admin@trunrth.co.za?subject=' + encodeURIComponent('Enquiry from ' + n + (co ? ' – ' + co : '')) +
        '&body=' + encodeURIComponent('Name: ' + n + '\nCompany: ' + co + '\nFocus: ' + f + '\n\n' + ch);
    }
    fetch('/', {method:'POST', headers:{'Content-Type':'application/x-www-form-urlencoded'}, body:new URLSearchParams(data).toString()})
      .then(function(r){
        if(!r.ok) throw new Error(r.status);
        form.parentNode.innerHTML = '<div class="form-done"><p class="eyebrow" style="justify-content:center">Message received</p>' +
          '<h2>Thank you.</h2><p class="modal-sub">We reply within one working day.</p>' +
          '<button class="btn btn-dark" type="button" data-close-modal>Close</button></div>';
      })
      .catch(fallback);
  });

  /* ── Reveal on scroll ── */
  var items = [].slice.call(doc.querySelectorAll('.reveal'));
  if('IntersectionObserver' in window){
    var io = new IntersectionObserver(function(entries){
      entries.forEach(function(en){ if(en.isIntersecting){ en.target.classList.add('in'); io.unobserve(en.target); } });
    }, {rootMargin:'0px 0px -8% 0px', threshold:0.08});
    items.forEach(function(el){ io.observe(el); });
  } else items.forEach(function(el){ el.classList.add('in'); });
})();

/* ── Screenshots: tap or click to view full size (phones get pinch-zoom on the full image) ── */
(function(){
  var doc = document, lb = null;
  function open(src, alt){
    if(!lb){
      lb = doc.createElement('div'); lb.className = 'lightbox'; lb.setAttribute('role','dialog'); lb.setAttribute('aria-modal','true');
      lb.innerHTML = '<button class="lb-close" type="button" aria-label="Close">×</button><img alt="">';
      lb.addEventListener('click', function(e){ if(e.target.tagName !== 'IMG') close(); });
      doc.body.appendChild(lb);
    }
    var img = lb.querySelector('img'); img.src = src; img.alt = alt || '';
    lb.classList.add('open'); doc.body.style.overflow = 'hidden'; lb.querySelector('.lb-close').focus();
  }
  function close(){ if(lb){ lb.classList.remove('open'); doc.body.style.overflow = ''; } }
  doc.addEventListener('click', function(e){
    var f = e.target.closest('.zoomable'); if(!f) return;
    var i = f.querySelector('img'); if(i) open(i.currentSrc || i.src, i.alt);
  });
  doc.addEventListener('keydown', function(e){
    if(e.key === 'Escape') close();
    if((e.key === 'Enter' || e.key === ' ') && e.target.classList && e.target.classList.contains('zoomable')){ e.preventDefault(); e.target.click(); }
  });
})();
