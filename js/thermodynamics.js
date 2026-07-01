import { lerp } from "./utils.js";

const points = [
  { pressure: 6.2, temperature: 720, volume: 1.1, entropy: 1.2 },
  { pressure: 2.2, temperature: 720, volume: 4.1, entropy: 3.8 },
  { pressure: 1.1, temperature: 420, volume: 4.1, entropy: 3.8 },
  { pressure: 3.8, temperature: 420, volume: 1.1, entropy: 1.2 }
];

export function calculateThermodynamics(state) {
  const start = points[state.stageIndex];
  const end = points[(state.stageIndex + 1) % points.length];

  return {
    pressure: lerp(start.pressure, end.pressure, state.progress),
    temperature: lerp(start.temperature, end.temperature, state.progress),
    volume: lerp(start.volume, end.volume, state.progress),
    entropy: lerp(start.entropy, end.entropy, state.progress)
  };
}
