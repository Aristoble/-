import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

export function initScene(container) {
  const scene = new THREE.Scene();
  scene.background = null;

  const width = container.clientWidth || 520;
  const height = container.clientHeight || 650;
  const camera = new THREE.PerspectiveCamera(34, width / height, 0.1, 100);
  camera.position.set(3.2, 2.3, 6.5);
  camera.lookAt(0, 0.4, 0);

  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(width, height);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  container.classList.add("three-active");
  container.appendChild(renderer.domElement);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.target.set(0, 0.4, 0);
  controls.minDistance = 4;
  controls.maxDistance = 9;
  controls.maxPolarAngle = Math.PI * 0.82;
  controls.update();

  scene.add(new THREE.AmbientLight(0xffffff, 0.3));
  scene.add(new THREE.HemisphereLight(0xffffff, 0xb8c7dc, 0.75));

  const key = new THREE.DirectionalLight(0xffffff, 1.65);
  key.position.set(-4.2, 5.6, 4.8);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  key.shadow.camera.near = 0.5;
  key.shadow.camera.far = 18;
  key.shadow.camera.left = -4;
  key.shadow.camera.right = 4;
  key.shadow.camera.top = 4;
  key.shadow.camera.bottom = -4;
  scene.add(key);

  const fill = new THREE.DirectionalLight(0x9fc4ff, 0.42);
  fill.position.set(4.2, 2.1, 3.8);
  scene.add(fill);

  const rim = new THREE.DirectionalLight(0xffffff, 0.52);
  rim.position.set(0, 3.4, -5.2);
  scene.add(rim);

  const ground = new THREE.Mesh(
    new THREE.CircleGeometry(3.35, 128),
    new THREE.ShadowMaterial({ color: 0x8fa4c0, transparent: true, opacity: 0.18 })
  );
  ground.rotation.x = -Math.PI / 2;
  ground.position.y = -2.1;
  ground.position.z = -0.12;
  ground.receiveShadow = true;
  scene.add(ground);

  const floorTint = new THREE.Mesh(
    new THREE.CircleGeometry(3.25, 128),
    new THREE.MeshBasicMaterial({ color: 0xeaf4ff, transparent: true, opacity: 0.42, depthWrite: false })
  );
  floorTint.rotation.x = -Math.PI / 2;
  floorTint.position.copy(ground.position);
  floorTint.position.y += 0.004;
  scene.add(floorTint);

  const resizeObserver = new ResizeObserver(() => {
    const nextWidth = container.clientWidth || width;
    const nextHeight = container.clientHeight || height;
    camera.aspect = nextWidth / nextHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(nextWidth, nextHeight);
  });
  resizeObserver.observe(container);

  return {
    THREE,
    scene,
    camera,
    renderer,
    controls,
    render() {
      controls.update();
      renderer.render(scene, camera);
    }
  };
}
