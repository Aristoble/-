function positiveSineWindow(angle, start, end) {
  const twoTurn = Math.PI * 4;
  const normalized = ((angle % twoTurn) + twoTurn) % twoTurn;
  if (normalized < start || normalized > end) return 0;
  const t = (normalized - start) / (end - start);
  return Math.sin(Math.PI * t);
}

export function calculateEngineKinematics(crankAngle, options = {}) {
  const crankRadius = options.crankRadius ?? 0.56;
  const rodLength = options.rodLength ?? 1.72;
  const valveLift = options.valveLift ?? 0.16;
  const theta = crankAngle;

  // Slider-crank relation:
  // pistonY is driven by crank radius r and connecting rod length l.
  const sinTheta = Math.sin(theta);
  const cosTheta = Math.cos(theta);
  const underRoot = Math.max(0, rodLength * rodLength - crankRadius * crankRadius * sinTheta * sinTheta);
  const pistonFromCrankCenter = crankRadius * cosTheta + Math.sqrt(underRoot);
  const topDeadCenter = crankRadius + rodLength;
  const bottomDeadCenter = -crankRadius + rodLength;
  const stroke = topDeadCenter - bottomDeadCenter;
  const pistonNormalized = (topDeadCenter - pistonFromCrankCenter) / stroke;

  // Connecting rod angularity relative to cylinder axis.
  const rodAngle = Math.asin((crankRadius / rodLength) * sinTheta);

  // Four-stroke timing over 720 degrees:
  // 0-180 intake, 180-360 compression, 360-540 power, 540-720 exhaust.
  const cycleAngle = ((theta % (Math.PI * 4)) + Math.PI * 4) % (Math.PI * 4);
  const intakeLift = positiveSineWindow(cycleAngle, 0, Math.PI) * valveLift;
  const exhaustLift = positiveSineWindow(cycleAngle, Math.PI * 3, Math.PI * 4) * valveLift;
  const combustionPulse = Math.exp(-Math.pow((cycleAngle - Math.PI * 2.05) / 0.32, 2));

  return {
    crankAngle: theta,
    cycleAngle,
    pistonNormalized,
    pistonOffset: (0.5 - pistonNormalized) * stroke,
    rodAngle,
    crankPin: {
      x: crankRadius * Math.sin(theta),
      y: crankRadius * Math.cos(theta)
    },
    intakeLift,
    exhaustLift,
    combustionPulse
  };
}

export function createEngineAnimation(model) {
  const { parts } = model;
  let angle = Math.PI * 0.82;

  function restoreBaseTransform(part) {
    if (!part?.userData?.basePosition) return;
    part.position.copy(part.userData.basePosition);
    part.rotation.copy(part.userData.baseRotation);
    part.scale.copy(part.userData.baseScale);
  }

  function updateExternalAsset(state) {
    const glbParts = model.asset?.parts;
    if (!model.asset?.ready || !glbParts) return false;

    const kinematics = calculateEngineKinematics(angle, {
      crankRadius: 0.46,
      rodLength: 1.18,
      valveLift: 0.16
    });
    model.asset.kinematics = kinematics;

    const piston = glbParts.piston;
    const rod = glbParts.rod;
    const crankshaft = glbParts.crankshaft;
    const flywheel = glbParts.flywheel;
    const intakeValve = glbParts.intakeValve;
    const exhaustValve = glbParts.exhaustValve;
    const combustion = glbParts.combustion;

    if (piston?.userData.basePosition) {
      piston.position.copy(piston.userData.basePosition);
      piston.position.y += kinematics.pistonOffset;
    }

    if (crankshaft?.userData.baseRotation) {
      crankshaft.rotation.copy(crankshaft.userData.baseRotation);
      crankshaft.rotation.x -= angle;
    }

    if (flywheel?.userData.baseRotation) {
      flywheel.rotation.copy(flywheel.userData.baseRotation);
      flywheel.rotation.x -= angle;
    }

    if (rod?.userData.basePosition) {
      rod.position.copy(rod.userData.basePosition);
      rod.rotation.copy(rod.userData.baseRotation);
      rod.position.y += kinematics.pistonOffset * 0.5;
      rod.rotation.z = rod.userData.baseRotation.z + kinematics.rodAngle;
    }

    if (intakeValve?.userData.basePosition) {
      intakeValve.position.copy(intakeValve.userData.basePosition);
      intakeValve.position.y -= kinematics.intakeLift;
    }

    if (exhaustValve?.userData.basePosition) {
      exhaustValve.position.copy(exhaustValve.userData.basePosition);
      exhaustValve.position.y -= kinematics.exhaustLift;
    }

    if (combustion) {
      restoreBaseTransform(combustion);
      const active = kinematics.combustionPulse > 0.04;
      const pulse = 0.25 + kinematics.combustionPulse * 0.95;
      combustion.visible = active;
      combustion.scale.setScalar(active ? pulse : 0.01);
    }

    return true;
  }

  return {
    update(state) {
      angle += (state.playing ? 0.055 * state.speed : 0);
      if (model.asset?.staticReference) return;
      if (updateExternalAsset(state)) return;

      const kinematics = calculateEngineKinematics(angle);

      if (model.asset?.ready) {
        // The GLB is now split into independent meshes. Semantic binding will use
        // this kinematic state once individual part names are finalized in Blender.
        model.asset.kinematics = kinematics;
      }

      const pistonTravel = kinematics.pistonOffset;
      const pistonY = -0.12 + pistonTravel;
      const crankY = -1.55 + kinematics.crankPin.y;
      const crankX = kinematics.crankPin.x * 0.32;

      parts.piston.position.y = pistonY;
      parts.crankGroup.rotation.z = -angle;
      parts.flywheel.rotation.x = angle * 1.35;
      parts.flywheel.rotation.z = angle * 0.2;

      parts.rodGroup.position.set(crankX * 0.45, (pistonY + crankY) / 2, 0);
      parts.rodGroup.rotation.z = kinematics.rodAngle;
      parts.rod.scale.y = Math.max(0.72, Math.abs(pistonY - crankY) / 1.48);

      const stage = state.stageIndex;
      parts.intakeValve.position.y = 1.16 - kinematics.intakeLift;
      parts.exhaustValve.position.y = 1.16 - kinematics.exhaustLift;

      const combustion = stage === 0 || stage === 1;
      const pulse = 0.72 + kinematics.combustionPulse * 0.42;
      parts.flame.visible = combustion;
      parts.flame.scale.setScalar(combustion ? pulse : 0.01);
      parts.flameLight.intensity = combustion ? 1.2 + pulse * 0.7 : 0;
    }
  };
}
