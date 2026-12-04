/* TruNrth Intelligence — home page only: portal intro + 360° hero board.
   Lifted from the September 2026 build (TN_Website_Cinematic.html); only element IDs,
   the nav labels drawn inside the monitor and a few board cards were changed.
   three.js r128 is loaded on demand from cdnjs; if it fails, the page is already there. */
(function(){
'use strict';
var RM = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
var lowEnd = (navigator.deviceMemory && navigator.deviceMemory <= 3)
          || (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 3);

function loadThree(){
  if(window.THREE) return Promise.resolve();
  if(window.__tnThreeP) return window.__tnThreeP;
  window.__tnThreeP = new Promise(function(res, rej){
    var s = document.createElement('script');
    s.src = 'https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js';
    s.async = true; s.onload = res; s.onerror = rej; document.head.appendChild(s);
  });
  return window.__tnThreeP;
}

/* ── 1. HERO — 360° visionboard ("Intelligence for the Visionary") ── */
(function(){
  var canvas = document.getElementById('hero-canvas');
  var hero = document.querySelector('.hero');
  if(!canvas || !hero) return;
  function fallback(){ canvas.style.display='none'; }
  if(RM || lowEnd){ fallback(); return; }
  try{
    var t = document.createElement('canvas');
    if(!(t.getContext('webgl') || t.getContext('experimental-webgl'))){ fallback(); return; }
  }catch(e){ fallback(); return; }

  var CARDS = [
    ['Logistics that','run themselves','DISTRIBUTION & FLEET'],
    ['Books that','balance overnight','ACCOUNTING & TAX'],
    ['Sites that','report in real time','CONSTRUCTION & MINING'],
    ['Shelves that','restock themselves','RETAIL & E-COMMERCE'],
    ['Factories that','never lose count','MANUFACTURING'],
    ['Care without','the paperwork','HEALTHCARE & PRACTICES'],
    ['Orders straight','from the farm gate','AGRICULTURE'],
    ['Guests known','before they arrive','HOSPITALITY & TOURISM'],
    ['Orders in from','WhatsApp','RASIE \u00b7 DISTRIBUTION'],
    ['Delivery notes','read for you','ORA \u00b7 CONSTRUCTION'],
    ['Minutes before','you leave the room','MATTY \u00b7 MEETINGS'],
    ['Hours back.','Errors gone.','WHAT CHANGES'],
    ['Timesheets that','file themselves','RICK \u00b7 WORKFORCE'],
    ['Intelligence for','the Visionary','TRUNRTH']
  ];

  function cardTexture(l1, l2, tag){
    var c = document.createElement('canvas'); c.width = 640; c.height = 400;
    var g = c.getContext('2d');
    // glass plate
    g.beginPath();
    var r = 28, w = 616, h = 376, x = 12, y = 12;
    g.moveTo(x+r,y); g.arcTo(x+w,y,x+w,y+h,r); g.arcTo(x+w,y+h,x,y+h,r); g.arcTo(x,y+h,x,y,r); g.arcTo(x,y,x+w,y,r); g.closePath();
    var bg = g.createLinearGradient(0,0,640,400);
    bg.addColorStop(0,'rgba(32,28,20,.78)'); bg.addColorStop(1,'rgba(16,14,10,.66)');
    g.fillStyle = bg; g.fill();
    g.lineWidth = 3; g.strokeStyle = 'rgba(201,168,106,.85)'; g.stroke();
    // inner hairline
    g.lineWidth = 1; g.strokeStyle = 'rgba(201,168,106,.25)';
    g.strokeRect(x+14, y+14, w-28, h-28);
    // corner dot
    g.fillStyle = '#C9A86A'; g.beginPath(); g.arc(x+34, y+36, 5, 0, 7); g.fill();
    // tag
    g.fillStyle = 'rgba(201,168,106,.9)';
    g.font = '500 21px "JetBrains Mono", monospace';
    g.textAlign = 'left';
    var spaced = tag.split('').join('\u200a\u200a');
    g.fillText(spaced, x+58, y+44);
    // headline
    g.fillStyle = '#EDE8DE';
    g.textAlign = 'center';
    g.font = 'italic 500 64px "Cormorant Garamond", serif';
    g.fillText(l1, 320, 196);
    g.fillText(l2, 320, 268);
    // base rule
    g.strokeStyle = 'rgba(201,168,106,.5)'; g.lineWidth = 2;
    g.beginPath(); g.moveTo(240,318); g.lineTo(400,318); g.stroke();
    var tex = new THREE.Texture(c); tex.needsUpdate = true;
    tex.minFilter = THREE.LinearFilter;
    return tex;
  }

  function glowSprite(size, inner, outer){
    var c = document.createElement('canvas'); c.width = c.height = 256;
    var g = c.getContext('2d');
    var gr = g.createRadialGradient(128,128,0,128,128,126);
    gr.addColorStop(0, inner); gr.addColorStop(1, outer);
    g.fillStyle = gr; g.fillRect(0,0,256,256);
    var tex = new THREE.Texture(c); tex.needsUpdate = true;
    var m = new THREE.SpriteMaterial({map:tex, transparent:true, depthWrite:false});
    var s = new THREE.Sprite(m); s.scale.set(size,size,1); return s;
  }

  var started = false;
  function start(){
    if(started) return; started = true;
    loadThree().then(init).catch(fallback);
  }
  /* v2: when the portal intro plays, the board wakes only after you've stepped through,
     so the last intro frame and the first page frame are identical. */
  if(document.getElementById('intro') && !RM && !document.documentElement.classList.contains('no-intro')){ window.addEventListener('tn:entered', function(){ setTimeout(start, 250); }); }
  else {
    if(document.readyState === 'complete') setTimeout(start, 120);
    else window.addEventListener('load', function(){ setTimeout(start, 120); });
    setTimeout(start, 4500);
  }

  function init(){
    var renderer;
    try{ renderer = new THREE.WebGLRenderer({canvas:canvas, alpha:true, antialias:true}); }
    catch(e){ fallback(); return; }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    var scene = new THREE.Scene();
    var camera = new THREE.PerspectiveCamera(62, 1, 0.1, 500);
    camera.position.set(0, 0, 0.1);
    camera.rotation.order = 'YXZ';

    var world = new THREE.Group(); scene.add(world);

    // ring of vision cards
    var cards = [];
    var innerN = 8;
    CARDS.forEach(function(cd, i){
      var tex = cardTexture(cd[0], cd[1], cd[2]);
      var mat = new THREE.MeshBasicMaterial({map:tex, transparent:true, side:THREE.DoubleSide, depthWrite:false});
      var mesh = new THREE.Mesh(new THREE.PlaneGeometry(16, 10), mat);
      var ring = i < innerN ? 0 : 1;
      var radius = ring === 0 ? 36 : 55;
      var ang = ring === 0 ? (i / innerN) * Math.PI * 2
                           : ((i - innerN) / (CARDS.length - innerN)) * Math.PI * 2 + 0.5;
      var yy = ring === 0 ? (i % 2 === 0 ? -3.5 : 4.5) : (i % 2 === 0 ? 10 : -9);
      mesh.position.set(Math.sin(ang) * radius, yy, Math.cos(ang) * radius);
      mesh.lookAt(0, yy * 0.55, 0);
      mesh.userData = {seed: Math.random() * 6.28, baseY: yy, ring: ring};
      if(ring === 1) mesh.scale.setScalar(1.25);
      world.add(mesh); cards.push(mesh);
    });

    // distant golden sun + horizon glows (something to find as you look around)
    var sun = glowSprite(80, 'rgba(201,168,106,.55)', 'rgba(201,168,106,0)');
    sun.position.set(-30, 14, -90); world.add(sun);
    var ember = glowSprite(46, 'rgba(143,122,79,.4)', 'rgba(143,122,79,0)');
    ember.position.set(55, -12, 60); world.add(ember);

    // gold dust inside the world
    var DN = 240, dp = new Float32Array(DN*3);
    for(var i=0;i<DN;i++){
      var rr = 14 + Math.random()*58, a = Math.random()*Math.PI*2, ph = (Math.random()-0.5)*Math.PI;
      dp[i*3] = Math.sin(a)*Math.cos(ph)*rr; dp[i*3+1] = Math.sin(ph)*rr*0.6; dp[i*3+2] = Math.cos(a)*Math.cos(ph)*rr;
    }
    var dg = new THREE.BufferGeometry();
    dg.setAttribute('position', new THREE.BufferAttribute(dp,3));
    var dm = new THREE.PointsMaterial({size:0.55, color:0xC9A86A, transparent:true, opacity:0.55, depthWrite:false, sizeAttenuation:true});
    world.add(new THREE.Points(dg, dm));

    // 360 look: gentle auto-orbit + mouse parallax + drag to spin
    var yaw = 0, pitch = 0, tYaw = 0, tPitch = 0, autoYaw = 0;
    var dragging = false, lx = 0, ly = 0;
    document.addEventListener('mousemove', function(e){
      if(dragging){
        tYaw  += (e.clientX - lx) * 0.0035;
        tPitch += (e.clientY - ly) * 0.0022;
        lx = e.clientX; ly = e.clientY;
      }
      px = (e.clientX/window.innerWidth - 0.5);
      py = (e.clientY/window.innerHeight - 0.5);
    }, {passive:true});
    var px = 0, py = 0;
    hero.addEventListener('pointerdown', function(e){
      if(e.target.closest('button, a, input, textarea')) return;
      dragging = true; lx = e.clientX; ly = e.clientY;
      hero.classList.add('dragging');
    });
    window.addEventListener('pointerup', function(){ dragging = false; hero.classList.remove('dragging'); });

    function resize(){
      var w = hero.clientWidth, h = hero.clientHeight;
      renderer.setSize(w, h, false);
      camera.aspect = w/h; camera.updateProjectionMatrix();
    }
    window.addEventListener('resize', resize); resize();
    canvas.classList.add('on'); hero.classList.add('has-board');

    var visible = true, onScreen = true;
    document.addEventListener('visibilitychange', function(){ visible = !document.hidden; });
    try{
      new IntersectionObserver(function(en){ onScreen = en[0].isIntersecting; }, {threshold:0.02}).observe(hero);
    }catch(e){}

    var t = 0;
    (function loop(){
      requestAnimationFrame(loop);
      if(!visible || !onScreen) return;
      t += 0.008;
      autoYaw += 0.0011;
      tPitch = Math.max(-0.5, Math.min(0.5, tPitch));
      yaw += ((tYaw + autoYaw + px*0.22) - yaw) * 0.05;
      pitch += ((tPitch + py*0.14) - pitch) * 0.05;
      camera.rotation.y = -yaw;
      camera.rotation.x = -pitch;
      // scroll push: narrow the fov as you leave the hero
      var sc = Math.min(1, window.scrollY / Math.max(1, hero.clientHeight));
      camera.fov = 62 - sc*16; camera.updateProjectionMatrix();
      for(var i=0;i<cards.length;i++){
        var m = cards[i];
        m.position.y = m.userData.baseY + Math.sin(t + m.userData.seed) * 0.55;
        var d = m.position.length();
        m.material.opacity = Math.max(0.12, Math.min(1, 1.55 - d/62));
      }
      sun.material.opacity = 0.75 + Math.sin(t*0.6)*0.15;
      renderer.render(scene, camera);
    })();
  }
})();


})();

/* ═══ PORTAL INTRO — a screen assembles out of the dark, wakes, and you step through it ═══ */
(function(){
  var stage = document.getElementById('intro'), canvas = document.getElementById('intro-canvas'), cap = document.getElementById('intro-cap');
  if(!stage || !canvas) return;
  var RM = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var MOBILE = window.matchMedia('(max-width:900px),(pointer:coarse)').matches;
  if(RM || document.documentElement.classList.contains('no-intro')){ stage.style.display = 'none'; return; }
  document.body.classList.add('intro-lock');
  function loadScript(src){ return new Promise(function(res, rej){ var s = document.createElement('script'); s.src = src; s.onload = res; s.onerror = rej; document.head.appendChild(s); }); }
  function loadThree(){ if(window.THREE) return Promise.resolve(); if(window.__tnThreeP) return window.__tnThreeP; window.__tnThreeP = loadScript('https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js'); return window.__tnThreeP; }
  function loadPost(){ if(MOBILE) return Promise.resolve(false); var B = 'https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/';
    return ['shaders/CopyShader.js','shaders/LuminosityHighPassShader.js','postprocessing/EffectComposer.js','postprocessing/ShaderPass.js','postprocessing/RenderPass.js','postprocessing/UnrealBloomPass.js','shaders/GammaCorrectionShader.js']
      .reduce(function(p,f){ return p.then(function(){ return loadScript(B+f); }); }, Promise.resolve()).then(function(){ return true; }).catch(function(){ return false; }); }
  var failTimer = setTimeout(finish, 6500);
  loadThree().then(loadPost).then(init).catch(function(e){ if(window.console) console.warn('TruNrth intro skipped:', e && e.message); finish(); });
  var done = false;
  function finish(){ if(done) return; done = true; clearTimeout(failTimer);
    document.body.classList.remove('intro-lock'); document.body.classList.add('entered'); window.dispatchEvent(new Event('tn:entered'));
    stage.style.transition = 'opacity .7s ease'; stage.style.opacity = '0'; setTimeout(function(){ stage.style.display = 'none'; }, 750); }
  window.__replayIntro = function(){ location.reload(); };

  function init(hasPost){
    var renderer; try{ renderer = new THREE.WebGLRenderer({canvas:canvas, antialias:true, alpha:false, powerPreference:'high-performance'}); }catch(e){ finish(); return; }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio||1, MOBILE ? 1.5 : 2));
    renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05; renderer.outputEncoding = THREE.sRGBEncoding;
    var scene = new THREE.Scene(); scene.background = new THREE.Color(0x0b0a08); scene.fog = new THREE.FogExp2(0x0b0a08, 0.06);
    var camera = new THREE.PerspectiveCamera(34, 1, 0.05, 100);
    var GOLD = 0xC9A86A;

    // ── the screen: a 16:9 slab floating in the dark ──
    /* v2: the screen has the viewport's exact aspect, so flying through it lands pixel-for-pixel on the real page */
    var VW = stage.clientWidth || document.documentElement.clientWidth, VH = stage.clientHeight || document.documentElement.clientHeight, ASP = VW / VH,   /* the overlay's size, excluding any scrollbar gutter */ BZ = 0.035, ST = 0.05, CY = 1.25;
    var GW = ASP >= 1 ? 2.33 : 1.55 * ASP, GH = GW / ASP;                        // glass (visible screen) size
    var SW = GW + 2*BZ, SH = GH + 2*BZ;                                          // slab incl. bezel
    var frame = new THREE.Group(); frame.position.set(0, CY, 0); scene.add(frame);

    // faint floor grid — depth, not decoration
    var grid = new THREE.GridHelper(20, 80, GOLD, GOLD); grid.material.transparent = true; grid.material.opacity = 0; grid.position.y = 0; scene.add(grid);

    // ── blueprint linework, in draw order ──
    function seg(a,b){ return [a,b]; }
    var x0 = -SW/2, x1 = SW/2, y0 = -SH/2, y1 = SH/2, z = ST/2 + 0.002;
    var L = [];
    L = L.concat(seg([x0,y0,z],[x1,y0,z]), seg([x1,y0,z],[x1,y1,z]), seg([x1,y1,z],[x0,y1,z]), seg([x0,y1,z],[x0,y0,z]));           // outline
    var ix0 = x0+BZ, ix1 = x1-BZ, iy0 = y0+BZ, iy1 = y1-BZ;
    L = L.concat(seg([ix0,iy0,z],[ix1,iy0,z]), seg([ix1,iy0,z],[ix1,iy1,z]), seg([ix1,iy1,z],[ix0,iy1,z]), seg([ix0,iy1,z],[ix0,iy0,z])); // inner (glass) edge
    var cb = 0.14;                                                                                                                       // corner brackets, outside
    [[x0-0.05,y0-0.05,1,1],[x1+0.05,y0-0.05,-1,1],[x1+0.05,y1+0.05,-1,-1],[x0-0.05,y1+0.05,1,-1]].forEach(function(c){
      L = L.concat(seg([c[0],c[1],z],[c[0]+cb*c[2],c[1],z]), seg([c[0],c[1],z],[c[0],c[1]+cb*c[3],z])); });
    L = L.concat(seg([x0,0,z],[x1,0,z]), seg([0,y0,z],[0,y1,z]));                                                                   // crosshair (fades later)
    var DIM = [];
    DIM = DIM.concat(seg([x0,y0-0.2,z],[x1,y0-0.2,z]), seg([x0,y0-0.26,z],[x0,y0-0.14,z]), seg([x1,y0-0.26,z],[x1,y0-0.14,z]));
    DIM = DIM.concat(seg([x1+0.2,y0,z],[x1+0.2,y1,z]), seg([x1+0.14,y0,z],[x1+0.26,y0,z]), seg([x1+0.14,y1,z],[x1+0.26,y1,z]));
    function lines(pts, op){ var g = new THREE.BufferGeometry(); var arr = new Float32Array(pts.length*3);
      pts.forEach(function(p,i){ arr[i*3]=p[0]; arr[i*3+1]=p[1]; arr[i*3+2]=p[2]; }); g.setAttribute('position', new THREE.BufferAttribute(arr,3));
      var m = new THREE.LineSegments(g, new THREE.LineBasicMaterial({color:GOLD, transparent:true, opacity:op})); m.geometry.setDrawRange(0,0); return m; }
    var mainL = lines(L, 1.0); frame.add(mainL); var dimL = lines(DIM, 0.55); frame.add(dimL);
    // the crosshair is the last 4 points; we fade the whole set but keep the outline via the solid bezel later
    function label(txt, x, y, w){ var c = document.createElement('canvas'); c.width = 512; c.height = 96; var g = c.getContext('2d');
      g.fillStyle = '#C9A86A'; g.font = '500 34px "JetBrains Mono", monospace'; g.textAlign = 'center'; g.fillText(txt, 256, 62);
      var t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding;
      var s = new THREE.Sprite(new THREE.SpriteMaterial({map:t, transparent:true, opacity:0, depthWrite:false})); s.scale.set(w, w*96/512, 1); s.position.set(x,y,z+0.01); frame.add(s); return s; }
    function th(n){ return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ' '); }
    var labels = [label(th(VW), 0, y0-0.36, 0.7), label(th(VH), x1+0.42, 0, 0.7), label('TN \u00b7 SYSTEM 01 \u00b7 CALIBRATING', 0, y1+0.34, 1.9)];

    // ── fragments: chaos that becomes the glass ──
    var FN = MOBILE ? 320 : 1100, fp = new Float32Array(FN*3), fS = new Float32Array(FN*3), fE = new Float32Array(FN*3);
    for(var i=0;i<FN;i++){ var a = Math.random()*6.283, rr = 4.5 + Math.random()*8, ph = (Math.random()-.5)*2.2;
      fS[i*3] = Math.cos(a)*Math.cos(ph)*rr; fS[i*3+1] = CY + Math.sin(ph)*rr*0.7; fS[i*3+2] = Math.sin(a)*Math.cos(ph)*rr;
      if(i % 3 === 0){ var e = L[Math.floor(Math.random()*L.length)]; fE[i*3] = e[0]; fE[i*3+1] = CY + e[1]; fE[i*3+2] = e[2]; }          // onto the lines
      else { var gx = Math.floor(Math.random()*32), gy = Math.floor(Math.random()*18);                                                 // a lattice over the glass
        fE[i*3] = ix0 + (gx+0.5)*(ix1-ix0)/32; fE[i*3+1] = CY + iy0 + (gy+0.5)*(iy1-iy0)/18; fE[i*3+2] = z; } }
    var fg = new THREE.BufferGeometry(); fg.setAttribute('position', new THREE.BufferAttribute(fp,3));
    var frags = new THREE.Points(fg, new THREE.PointsMaterial({size:0.014, color:GOLD, transparent:true, opacity:.9, depthWrite:false, sizeAttenuation:true})); scene.add(frags);

    // ── light-agents: small, sharp ──
    var AN = 8, agents = [], gt = (function(){ var c = document.createElement('canvas'); c.width = c.height = 64; var g = c.getContext('2d');
      var gr = g.createRadialGradient(32,32,0,32,32,32); gr.addColorStop(0,'rgba(255,240,205,1)'); gr.addColorStop(.18,'rgba(255,230,180,.85)'); gr.addColorStop(.5,'rgba(255,205,130,.18)'); gr.addColorStop(1,'rgba(255,200,120,0)'); g.fillStyle = gr; g.fillRect(0,0,64,64); return new THREE.CanvasTexture(c); })();
    for(var k=0;k<AN;k++){ var s = new THREE.Sprite(new THREE.SpriteMaterial({map:gt, transparent:true, opacity:0, blending:THREE.AdditiveBlending, depthWrite:false})); s.scale.set(.055,.055,1); frame.add(s); agents.push(s); }
    function ptOn(u){ var n = L.length/2; var idx = Math.min(n-1, Math.floor(u*n)); var f = u*n - idx; var a = L[idx*2], b = L[idx*2+1]; return new THREE.Vector3(a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f, z+0.004); }

    // ── the solid screen ──
    var glassM = new THREE.MeshPhysicalMaterial({color:0x0e0e11, roughness:.22, metalness:.5, clearcoat:.9, clearcoatRoughness:.15, transparent:true, opacity:0});
    var slab = new THREE.Mesh(new THREE.BoxGeometry(SW, SH, ST), glassM); frame.add(slab);
    var bezelM = new THREE.MeshStandardMaterial({color:0xb08d5b, roughness:.35, metalness:.9, transparent:true, opacity:0});
    [[0, y1-BZ/2, SW, BZ],[0, y0+BZ/2, SW, BZ],[x0+BZ/2, 0, BZ, SH],[x1-BZ/2, 0, BZ, SH]].forEach(function(b){ var m = new THREE.Mesh(new THREE.BoxGeometry(b[2], b[3], 0.006), bezelM); m.position.set(b[0], b[1], ST/2+0.003); frame.add(m); });

    /* ── paint the real hero (nav + hero copy) into a canvas, measured from the live DOM ──
       Background gradients mirror .hero / .hero::after / .hero::before in site.css — keep them in sync. */
    function paintHero(){
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      var CW = Math.min(4096, Math.round(VW * dpr)), CH = Math.round(CW / ASP), k = CW / VW;
      var c = document.createElement('canvas'); c.width = CW; c.height = CH; var g = c.getContext('2d');
      var tex = new THREE.CanvasTexture(c); tex.encoding = THREE.sRGBEncoding; tex.minFilter = THREE.LinearFilter; tex.generateMipmaps = false;
      tex.anisotropy = renderer.capabilities.getMaxAnisotropy ? renderer.capabilities.getMaxAnisotropy() : 1;
      var logo = new Image(); logo.src = 'data:image/png;base64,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';
      function ell(cx, cy, rx, ry, stops){ g.save(); g.translate(cx, cy); g.scale(1, ry/rx);
        var gr = g.createRadialGradient(0,0,0,0,0,rx); stops.forEach(function(s){ gr.addColorStop(s[0], s[1]); });
        g.fillStyle = gr; g.fillRect(-cx, -cy*rx/ry, CW, CH*rx/ry); g.restore(); }
      function op(el){ var o = 1; for(var e = el; e && e !== document.body; e = e.parentElement){ if(e.classList && e.classList.contains('nav')) continue; o *= parseFloat(getComputedStyle(e).opacity); } return o; }
      function shown(el){ var cs = getComputedStyle(el); return cs.display !== 'none' && cs.visibility !== 'hidden' && op(el) > 0.05; }
      function rr(x, y, w, h, r){ r = Math.min(r, h/2, w/2); g.beginPath(); g.moveTo(x+r, y); g.arcTo(x+w, y, x+w, y+h, r); g.arcTo(x+w, y+h, x, y+h, r); g.arcTo(x, y+h, x, y, r); g.arcTo(x, y, x+w, y, r); g.closePath(); }
      function cols(str){ return str.match(/rgba?\([^)]+\)/g) || []; }
      function box(el){
        var cs = getComputedStyle(el), r = el.getBoundingClientRect(); if(!r.width || !r.height) return;
        var x = r.left*k, y = r.top*k, w = r.width*k, h = r.height*k, rad = parseFloat(cs.borderTopLeftRadius) || 0;
        if(String(cs.borderTopLeftRadius).indexOf('%') > -1) rad = Math.min(w, h)/2; else rad *= k;
        var bg = cs.backgroundColor, img = cs.backgroundImage, has = bg && !/rgba\(0, 0, 0, 0\)|transparent/.test(bg);
        if(!has && img.indexOf('linear-gradient') < 0) return;
        g.save(); g.globalAlpha = op(el);
        if(cs.boxShadow && cs.boxShadow !== 'none' && cs.boxShadow.indexOf('inset') < 0){ var sc = cols(cs.boxShadow)[0], bl = cs.boxShadow.match(/(\d+(?:\.\d+)?)px\s+(\d+(?:\.\d+)?)px\s+(\d+(?:\.\d+)?)px/);
          if(sc){ g.shadowColor = sc; g.shadowBlur = (bl ? parseFloat(bl[3]) : 0) * k; } }
        if(has){ g.fillStyle = bg; }
        else { var cc = cols(img); var lg = g.createLinearGradient(x, 0, x+w, 0); if(cc.length < 2) cc.push('rgba(0,0,0,0)'); cc.forEach(function(col, i){ lg.addColorStop(i/(cc.length-1), col); }); g.fillStyle = lg; }
        rr(x, y, w, h, rad); g.fill(); g.restore();
      }
      function text(node){
        var el = node.parentElement, t = node.nodeValue; if(!t.trim() || !shown(el)) return;
        var cs = getComputedStyle(el), fs = parseFloat(cs.fontSize)*k;
        g.save(); g.globalAlpha = op(el); g.fillStyle = cs.color; g.textBaseline = 'alphabetic';
        g.font = cs.fontStyle + ' ' + cs.fontWeight + ' ' + fs + 'px ' + cs.fontFamily;
        var ls = cs.letterSpacing === 'normal' ? 0 : parseFloat(cs.letterSpacing)*k;
        if('letterSpacing' in g) g.letterSpacing = ls + 'px';
        var up = cs.textTransform === 'uppercase', mt = g.measureText('Hg');
        var A = mt.fontBoundingBoxAscent, D = mt.fontBoundingBoxDescent;
        /* each word is placed at its own DOM box: no drift from canvas vs browser text measurement */
        var re = /\S+/g, m;
        while((m = re.exec(t))){
          var rg = document.createRange(); rg.setStart(node, m.index); rg.setEnd(node, m.index + m[0].length);
          var rc = rg.getClientRects()[0]; if(!rc || !rc.width) continue;
          var word = up ? m[0].toUpperCase() : m[0];
          var x = rc.left*k, y = rc.top*k + rc.height*k * A/(A + D);       // baseline from the browser's own content box
          if('letterSpacing' in g || !ls) g.fillText(word, x, y);
          else for(var i = 0; i < word.length; i++){ g.fillText(word[i], x, y); x += g.measureText(word[i]).width + ls; }
        }
        g.restore();
      }
      function paint(){
        var hero = document.querySelector('.hero'), nav = document.querySelector('.nav'); if(!hero) return;
        var hr = hero.getBoundingClientRect(), X = hr.left*k, Y = hr.top*k, W = hr.width*k, H = hr.height*k;
        g.setTransform(1,0,0,1,0,0); g.globalAlpha = 1; g.shadowBlur = 0;
        g.fillStyle = '#0c0b09'; g.fillRect(0, 0, CW, CH);
        ell(X + .72*W, Y + .30*H, 1.2*W, 1.2*H, [[0,'#1d1912'],[.58,'#0c0b09'],[1,'#0c0b09']]);
        ell(X + .72*W, Y + .38*H, .40*W, .50*H, [[0,'rgba(201,168,106,.13)'],[.7,'rgba(201,168,106,0)'],[1,'rgba(201,168,106,0)']]);
        var sg;
        if(window.matchMedia('(max-width:820px)').matches){ sg = g.createLinearGradient(0, Y, 0, Y+H);
          sg.addColorStop(0,'rgba(12,11,9,.35)'); sg.addColorStop(.45,'rgba(12,11,9,.8)'); sg.addColorStop(1,'rgba(12,11,9,.9)'); }
        else { sg = g.createLinearGradient(X, 0, X+W, 0);
          sg.addColorStop(0,'rgba(12,11,9,.86)'); sg.addColorStop(.36,'rgba(12,11,9,.62)'); sg.addColorStop(.64,'rgba(12,11,9,0)'); sg.addColorStop(1,'rgba(12,11,9,0)'); }
        g.fillStyle = sg; g.fillRect(X, Y, W, H);
        var roots = [hero.querySelector('.hero-inner'), nav].filter(Boolean);
        roots.forEach(function(root){ [root].concat([].slice.call(root.querySelectorAll('*'))).forEach(function(el){ if(shown(el)) box(el); }); });
        if(nav){
          var li = nav.querySelector('.logo .on-dark');
          if(li && logo.complete && logo.naturalWidth){ var r = li.getBoundingClientRect(), a = logo.naturalWidth/logo.naturalHeight;
            var w = r.width, h = w/a; if(h > r.height){ h = r.height; w = h*a; } g.drawImage(logo, r.left*k, (r.top + (r.height-h)/2)*k, w*k, h*k); }
          var cur = nav.querySelector('.nav-links a[aria-current]');
          if(cur && shown(cur)){ var ar = cur.getBoundingClientRect(), pa = getComputedStyle(cur, '::after');
            g.fillStyle = pa.backgroundColor; g.fillRect(ar.left*k, (ar.bottom - (parseFloat(pa.height)||1))*k, ar.width*k, (parseFloat(pa.height)||1)*k); }
        }
        roots.forEach(function(root){ var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), n; while((n = w.nextNode())) text(n); });
        tex.needsUpdate = true;
      }
      paint();
      logo.onload = paint;
      if(document.fonts && document.fonts.ready) document.fonts.ready.then(paint);
      window.__tnHud = c;   /* for QA: lets tests compare the painted copy with the page */
      return {tex:tex, paint:paint};
    }
    var hud = paintHero();
    var screenM = new THREE.MeshBasicMaterial({map:hud.tex, transparent:true, opacity:0, toneMapped:false, fog:false});
    var screen = new THREE.Mesh(new THREE.PlaneGeometry(SW-2*BZ, SH-2*BZ), screenM); screen.position.set(0, 0, ST/2+0.004); frame.add(screen);
    var wakeM = new THREE.MeshBasicMaterial({color:0xFFE2B0, transparent:true, opacity:0, blending:THREE.AdditiveBlending, depthWrite:false});
    var wake = new THREE.Mesh(new THREE.PlaneGeometry(SW-2*BZ, SH-2*BZ), wakeM); wake.position.set(0, 0, ST/2+0.006); frame.add(wake);
    // soft pool of light on the floor beneath the screen
    var poolC = document.createElement('canvas'); poolC.width = poolC.height = 256; var pg = poolC.getContext('2d'); var pgr = pg.createRadialGradient(128,128,0,128,128,128); pgr.addColorStop(0,'rgba(201,168,106,.55)'); pgr.addColorStop(1,'rgba(201,168,106,0)'); pg.fillStyle = pgr; pg.fillRect(0,0,256,256);
    var poolM = new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(poolC), transparent:true, opacity:0, blending:THREE.AdditiveBlending, depthWrite:false});
    var pool = new THREE.Mesh(new THREE.PlaneGeometry(4.5, 2.2), poolM); pool.rotation.x = -Math.PI/2; pool.position.set(0, 0.002, 0.6); scene.add(pool);
    scene.add(new THREE.AmbientLight(0x404050, 0.5));
    var keyL = new THREE.DirectionalLight(0xffe0b0, 0.8); keyL.position.set(2, 3, 3); scene.add(keyL);
    var rimL = new THREE.DirectionalLight(0x8fb0ff, 0.45); rimL.position.set(-3, 2, -2); scene.add(rimL);
    var screenL = new THREE.PointLight(0xC9A86A, 0, 4, 2); screenL.position.set(0, CY, 0.8); scene.add(screenL);

    var composer = null, bloom = null;
    if(hasPost && THREE.EffectComposer && THREE.UnrealBloomPass){ composer = new THREE.EffectComposer(renderer); composer.addPass(new THREE.RenderPass(scene, camera));
      bloom = new THREE.UnrealBloomPass(new THREE.Vector2(stage.clientWidth, stage.clientHeight), 0.55, 0.5, 0.6); composer.addPass(bloom);
      /* v2: composer render targets are linear — convert back to sRGB so the last frame matches the page's colours */
      if(THREE.GammaCorrectionShader && THREE.ShaderPass) composer.addPass(new THREE.ShaderPass(THREE.GammaCorrectionShader)); }

    // ── timeline ──
    var T = MOBILE ? {gather:0.85, draw:1.65, solid:2.15, wake:2.65, fly:3.35} : {gather:0.95, draw:1.9, solid:2.5, wake:3.0, fly:3.9};
    function ez(x){ x=Math.max(0,Math.min(1,x)); return x*x*(3-2*x); }
    function eo(x){ x=Math.max(0,Math.min(1,x)); return 1-Math.pow(1-x,3); }
    function win(t,a,b){ return ez((t-a)/(b-a)); }
    var camA = new THREE.Vector3(2.2, 2.3, 4.6), camB = new THREE.Vector3(0.0, CY+0.05, 4.2), look = new THREE.Vector3(0, CY, 0);
    var SC = new THREE.Vector3(0, CY, ST/2 + 0.004),   /* the glass surface itself, not the slab */ SN = new THREE.Vector3(0,0,1);
    function resize(){ var w=stage.clientWidth,h=stage.clientHeight; renderer.setSize(w,h,false); camera.aspect=w/h; camera.updateProjectionMatrix(); if(composer) composer.setSize(w,h); }
    resize(); window.addEventListener('resize', resize);
    var t0 = performance.now(), tt = 0;
    function skip(){ t0 = Math.min(t0, performance.now() - T.wake*1000); }
    stage.addEventListener('click', skip); stage.addEventListener('touchstart', skip, {passive:true});
    var skipBtn = document.getElementById('intro-skip'); if(skipBtn) skipBtn.addEventListener('click', function(e){ e.stopPropagation(); skip(); });

    function renderFrame(){   /* renamed: v1 named this 'frame', which the 'var frame' group shadowed — the intro threw on its first frame */
      var t = (performance.now() - t0)/1000; tt += 0.008;
      // 1 · gather
      var g1 = eo(win(t, 0, T.gather)); var pa = fg.attributes.position.array;
      for(var i=0;i<FN;i++){ var e = ez(Math.min(1, g1*1.2 - (i%9)*0.02)); var jit = (1-e)*0.06;
        pa[i*3] = fS[i*3] + (fE[i*3]-fS[i*3])*e + Math.sin(tt*3+i)*jit; pa[i*3+1] = fS[i*3+1] + (fE[i*3+1]-fS[i*3+1])*e; pa[i*3+2] = fS[i*3+2] + (fE[i*3+2]-fS[i*3+2])*e + Math.cos(tt*2.7+i)*jit; }
      fg.attributes.position.needsUpdate = true;
      frags.material.opacity = 0.9*(1 - win(t, T.draw, T.solid));
      grid.material.opacity = 0.05*win(t, 0.3, T.gather)*(1 - win(t, T.wake, T.fly));
      // 2 · draw
      var d = win(t, T.gather*0.55, T.draw);
      mainL.geometry.setDrawRange(0, Math.floor(L.length*d)); dimL.geometry.setDrawRange(0, Math.floor(DIM.length*win(t, T.draw-0.35, T.draw+0.1)));
      labels.forEach(function(s,i){ s.material.opacity = 0.9*win(t, T.draw-0.25+i*0.07, T.draw+0.2)*(1 - win(t, T.solid, T.wake)); });
      for(var k=0;k<AN;k++){ var u = Math.min(0.999, Math.max(0, d - k*0.04)); agents[k].position.copy(ptOn(u)); agents[k].material.opacity = (d>0.01 && d<0.995) ? 0.95 : 0; }
      // 3 · solidify (glass + brass bezel); lines fade back; crosshair vanishes with them
      var so = win(t, T.draw-0.05, T.solid);
      glassM.opacity = so; bezelM.opacity = so; mainL.material.opacity = 1 - 0.85*so; dimL.material.opacity = 0.55*(1 - so);
      poolM.opacity = 0.7*so*(1 - win(t, T.wake, T.fly));
      // 4 · wake: a gold line ignites and opens; the live hero fades up
      var wk = win(t, T.solid, T.wake);
      wake.scale.set(1, Math.max(0.006, 0.012 + 0.988*ez(Math.min(1, wk*1.5))), 1); wakeM.opacity = wk < 0.45 ? wk*1.8 : 0.85*(1 - wk);
      screenM.opacity = win(t, T.solid+0.18, T.wake); screenL.intensity = 1.6*screenM.opacity;
      // 5 · camera: from the blueprint angle to front-on, then through the glass
      var orb = ez(win(t, T.gather*0.4, T.solid)); var pos = camA.clone().lerp(camB, orb);
      var vfov = camera.fov*Math.PI/180, hfov = 2*Math.atan(Math.tan(vfov/2)*camera.aspect), dEnd = ((SW-2*BZ)/2)/Math.tan(hfov/2);
      var fly = ez(win(t, T.wake, T.fly)); pos.lerp(SC.clone().add(SN.clone().multiplyScalar(dEnd)), fly);
      camera.position.copy(pos); camera.lookAt(look);
      if(fly > 0){ mainL.material.opacity *= (1 - fly); bezelM.opacity = so * (1 - fly); }
      if(bloom) bloom.strength = 0.55*(1 - fly);
      /* last stretch of the fly-in: bloom is already at zero, so render straight to screen (no 8-bit banding) */
      if(composer && fly < 0.9) composer.render(); else renderer.render(scene, camera);
      if(cap) cap.style.opacity = t < T.wake ? '1' : '0';
      if(t >= T.fly) finish();
    }
    (function loop(){ if(done) return; requestAnimationFrame(loop); renderFrame(); })();

  }
})();
