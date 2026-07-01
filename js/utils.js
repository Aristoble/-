export function lerp(start, end, amount) {
  return start + (end - start) * amount;
}

export function clamp(value, min, max) {
  return Math.min(max, Math.max(min, value));
}
