export function initUI(cycle) {
  const playButton = document.querySelector(".play-button");
  const previousButton = document.querySelector('[aria-label="上一阶段"]');
  const nextButton = document.querySelector('[aria-label="下一阶段"]');
  const speedInput = document.querySelector(".speed-control input");
  const speedLabel = document.querySelector(".speed-control b");

  playButton?.addEventListener("click", () => {
    const current = cycle.getState();
    cycle.setPlaying(!current.playing);
  });

  previousButton?.addEventListener("click", () => cycle.previous());
  nextButton?.addEventListener("click", () => cycle.next());

  speedInput?.addEventListener("input", () => {
    const speed = Number(speedInput.value);
    cycle.setSpeed(speed);
    speedLabel.textContent = `${speed.toFixed(1)}x`;
  });

  return {
    update(state, values) {
      if (playButton) playButton.textContent = state.playing ? "Ⅱ" : "▶";

      const progressRing = document.querySelector(".progress-ring");
      if (progressRing) progressRing.style.setProperty("--progress", `${Math.round(state.progress * 100)}%`);

      const currentCard = document.querySelector(".current-card");
      if (currentCard) {
        currentCard.querySelector("strong").textContent = `${state.stage.from} → ${state.stage.to}`;
        currentCard.querySelector("p").textContent = state.stage.label;
      }

      const rows = document.querySelectorAll(".param-row strong");
      if (rows.length === 4) {
        rows[0].textContent = `${values.pressure.toFixed(2)} bar`;
        rows[1].textContent = `${Math.round(values.temperature)} K`;
        rows[2].textContent = `${values.volume.toFixed(2)} ×10⁻⁴ m³`;
        rows[3].textContent = `${values.entropy.toFixed(2)} J/(K·kg)`;
      }
    }
  };
}
