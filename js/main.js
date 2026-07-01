import { initScene } from "./scene.js";
import { createEngineModel } from "./engineModel.js";
import { createEngineAnimation } from "./engineAnimation.js";
import { createCycleState } from "./cycleState.js";
import { calculateThermodynamics } from "./thermodynamics.js";
import { initCharts } from "./charts.js";
import { initUI } from "./ui.js";

const cycle = createCycleState();
const charts = initCharts();
const ui = initUI(cycle);

const viewport = document.querySelector("#engine-viewport");
const scene = initScene(viewport);
const model = createEngineModel(scene);
const animation = createEngineAnimation(model);

function frame() {
  cycle.tick();
  const state = cycle.getState();
  const values = calculateThermodynamics(state);

  animation.update(state, values);
  charts.update(state, values);
  ui.update(state, values);
  scene.render();

  requestAnimationFrame(frame);
}

requestAnimationFrame(frame);
