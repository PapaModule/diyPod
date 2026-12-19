// Podgląd obudowy: siatki z hardware/case/rysunki.py, rysuje three.js r128 (globalne THREE).
function showCase(canvas, data, screenUrl) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
  renderer.outputEncoding = THREE.sRGBEncoding;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(28, 1, 10, 2000), root = new THREE.Group();
  scene.add(root, new THREE.HemisphereLight(0xffffff, 0x8a7f86, 0.75));
  const sun = new THREE.DirectionalLight(0xffffff, 0.55);
  sun.position.set(-120, 180, 260);
  scene.add(sun);
  // o ile każda warstwa odsuwa się przy rozłożeniu
  const layer = { "plexi": 88, "DAC": 70, "przód": 48, "ekran": 22, "kółko": 22, "Raspberry Pi": -14, "ładowarka": -14, "ogniwo": -14, "tył": -62 };
  const state = { kind: "24", open: 1, yaw: -0.85, pitch: 0.35 };
  const add = (name, mesh) => {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(mesh.v, 3));
    g.setIndex(mesh.f);
    const flat = g.toNonIndexed();
    flat.computeVertexNormals();
    const clear = name === "plexi";
    const body = new THREE.Mesh(flat, new THREE.MeshStandardMaterial({ color: data.colors[name], roughness: clear ? 0.1 : 0.75, transparent: clear, opacity: clear ? 0.12 : 1, depthWrite: !clear }));
    body.add(new THREE.LineSegments(new THREE.EdgesGeometry(flat, 35), new THREE.LineBasicMaterial({ color: 0x16202a, transparent: true, opacity: 0.45 })));
    body.userData.layer = layer[name];
    root.add(body);
    return body;
  };
  const draw = () => {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.position.set(0, 0, (330 + 110 * state.open) * Math.max(1, 1.15 / camera.aspect));
    camera.updateProjectionMatrix();
    root.rotation.set(state.pitch, state.yaw, 0);
    root.children.forEach(b => { b.position.z = b.userData.layer * state.open + 8; });
    renderer.render(scene, camera);
  };
  const build = () => {
    root.clear();
    const { screen: [w, h, y], parts } = data.versions[state.kind];
    for (const [name, mesh] of Object.entries(parts)) {
      const body = add(name, mesh);
      if (name !== "ekran") continue;
      const image = new THREE.TextureLoader().load(screenUrl, draw);
      image.encoding = THREE.sRGBEncoding;
      const picture = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: image }));
      picture.position.set(0, y, -1.6);
      body.add(picture);
    }
    draw();
  };
  let from = null;
  canvas.addEventListener("pointerdown", e => { from = [e.clientX, e.clientY, state.yaw, state.pitch]; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener("pointermove", e => {
    if (!from) return;
    state.yaw = from[2] + (e.clientX - from[0]) / 120;
    state.pitch = Math.max(-1.4, Math.min(1.4, from[3] + (e.clientY - from[1]) / 120));
    draw();
  });
  for (const end of ["pointerup", "pointercancel"]) canvas.addEventListener(end, () => { from = null; });
  canvas.addEventListener("keydown", e => {
    const turn = { ArrowLeft: [-0.15, 0], ArrowRight: [0.15, 0], ArrowUp: [0, -0.15], ArrowDown: [0, 0.15] }[e.key];
    if (!turn) return;
    e.preventDefault();
    state.yaw += turn[0];
    state.pitch = Math.max(-1.4, Math.min(1.4, state.pitch + turn[1]));
    draw();
  });
  new ResizeObserver(draw).observe(canvas);
  build();
  return change => { const kind = state.kind; Object.assign(state, change); if (state.kind !== kind) build(); else draw(); };
}
