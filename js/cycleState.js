const stages = [
  { id: 0, from: 1, to: 2, name: "等温膨胀", label: "等温膨胀（T_H）" },
  { id: 1, from: 2, to: 3, name: "绝热膨胀", label: "绝热膨胀" },
  { id: 2, from: 3, to: 4, name: "等温压缩", label: "等温压缩（T_L）" },
  { id: 3, from: 4, to: 1, name: "绝热压缩", label: "绝热压缩" }
];

export function createCycleState() {
  let stageIndex = 0;
  let progress = 0.72;
  let playing = false;
  let speed = 1;
  let lastTime = performance.now();

  return {
    tick() {
      const now = performance.now();
      const delta = (now - lastTime) / 1000;
      lastTime = now;

      if (!playing) return;
      progress += delta * 0.18 * speed;
      if (progress >= 1) {
        progress = 0;
        stageIndex = (stageIndex + 1) % stages.length;
      }
    },
    getState() {
      return {
        stage: stages[stageIndex],
        stageIndex,
        progress,
        playing,
        speed
      };
    },
    setPlaying(value) {
      playing = value;
    },
    setSpeed(value) {
      speed = value;
    },
    next() {
      stageIndex = (stageIndex + 1) % stages.length;
      progress = 0;
    },
    previous() {
      stageIndex = (stageIndex + stages.length - 1) % stages.length;
      progress = 0;
    }
  };
}
