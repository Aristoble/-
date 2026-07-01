import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

// Current model boundary:
// - The webpage currently uses the Blender-exported static reference GLB:
//   ./assets/models/four-stroke-engine/engine-reference-static.glb
// - That GLB is for visual reference only and is marked as staticReference.
// - staticReference models are intentionally skipped by engineAnimation.js.
// - The procedural Three.js geometry below is retained as historical fallback code,
//   but it is not the current primary modeling route.
export function createEngineModel(context) {
  const { THREE, scene } = context;
  const root = new THREE.Group();
  root.rotation.set(0.02, -0.08, 0);
  root.position.y = -0.02;
  scene.add(root);

  const parts = {};
  const asset = {
    ready: false,
    mixer: null,
    model: null,
    parts: {}
  };

  const material = {
    shell: new THREE.MeshStandardMaterial({ color: 0x87929f, metalness: 0.46, roughness: 0.58 }),
    shellDark: new THREE.MeshStandardMaterial({ color: 0x5d6a78, metalness: 0.42, roughness: 0.62 }),
    cavity: new THREE.MeshStandardMaterial({ color: 0x162232, metalness: 0.24, roughness: 0.72 }),
    liner: new THREE.MeshPhysicalMaterial({
      color: 0x9fb9d8,
      metalness: 0.08,
      roughness: 0.38,
      transparent: true,
      opacity: 0.36,
      transmission: 0.08,
      depthWrite: false
    }),
    piston: new THREE.MeshStandardMaterial({ color: 0xc5ccd4, metalness: 0.62, roughness: 0.42 }),
    ring: new THREE.MeshStandardMaterial({ color: 0x273445, metalness: 0.48, roughness: 0.52 }),
    shaft: new THREE.MeshStandardMaterial({ color: 0xb7c0ca, metalness: 0.68, roughness: 0.38 }),
    bright: new THREE.MeshStandardMaterial({ color: 0xdce3ea, metalness: 0.56, roughness: 0.34 }),
    blue: new THREE.MeshStandardMaterial({ color: 0x2f7cf6, metalness: 0.18, roughness: 0.42 }),
    red: new THREE.MeshStandardMaterial({ color: 0xe84857, metalness: 0.18, roughness: 0.42 }),
    flame: new THREE.MeshBasicMaterial({ color: 0xffa72f, transparent: true, opacity: 0.62 }),
    edge: new THREE.LineBasicMaterial({ color: 0x334357, transparent: true, opacity: 0.34 })
  };

  function setShadow(object) {
    object.traverse((child) => {
      if (child.isMesh) {
        child.castShadow = true;
        child.receiveShadow = true;
      }
    });
  }

  function register(object, name) {
    object.name = name;
    setShadow(object);
    root.add(object);
    parts[name] = object;
    return object;
  }

  function mesh(name, geometry, mat, position = [0, 0, 0], rotation = [0, 0, 0]) {
    const object = new THREE.Mesh(geometry, mat);
    object.position.set(...position);
    object.rotation.set(...rotation);
    return register(object, name);
  }

  function addEdges(object, opacity = 0.28) {
    const edges = new THREE.LineSegments(new THREE.EdgesGeometry(object.geometry), material.edge.clone());
    edges.material.opacity = opacity;
    object.add(edges);
    return edges;
  }

  function roundedBox(name, width, height, depth, radius, mat, position) {
    const shape = new THREE.Shape();
    const x = -width / 2;
    const y = -height / 2;
    shape.moveTo(x + radius, y);
    shape.lineTo(x + width - radius, y);
    shape.quadraticCurveTo(x + width, y, x + width, y + radius);
    shape.lineTo(x + width, y + height - radius);
    shape.quadraticCurveTo(x + width, y + height, x + width - radius, y + height);
    shape.lineTo(x + radius, y + height);
    shape.quadraticCurveTo(x, y + height, x, y + height - radius);
    shape.lineTo(x, y + radius);
    shape.quadraticCurveTo(x, y, x + radius, y);

    const geometry = new THREE.ExtrudeGeometry(shape, {
      depth,
      bevelEnabled: true,
      bevelSegments: 3,
      bevelSize: Math.min(radius * 0.32, 0.045),
      bevelThickness: 0.035
    });
    geometry.center();
    return mesh(name, geometry, mat, position);
  }

  function cylinderBetween(name, start, end, radius, mat, radialSegments = 32) {
    const a = new THREE.Vector3(...start);
    const b = new THREE.Vector3(...end);
    const direction = b.clone().sub(a);
    const object = new THREE.Mesh(
      new THREE.CylinderGeometry(radius, radius, direction.length(), radialSegments),
      mat
    );
    object.position.copy(a.clone().add(b).multiplyScalar(0.5));
    object.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), direction.normalize());
    return register(object, name);
  }

  function tube(name, points, radius, mat, tubularSegments = 56) {
    const curve = new THREE.CatmullRomCurve3(points.map((point) => new THREE.Vector3(...point)));
    const object = new THREE.Mesh(new THREE.TubeGeometry(curve, tubularSegments, radius, 24, false), mat);
    return register(object, name);
  }

  function spring(name, x, y, z, lean) {
    const points = [];
    const turns = 7;
    const height = 0.72;
    for (let i = 0; i <= 150; i += 1) {
      const t = i / 150;
      const angle = t * Math.PI * 2 * turns;
      points.push(new THREE.Vector3(
        x + Math.cos(angle) * 0.105 + lean * t,
        y - height * t,
        z + Math.sin(angle) * 0.105
      ));
    }
    const object = new THREE.Mesh(
      new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points), 150, 0.014, 8, false),
      material.bright
    );
    return register(object, name);
  }

  function gearTeeth(centerX, centerY, centerZ, count, radius) {
    const group = new THREE.Group();
    for (let i = 0; i < count; i += 1) {
      const angle = (i / count) * Math.PI * 2;
      const tooth = new THREE.Mesh(new THREE.BoxGeometry(0.065, 0.13, 0.1), material.shaft);
      tooth.position.set(centerX, centerY + Math.sin(angle) * radius, centerZ + Math.cos(angle) * radius);
      tooth.rotation.x = angle;
      group.add(tooth);
    }
    setShadow(group);
    root.add(group);
    return group;
  }

  // Historical fallback model:
  // This procedural Three.js geometry remains available if GLB loading fails.
  // The current primary model is the static Blender GLB loaded in loadExternalModel().
  // Engine shell: separate thick pieces leave a clear cutaway window instead of a flat gray box.
  const head = roundedBox("cylinderHead", 2.34, 0.62, 0.54, 0.12, material.shell, [0, 1.56, -0.05]);
  const headCavity = roundedBox("headCavity", 1.72, 0.38, 0.14, 0.1, material.cavity, [0, 1.34, 0.24]);
  const leftColumn = roundedBox("leftCutWall", 0.34, 2.72, 0.54, 0.1, material.shell, [-0.92, 0.03, -0.06]);
  const rightColumn = roundedBox("rightCutWall", 0.34, 2.72, 0.54, 0.1, material.shell, [0.92, 0.03, -0.06]);
  const lowerLip = roundedBox("lowerCylinderLip", 1.76, 0.24, 0.5, 0.08, material.shellDark, [0, -1.02, -0.05]);
  const crankcase = roundedBox("crankcase", 2.18, 1.18, 0.62, 0.18, material.cavity, [0, -1.66, -0.02]);
  [head, headCavity, leftColumn, rightColumn, lowerLip, crankcase].forEach((part) => addEdges(part, 0.22));

  mesh("leftHeadBolt", new THREE.CylinderGeometry(0.11, 0.11, 0.2, 28), material.bright, [-0.55, 1.94, 0.02]);
  mesh("rightHeadBolt", new THREE.CylinderGeometry(0.11, 0.11, 0.2, 28), material.bright, [0.55, 1.94, 0.02]);
  mesh("topCenterPlugNut", new THREE.CylinderGeometry(0.12, 0.12, 0.16, 28), material.bright, [0, 1.93, 0.02]);

  // Cylinder: only this area is transparent; internal mechanical parts remain opaque.
  const liner = mesh("cylinderShell", new THREE.CylinderGeometry(0.55, 0.55, 1.86, 64, 1, true), material.liner, [0, -0.09, 0.18]);
  liner.scale.x = 1.06;
  addEdges(liner, 0.08);
  for (let i = 0; i < 12; i += 1) {
    const angle = (i / 12) * Math.PI * 2;
    const x = Math.cos(angle) * 0.56;
    const z = 0.18 + Math.sin(angle) * 0.56;
    if (z < 0.03) continue;
    cylinderBetween(`linerRib${i}`, [x, -1.0, z], [x, 0.82, z], 0.006, material.bright, 8);
  }

  const chamber = mesh(
    "combustionChamber",
    new THREE.SphereGeometry(0.56, 36, 18, 0, Math.PI * 2, 0, Math.PI / 2),
    material.liner,
    [0, 0.8, 0.21],
    [Math.PI, 0, 0]
  );
  chamber.scale.set(1.08, 0.36, 0.78);

  // Intake/exhaust: smooth pipes plug into the cylinder head instead of floating.
  tube("intake", [[-2.06, 0.92, 0.16], [-1.48, 0.92, 0.16], [-1.16, 0.72, 0.2], [-0.76, 0.73, 0.24]], 0.13, material.blue);
  tube("exhaust", [[0.76, 0.73, 0.24], [1.16, 0.72, 0.2], [1.48, 0.92, 0.16], [2.06, 0.92, 0.16]], 0.13, material.red);
  mesh("intakeCollar", new THREE.CylinderGeometry(0.19, 0.19, 0.18, 32), material.blue, [-0.78, 0.73, 0.24], [0, 0, Math.PI / 2]);
  mesh("exhaustCollar", new THREE.CylinderGeometry(0.19, 0.19, 0.18, 32), material.red, [0.78, 0.73, 0.24], [0, 0, Math.PI / 2]);
  mesh("intakeMouth", new THREE.CylinderGeometry(0.2, 0.15, 0.18, 32), material.blue, [-2.12, 0.92, 0.16], [0, 0, Math.PI / 2]);
  mesh("exhaustMouth", new THREE.CylinderGeometry(0.15, 0.22, 0.18, 32), material.red, [2.12, 0.92, 0.16], [0, 0, Math.PI / 2]);

  // Valve train: symmetric angled stems, thin springs, and disc valve heads.
  parts.intakeValve = cylinderBetween("intakeValve", [-0.48, 1.55, 0.28], [-0.34, 0.84, 0.26], 0.038, material.bright, 20);
  parts.exhaustValve = cylinderBetween("exhaustValve", [0.48, 1.55, 0.28], [0.34, 0.84, 0.26], 0.038, material.bright, 20);
  mesh("intakeValveHead", new THREE.CylinderGeometry(0.17, 0.12, 0.065, 32), material.bright, [-0.36, 0.78, 0.27], [Math.PI / 2, 0, 0.08]);
  mesh("exhaustValveHead", new THREE.CylinderGeometry(0.17, 0.12, 0.065, 32), material.bright, [0.36, 0.78, 0.27], [Math.PI / 2, 0, -0.08]);
  spring("intakeSpring", -0.55, 1.64, 0.28, 0.14);
  spring("exhaustSpring", 0.55, 1.64, 0.28, -0.14);

  mesh("sparkPlugBody", new THREE.CylinderGeometry(0.065, 0.085, 0.76, 28), material.bright, [0, 1.45, 0.33], [0.12, 0, 0]);
  mesh("sparkPlugCeramic", new THREE.CylinderGeometry(0.088, 0.075, 0.28, 28), material.metal, [0, 1.72, 0.29], [0.12, 0, 0]);
  mesh("sparkTip", new THREE.SphereGeometry(0.055, 18, 12), material.flame, [0, 1.05, 0.39]);

  const flameCore = mesh("flame", new THREE.SphereGeometry(0.22, 28, 16), material.flame, [0, 0.68, 0.35]);
  flameCore.scale.set(1, 0.7, 0.8);
  const flameHalo = mesh("flameHalo", new THREE.SphereGeometry(0.36, 28, 16), material.flame.clone(), [0, 0.65, 0.34]);
  flameHalo.material.opacity = 0.18;
  flameHalo.scale.set(1.25, 0.64, 0.9);
  const flameLight = new THREE.PointLight(0xff9d2e, 0.65, 1.8);
  flameLight.position.set(0, 0.66, 0.44);
  root.add(flameLight);
  parts.flame = flameCore;
  parts.flameLight = flameLight;

  // Piston: opaque metal body, rounded top cap, rings and wrist-pin eye.
  parts.piston = mesh("piston", new THREE.CylinderGeometry(0.46, 0.47, 0.38, 64), material.piston, [0, -0.2, 0.25], [Math.PI / 2, 0, 0]);
  const pistonTop = new THREE.Mesh(new THREE.SphereGeometry(0.47, 48, 12, 0, Math.PI * 2, 0, Math.PI / 2), material.piston);
  pistonTop.scale.set(1, 1, 0.18);
  pistonTop.position.z = 0.2;
  parts.piston.add(pistonTop);
  for (let i = 0; i < 3; i += 1) {
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.472, 0.014, 10, 80), material.ring);
    ring.rotation.x = Math.PI / 2;
    ring.position.z = -0.1 + i * 0.075;
    parts.piston.add(ring);
  }
  const pinEye = new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.025, 12, 36), material.ring);
  pinEye.position.z = 0.19;
  parts.piston.add(pinEye);

  // Connecting rod: two eye bearings and a thick tapered-looking shank.
  const rodGroup = new THREE.Group();
  root.add(rodGroup);
  parts.rodGroup = rodGroup;
  const rodBody = new THREE.Mesh(new THREE.BoxGeometry(0.18, 1.22, 0.16), material.shaft);
  rodBody.position.set(0, -0.59, 0.25);
  rodGroup.add(rodBody);
  const rodRib = new THREE.Mesh(new THREE.BoxGeometry(0.08, 1.12, 0.19), material.bright);
  rodRib.position.set(0, -0.59, 0.26);
  rodGroup.add(rodRib);
  const smallEnd = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.038, 14, 44), material.shaft);
  smallEnd.position.set(0, 0.03, 0.25);
  smallEnd.rotation.x = Math.PI / 2;
  rodGroup.add(smallEnd);
  const bigEnd = new THREE.Mesh(new THREE.TorusGeometry(0.25, 0.058, 14, 56), material.shaft);
  bigEnd.position.set(0, -1.2, 0.25);
  bigEnd.rotation.x = Math.PI / 2;
  rodGroup.add(bigEnd);
  setShadow(rodGroup);
  parts.rod = rodBody;

  // Crankshaft: main shaft, bearings, crank webs, offset crank pin and two counterweights.
  const crankGroup = new THREE.Group();
  crankGroup.position.set(0, -1.5, 0.2);
  root.add(crankGroup);
  parts.crankGroup = crankGroup;

  const mainShaft = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 2.12, 48), material.shaft);
  mainShaft.rotation.z = Math.PI / 2;
  crankGroup.add(mainShaft);
  const leftBearing = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.24, 0.22, 48), material.metal);
  leftBearing.position.x = -0.78;
  leftBearing.rotation.z = Math.PI / 2;
  crankGroup.add(leftBearing);
  const rightBearing = leftBearing.clone();
  rightBearing.position.x = 0.78;
  crankGroup.add(rightBearing);

  const webGeometry = new THREE.CylinderGeometry(0.26, 0.26, 0.1, 40);
  webGeometry.scale(0.68, 1.22, 1);
  const crankWebLeft = new THREE.Mesh(webGeometry, material.shaft);
  crankWebLeft.position.set(-0.18, 0.28, 0);
  crankWebLeft.rotation.x = Math.PI / 2;
  crankGroup.add(crankWebLeft);
  const crankWebRight = crankWebLeft.clone();
  crankWebRight.position.x = 0.18;
  crankGroup.add(crankWebRight);
  const counterGeometry = new THREE.CylinderGeometry(0.24, 0.24, 0.1, 36);
  counterGeometry.scale(1.15, 0.62, 1);
  const counterLeft = new THREE.Mesh(counterGeometry, material.shaft);
  counterLeft.position.set(-0.34, -0.2, 0);
  counterLeft.rotation.set(Math.PI / 2, 0, 0.22);
  crankGroup.add(counterLeft);
  const counterRight = counterLeft.clone();
  counterRight.position.x = 0.34;
  counterRight.rotation.z = -0.22;
  crankGroup.add(counterRight);
  parts.crankPin = new THREE.Mesh(new THREE.CylinderGeometry(0.105, 0.105, 0.56, 36), material.bright);
  parts.crankPin.position.set(0, 0.66, 0);
  parts.crankPin.rotation.z = Math.PI / 2;
  crankGroup.add(parts.crankPin);
  setShadow(crankGroup);

  // Thick flywheel with hub and gear teeth, connected to the crankshaft.
  const flywheelGroup = new THREE.Group();
  flywheelGroup.position.set(-1.02, -1.5, 0.18);
  root.add(flywheelGroup);
  const flywheelRim = new THREE.Mesh(new THREE.TorusGeometry(0.54, 0.1, 20, 100), material.shaft);
  flywheelRim.rotation.y = Math.PI / 2;
  flywheelGroup.add(flywheelRim);
  const flywheelHub = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 0.28, 48), material.metal);
  flywheelHub.rotation.z = Math.PI / 2;
  flywheelGroup.add(flywheelHub);
  const flywheelWebA = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.84, 0.12), material.shaft);
  flywheelGroup.add(flywheelWebA);
  const flywheelWebB = flywheelWebA.clone();
  flywheelWebB.rotation.z = Math.PI / 2;
  flywheelGroup.add(flywheelWebB);
  setShadow(flywheelGroup);
  parts.flywheel = flywheelGroup;
  gearTeeth(-1.02, -1.5, 0.18, 32, 0.63);

  function loadExternalModel() {
    const loader = new GLTFLoader();
    loader.load(
      // Current primary asset: static Blender reference model.
      "./assets/models/four-stroke-engine/engine-reference-static.glb",
      (gltf) => {
        const model = gltf.scene;
        model.name = "Teaching_Cutaway_Engine_GLB";
        const glbMaterials = {
          shell: new THREE.MeshStandardMaterial({
            color: 0x9aa3ae,
            metalness: 0.45,
            roughness: 0.62
          }),
          cavity: new THREE.MeshStandardMaterial({
            color: 0x182230,
            metalness: 0.2,
            roughness: 0.78
          }),
          steel: new THREE.MeshStandardMaterial({
            color: 0xc7cdd4,
            metalness: 0.65,
            roughness: 0.38
          }),
          darkSteel: new THREE.MeshStandardMaterial({
            color: 0x343a42,
            metalness: 0.55,
            roughness: 0.52
          }),
          glass: new THREE.MeshPhysicalMaterial({
            color: 0xbfd7ea,
            metalness: 0.15,
            roughness: 0.32,
            transparent: true,
            opacity: 0.3,
            transmission: 0.05,
            depthWrite: false
          }),
          intake: new THREE.MeshStandardMaterial({
            color: 0x2f80ed,
            metalness: 0.35,
            roughness: 0.42
          }),
          exhaust: new THREE.MeshStandardMaterial({
            color: 0xe14d42,
            metalness: 0.35,
            roughness: 0.42
          }),
          combustion: new THREE.MeshStandardMaterial({
            color: 0xffb347,
            emissive: 0xff8a00,
            emissiveIntensity: 0.9,
            roughness: 0.48,
            transparent: true,
            opacity: 0.52,
            depthWrite: false
          })
        };

        function classifyMaterial(child) {
          const objectName = child.name.toLowerCase();
          const materialName = (child.material?.name || "").toLowerCase();
          const key = `${objectName} ${materialName}`;

          if (key.includes("cylinder wall") || key.includes("glass")) return glbMaterials.glass;
          if (key.includes("combustion") || key.includes("spark") || key.includes("glow")) return glbMaterials.combustion;
          if (key.includes("intake") || key.includes("blue")) return glbMaterials.intake;
          if (key.includes("exhaust") || key.includes("red")) return glbMaterials.exhaust;
          if (key.includes("cavity") || key.includes("pocket") || key.includes("shadow") || key.includes("black") || key.includes("dark")) return glbMaterials.cavity;
          if (
            key.includes("piston") ||
            key.includes("rod") ||
            key.includes("crank") ||
            key.includes("flywheel") ||
            key.includes("bearing") ||
            key.includes("shaft") ||
            key.includes("gear") ||
            key.includes("hub") ||
            key.includes("valve") ||
            key.includes("spring") ||
            key.includes("plug") ||
            key.includes("bolt") ||
            key.includes("steel") ||
            key.includes("silver")
          ) {
            return glbMaterials.steel;
          }
          if (
            key.includes("case") ||
            key.includes("shell") ||
            key.includes("casting") ||
            key.includes("head") ||
            key.includes("wall") ||
            key.includes("bridge") ||
            key.includes("jacket") ||
            key.includes("saddle") ||
            key.includes("cover") ||
            key.includes("edge")
          ) {
            return glbMaterials.shell;
          }

          return null;
        }

        model.traverse((child) => {
          if (child.isMesh) {
            child.castShadow = true;
            child.receiveShadow = true;
            const overrideMaterial = classifyMaterial(child);
            if (overrideMaterial) {
              child.material = overrideMaterial;
            } else if (child.material) {
              child.material.transparent = false;
              child.material.opacity = 1;
            }
            child.material.side = THREE.DoubleSide;
            child.material.needsUpdate = true;
          }
        });

        const box = new THREE.Box3().setFromObject(model);
        const size = box.getSize(new THREE.Vector3());
        const center = box.getCenter(new THREE.Vector3());
        const maxDimension = Math.max(size.x, size.y, size.z);
        if (maxDimension > 0) {
          const scale = 3.65 / maxDimension;
          model.scale.setScalar(scale);
          model.position.set(-center.x * scale - 0.14, -center.y * scale - 0.1, -center.z * scale);
        }
        const targetBasis = new THREE.Matrix4().makeBasis(
          new THREE.Vector3(1, 0, 0), // Blender X -> screen right
          new THREE.Vector3(0, 0, -1), // Blender Y -> scene depth
          new THREE.Vector3(0, 1, 0) // Blender Z -> screen up
        );
        model.quaternion.setFromRotationMatrix(targetBasis);

        const find = (name) => model.getObjectByName(name);
        asset.parts = {
          piston: find("Piston_Group"),
          rod: find("ConnectingRod_Group"),
          crankshaft: find("Crankshaft_Group"),
          flywheel: find("Flywheel_Group"),
          intakeValve: find("IntakeValve_Group"),
          exhaustValve: find("ExhaustValve_Group"),
          combustion: find("Combustion_Group")
        };

        Object.values(asset.parts).forEach((part) => {
          if (!part) return;
          part.userData.basePosition = part.position.clone();
          part.userData.baseRotation = part.rotation.clone();
          part.userData.baseScale = part.scale.clone();
        });

        root.visible = false;
        scene.add(model);
        asset.ready = true;
        asset.model = model;
        // Static reference boundary:
        // engine-reference-static.glb is not the animation-ready mechanical model.
        // engineAnimation.js checks this flag and skips mechanical animation updates.
        asset.staticReference = true;
      },
      undefined,
      (error) => {
        console.warn("GLB engine model failed to load, using procedural fallback.", error);
      }
    );
  }

  loadExternalModel();

  return { root, parts, asset };
}
