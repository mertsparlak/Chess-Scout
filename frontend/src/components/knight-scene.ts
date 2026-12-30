import {
  Mesh,
  OrthographicCamera,
  PlaneGeometry,
  Scene,
  ShaderMaterial,
  WebGLRenderer,
  MathUtils,
} from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

// Red stores baked ambient occlusion, green selects the polished brass inlays.
const bronze = {
  vertexShader: `
    attribute vec4 color;
    varying vec3 n;
    varying vec2 surface;
    void main() {
      n = normalMatrix * normal;
      surface = color.rg;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.);
    }
  `,
  fragmentShader: `
    varying vec3 n;
    varying vec2 surface;

    float lobe(vec3 a, vec3 b, float power) {
      return pow(max(dot(a,normalize(b)),0.),power);
    }
    void main() {
      vec3 N = normalize(n);
      vec3 R = reflect(vec3(0,0,-1),N);
      float ao = surface.x;
      float gold = surface.y;
      float edge = pow(1.-clamp(N.z,0.,1.),3.);
      vec3 metal = mix(vec3(.66,.38,.145),vec3(1.,.64,.26),gold);
      // A large key above the muzzle and two narrower studio reflectors.
      float key = lobe(N,vec3(-.9,1.,.42),1.6);
      float soft = lobe(R,vec3(-.94,.52,.08),5.);
      float strip = lobe(R,vec3(-.96,.28,-.24),32.);
      float rim = lobe(R,vec3(.9,.35,-.94),8.);
      float top = lobe(R,vec3(.22,.95,-.29),13.);
      float fill = lobe(R,vec3(.3,-.8,.02),6.);
      vec3 c = metal * (.008 + key*.18 + .044*max(N.y,0.) + .14*edge);
      c += vec3(.32,.37,.44) * (.012+.05*max(N.x,0.));
      c += metal*(soft*.54 + strip*2.5 + top*2.9 + rim*3.85 + fill*.11);
      c += vec3(.34,.28,.18)*(strip+rim+top);
      float band = exp(-90.*pow(abs(R.x+.62),2.)) * smoothstep(-.35,.58,R.y);
      c += metal*band*.56 + metal*gold*(.25+2.*soft);
      c *= ao*ao*ao * mix(.86,1.8,gold);
      c *= .9 + .2*fract(52.982*fract(dot(gl_FragCoord.xy, vec2(.06711,.00584))));
      c = c / (c+.87);
      gl_FragColor = vec4(c,1.);
      #include <colorspace_fragment>
    }
  `,
};

export async function mountKnight(
  canvas: HTMLCanvasElement,
  signal: AbortSignal,
) {
  const file = await fetch("/knight.glb", { signal });
  if (!file.ok) throw new Error("Knight model unavailable");
  const { scene: model } = await new GLTFLoader().parseAsync(
    await file.arrayBuffer(),
    "",
  );
  if (signal.aborted) return;
  const context = canvas.getContext("webgl2", {
    antialias: true,
    alpha: true,
    powerPreference: "low-power",
  });
  if (!context) return;
  const renderer = new WebGLRenderer({ canvas, context, alpha: true });
  const scene = new Scene();
  const camera = new OrthographicCamera(-2.38, 2.38, 2.38, -2.38, 0.1, 30);
  camera.position.set(0, 4.17, 12);
  camera.lookAt(0, 1.94, 0);
  const material = new ShaderMaterial(bronze);
  model.traverse((child) => {
    if (child instanceof Mesh) {
      child.material.dispose();
      child.material = material;
    }
  });
  scene.add(model);

  const floor = new Mesh(
    new PlaneGeometry(8, 8),
    new ShaderMaterial({
      transparent: true,
      vertexShader: `
      varying vec2 p;
      void main(){
        p=position.xy;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
      fragmentShader: `
      varying vec2 p;
      void main(){
        float d=length(p);
        vec2 pos=fract((p+.51)/2.04);
        float board=abs(step(.5,pos.x)-step(.5,pos.y));
        float a=1.-smoothstep(.85,2.36,length(p*vec2(1.,.8)));
        float shadow=smoothstep(.97,1.39,d);
        gl_FragColor=vec4(mix(vec3(.007,.006,.005),vec3(.32,.245,.165)*(.28+.72*board),shadow),a);
      }`,
    }),
  );
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -0.005;
  scene.add(floor);

  let frame = 0,
    last = 0,
    visible = false;
  const home = 0.48,
    turn = 2 * Math.PI;
  let angle = home,
    target = home,
    pointer = -1,
    start = 0;
  let entrance: number | undefined;
  function restingAngle() {
    return home + Math.round((angle - home) / turn) * turn;
  }
  function render(now: number) {
    frame = 0;
    const dt = Math.min((now - last) / 1000, 0.05);
    last = now;
    angle = MathUtils.damp(angle, target, pointer === -1 ? 5 : 18, dt);
    entrance ??= now;
    const progress = Math.min((now - entrance) / 1450, 1);
    model.rotation.y = angle - 0.21 * Math.sin(progress * Math.PI) ** 2;
    renderer.render(scene, camera);
    canvas.style.opacity = "1";
    if (progress < 1 || Math.abs(angle - target) > 0.0005) request();
  }
  function request() {
    if (!frame && !context?.isContextLost() && visible && !document.hidden)
      frame = requestAnimationFrame(render);
  }
  const resize = new ResizeObserver(() => {
    const size = Math.round(canvas.clientWidth * Math.min(devicePixelRatio, 2));
    renderer.setSize(size, size, false);
    request();
  });
  resize.observe(canvas);
  const observer = new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    request();
  });
  observer.observe(canvas);
  document.addEventListener("visibilitychange", request, { signal });
  canvas.classList.add("touch-pan-y", "cursor-grab", "active:cursor-grabbing");
  canvas.addEventListener(
    "pointerdown",
    (e) => {
      if (!e.isPrimary || e.button !== 0) return;
      pointer = e.pointerId;
      start = e.clientX;
      canvas.setPointerCapture(pointer);
    },
    { signal },
  );
  canvas.addEventListener(
    "pointermove",
    (e) => {
      if (e.pointerId === pointer) {
        target += ((e.clientX - start) * 5) / canvas.clientWidth;
        start = e.clientX;
      } else if (pointer === -1 && e.pointerType === "mouse") {
        target = restingAngle() + (e.offsetX / canvas.clientWidth - 0.5) * 1.15;
      }
      request();
    },
    { signal },
  );
  function reset() {
    pointer = -1;
    target = restingAngle();
    request();
  }
  canvas.addEventListener("lostpointercapture", reset, { signal });
  canvas.addEventListener(
    "pointerleave",
    () => {
      if (pointer === -1) reset();
    },
    { signal },
  );
  canvas.addEventListener(
    "webglcontextlost",
    () => {
      canvas.style.opacity = "0";
    },
    { signal },
  );
  canvas.addEventListener("webglcontextrestored", request, { signal });
  signal.addEventListener(
    "abort",
    () => {
      cancelAnimationFrame(frame);
      canvas.classList.remove(
        "touch-pan-y",
        "cursor-grab",
        "active:cursor-grabbing",
      );
      resize.disconnect();
      observer.disconnect();
      model.traverse((child) => {
        if (child instanceof Mesh) child.geometry.dispose();
      });
      material.dispose();
      floor.geometry.dispose();
      floor.material.dispose();
      renderer.dispose();
    },
    { once: true },
  );
}
