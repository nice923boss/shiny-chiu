/* WebGL image layer: every img[data-gl] is redrawn on one fixed canvas as a
   bending, rippling plane (scroll velocity bend, RGB split, hover ripple,
   curved reveal wipe). The DOM image stays in place as layout + fallback and is
   only hidden (.is-gl) once its plane has actually been drawn.
   Disabled on file://, touch devices, reduced motion and without WebGL2. */
(function () {
  'use strict';

  const App = window.App;
  const { env, clamp, lerp, $$ } = App;
  const api = (App.gl = { on: false, scan() {} });
  if (env.file || env.reduced || !env.fine) return;

  const canvas = document.getElementById('gl');
  let gl = null;
  try {
    gl = canvas && canvas.getContext('webgl2', { alpha: true, antialias: true, premultipliedAlpha: true });
  } catch (err) {
    gl = null;
  }
  if (!gl || !window.createImageBitmap) return;

  const VS = `#version 300 es
in vec2 aUv;
uniform vec4 uRect;
uniform vec2 uView;
uniform float uBend;
out vec2 vUv;
void main() {
  vUv = aUv;
  vec2 p = uRect.xy + aUv * uRect.zw;
  p.y += sin(aUv.x * 3.14159265) * uBend;
  gl_Position = vec4(p.x / uView.x * 2.0 - 1.0, 1.0 - p.y / uView.y * 2.0, 0.0, 1.0);
}`;

  const FS = `#version 300 es
precision highp float;
in vec2 vUv;
uniform sampler2D uTex;
uniform vec2 uCover;
uniform vec2 uOffset;
uniform vec2 uMouse;
uniform vec2 uSize;
uniform float uHover;
uniform float uVel;
uniform float uReveal;
uniform float uAlpha;
uniform float uTime;
uniform float uRadius;
out vec4 outColor;

float roundBox(vec2 p, vec2 b, float r) {
  vec2 q = abs(p) - b + r;
  return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
}

void main() {
  float settle = 1.0 - uReveal;
  vec2 uv = vUv;
  vec2 c = uv - 0.5;
  uv = 0.5 + c * (1.0 - 0.045 * uHover - 0.14 * settle * settle);

  vec2 dm = vUv - uMouse;
  dm.x *= uSize.x / uSize.y;
  float d = length(dm);
  float wave = sin(d * 26.0 - uTime * 3.2) * smoothstep(0.42, 0.0, d) * uHover;
  uv += dm / (d + 1e-4) * wave * 0.0045;

  vec2 t = uv * uCover + uOffset;
  float s = uVel * 0.014;
  vec4 base = texture(uTex, t);
  float r = texture(uTex, t + vec2(0.0, s)).r;
  float b = texture(uTex, t - vec2(0.0, s)).b;
  vec3 col = vec3(r, base.g, b);

  float edge = 1.0 - vUv.y + sin(vUv.x * 3.14159265) * 0.1 * settle;
  float rr = uReveal * 1.15;
  float mask = 1.0 - smoothstep(rr - 0.15, rr, edge);

  vec2 px = (vUv - 0.5) * uSize;
  float aa = 1.0 - smoothstep(-0.75, 0.75, roundBox(px, uSize * 0.5, uRadius));

  float a = mask * aa * uAlpha;
  outColor = vec4(col * a, a);
}`;

  function compile(type, src) {
    const sh = gl.createShader(type);
    gl.shaderSource(sh, src);
    gl.compileShader(sh);
    if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw new Error('[gl] shader: ' + gl.getShaderInfoLog(sh));
    return sh;
  }
  let prog;
  try {
    prog = gl.createProgram();
    gl.attachShader(prog, compile(gl.VERTEX_SHADER, VS));
    gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, FS));
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error('[gl] link: ' + gl.getProgramInfoLog(prog));
  } catch (err) {
    console.error(err);
    return;
  }
  gl.useProgram(prog);
  const U = {};
  ['uRect', 'uView', 'uBend', 'uTex', 'uCover', 'uOffset', 'uMouse', 'uSize', 'uHover', 'uVel', 'uReveal', 'uAlpha', 'uTime', 'uRadius']
    .forEach((n) => (U[n] = gl.getUniformLocation(prog, n)));

  // 32 x 16 grid in uv space
  const GX = 32, GY = 16;
  const verts = [], idx = [];
  for (let y = 0; y <= GY; y++) for (let x = 0; x <= GX; x++) verts.push(x / GX, y / GY);
  for (let y = 0; y < GY; y++) {
    for (let x = 0; x < GX; x++) {
      const i = y * (GX + 1) + x;
      idx.push(i, i + 1, i + GX + 1, i + 1, i + GX + 2, i + GX + 1);
    }
  }
  const vao = gl.createVertexArray();
  gl.bindVertexArray(vao);
  const vb = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, vb);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(verts), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(prog, 'aUv');
  gl.enableVertexAttribArray(loc);
  gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  const ib = gl.createBuffer();
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib);
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(idx), gl.STATIC_DRAW);
  const COUNT = idx.length;

  gl.enable(gl.BLEND);
  gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  gl.uniform1i(U.uTex, 0);

  // ------------------------------------------------------------------ planes
  const planes = [];
  const byEl = new WeakMap();
  let lost = false;
  const dpr = () => Math.min(2, window.devicePixelRatio || 1);

  const parseFocus = (img) => {
    const m = (img.style.objectPosition || '').match(/([\d.]+)%\s+([\d.]+)%/);
    return m ? [parseFloat(m[1]) / 100, parseFloat(m[2]) / 100] : [0.5, 0.5];
  };

  function drop(p) {
    clearTimeout(p.evict);
    if (p.tex) gl.deleteTexture(p.tex);
    p.tex = null;
    p.ready = p.shown = false;
    p.img.classList.remove('is-gl');
  }

  function upload(p) {
    const img = p.img;
    if (lost || p.loading || p.failed || !img.naturalWidth) return;
    p.loading = true;
    const want = Math.ceil((img.getBoundingClientRect().width || 600) * dpr() * 1.15);
    const w = clamp(want, 64, Math.min(2048, img.naturalWidth));
    createImageBitmap(img, { resizeWidth: w, resizeQuality: 'high' }).then((bm) => {
      p.loading = false;
      if (lost || !p.vis) return bm.close();
      if (!p.tex) p.tex = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, p.tex);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, bm);
      gl.generateMipmap(gl.TEXTURE_2D);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      p.iw = bm.width;
      p.ih = bm.height;
      bm.close();
      p.ready = true;
    }).catch((err) => {
      p.loading = false;
      p.failed = true;
      console.warn('[gl] texture skipped, DOM image kept:', img.currentSrc, err);
    });
  }

  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      const p = byEl.get(e.target);
      if (!p) return;
      p.vis = e.isIntersecting;
      clearTimeout(p.evict);
      if (p.vis) {
        if (!p.ready) upload(p);
      } else if (p.tex) {
        p.evict = setTimeout(() => !p.vis && drop(p), 2500);
      }
    });
  }, { rootMargin: '60% 0px 60% 0px' });

  function add(img) {
    if (byEl.has(img)) return;
    const p = {
      img, tex: null, vis: false, ready: false, shown: false,
      hover: 0, reveal: 0, alpha: 1, mx: 0.5, my: 0.5, radius: 0,
      focus: parseFocus(img), host: img.closest('[data-reveal]'),
    };
    byEl.set(img, p);
    planes.push(p);
    io.observe(img);
    img.addEventListener('load', () => {
      if (!p.vis) return;
      p.ready = false;
      p.failed = false;
      upload(p);
    });
    measure(p);
  }
  function measure(p) {
    p.radius = parseFloat(getComputedStyle(p.img).borderTopLeftRadius) || 0;
  }
  api.scan = (scope = document) => $$('img[data-gl]', scope).forEach(add);
  App.onLayout(() => planes.forEach(measure));

  // ------------------------------------------------------------------ render
  let bend = 0, vel = 0, time = 0, cleared = true;
  App.loop((dt) => {
    if (lost) return;
    time += dt / 60;
    const k = 1 - Math.pow(0.86, dt);
    const v = clamp(App.scroll.v, -80, 80);
    bend = lerp(bend, v * 0.35, k);
    vel = lerp(vel, v / 80, k);

    const ratio = dpr();
    const cw = canvas.clientWidth, ch = canvas.clientHeight;
    const W = Math.round(cw * ratio), H = Math.round(ch * ratio);
    if (canvas.width !== W || canvas.height !== H) {
      canvas.width = W;
      canvas.height = H;
    }
    gl.viewport(0, 0, W, H);

    let drew = false;
    const px = App.pointer.x, py = App.pointer.y, locked = App.scroll.locked;
    for (let i = planes.length - 1; i >= 0; i--) {
      const p = planes[i];
      if (p.img.isConnected) continue;
      io.unobserve(p.img);
      drop(p);
      planes.splice(i, 1);
    }
    // document order: a later figure (higher z-index, e.g. .about__fig--b) covers an earlier one, as the DOM images do
    for (const p of planes) {
      if (!p.vis || !p.ready || p.img.offsetParent === null) continue;
      const r = p.img.getBoundingClientRect();
      if (r.width < 2 || r.bottom < -120 || r.top > ch + 120) continue;

      if (!drew) {
        gl.clearColor(0, 0, 0, 0);
        gl.clear(gl.COLOR_BUFFER_BIT);
        drew = true;
      }
      const inside = !locked && px >= r.left && px <= r.right && py >= r.top && py <= r.bottom;
      p.hover = lerp(p.hover, inside ? 1 : 0, 1 - Math.pow(0.9, dt));
      if (inside) {
        p.mx = lerp(p.mx, (px - r.left) / r.width, 0.2);
        p.my = lerp(p.my, (py - r.top) / r.height, 0.2);
      }
      const revealGoal = !p.host || p.host.classList.contains('is-in') ? 1 : 0;
      p.reveal = revealGoal ? Math.min(1, p.reveal + 0.014 * dt * (1.4 - p.reveal)) : 0;
      const hidden = p.img.closest('.is-out, .is-hidden, [hidden]');
      p.alpha = lerp(p.alpha, hidden ? 0 : 1, 1 - Math.pow(0.82, dt));

      const pa = r.width / r.height, ia = p.iw / p.ih;
      const cx = pa > ia ? 1 : pa / ia, cy = pa > ia ? ia / pa : 1;
      gl.uniform4f(U.uRect, r.left, r.top, r.width, r.height);
      gl.uniform2f(U.uView, cw, ch);
      gl.uniform1f(U.uBend, bend * Math.min(1, r.height / 500));
      gl.uniform2f(U.uCover, cx, cy);
      gl.uniform2f(U.uOffset, (1 - cx) * p.focus[0], (1 - cy) * p.focus[1]);
      gl.uniform2f(U.uMouse, p.mx, p.my);
      gl.uniform2f(U.uSize, r.width, r.height);
      gl.uniform1f(U.uHover, p.hover);
      gl.uniform1f(U.uVel, vel);
      gl.uniform1f(U.uReveal, p.reveal);
      gl.uniform1f(U.uAlpha, p.alpha);
      gl.uniform1f(U.uTime, time);
      gl.uniform1f(U.uRadius, p.radius);
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, p.tex);
      gl.drawElements(gl.TRIANGLES, COUNT, gl.UNSIGNED_SHORT, 0);
      if (!p.shown) {
        p.shown = true;
        p.img.classList.add('is-gl');
      }
    }
    if (drew) cleared = false;
    else if (!cleared) {
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT);
      cleared = true;
    }
  });

  canvas.addEventListener('webglcontextlost', (e) => {
    e.preventDefault();
    lost = true;
    api.on = false;
    planes.forEach((p) => {
      p.tex = null;
      p.ready = p.shown = false;
      p.img.classList.remove('is-gl');
    });
    document.documentElement.classList.remove('has-gl');
    console.warn('[gl] context lost: falling back to DOM images');
  });

  api.on = true;
  document.documentElement.classList.add('has-gl');
  App.on('ready', () => api.scan());
})();
