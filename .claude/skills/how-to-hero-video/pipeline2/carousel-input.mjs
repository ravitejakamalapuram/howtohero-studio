// What carousel.mjs needs from a finished Short, from whichever pipeline made it:
//   { pipeline, beats: [{ say, start, b }], endAt }   (b: when the next beat starts; endAt: when the end card starts)
// Accepts
//   - pipeline2 work/<id>/page.json            exact timings
//   - v1 pipeline/timing.json (written by build)  exact timings
//   - v1 videos/<id>.json (the recipe)          timings estimated from the video's length, for videos built before
//                                                carousels existed (the recipe keeps no timings)

// v1 build.mjs constants: voice starts LEAD s in, GAP s between lines, TAIL s after the last one
const LEAD = 0.35, GAP = 0.26, TAIL = 1.0;

export function carouselInput(json, duration) {
  if (Array.isArray(json.beats) && json.beats.length && 'start' in json.beats[0] && 'say' in json.beats[0]) {
    if ((json.format || 'short') !== 'short') throw new Error('carousels are made from Shorts only');
    return { pipeline: 'v2', beats: json.beats, endAt: json.endAt };
  }
  if (Array.isArray(json.lines) && json.fmt) { // v1 timing.json
    if (json.fmt.doc) throw new Error('carousels are made from Shorts only');
    // v1 always draws the end card on the last beat, even when it is spoken (the old "Follow for ..." line)
    const n = json.lines.length;
    const beats = json.lines.slice(0, n - 1).map((l, i) => ({ say: l.cap, start: l.start, b: json.beats[i].b })).filter((x) => x.say);
    return { pipeline: 'v1', beats, endAt: json.beats[n - 1].a };
  }
  if (Array.isArray(json.beats) && json.hook && json.beats.some((x) => x.say)) { // v1 recipe
    if (json.format === 'doc') throw new Error('carousels are made from Shorts only');
    if ('style' in json || 'audio' in json || json.format === 'short')
      throw new Error('this is a pipeline2 recipe: rebuild it with build.mjs and pass work/<id>/page.json');
    if (!(duration > 0)) throw new Error('a v1 recipe needs the video length');
    return estimateV1(json, duration);
  }
  throw new Error('not a page.json, timing.json or v1 video json');
}

// Spread the spoken time over the lines by their length in characters (kokoro speaks at a steady rate),
// the same way build.mjs lays them out: LEAD, line, GAP, line, ..., hold, TAIL.
export function estimateV1(v, duration) {
  const hold = v.beats.filter((x) => !x.say).reduce((s, x) => s + (x.hold || 1.6), 0);
  const n = v.beats.length;
  const spoken = duration - LEAD - TAIL - GAP * (n - 1) - hold;
  const said = v.beats.filter((x) => x.say), chars = said.reduce((s, x) => s + x.say.length, 0);
  if (spoken <= said.length) throw new Error(`video is too short (${duration} s) for ${said.length} lines`);
  // with a target, build.mjs pads a short story to 55 s and gives the pad to the last beat: the real line lengths are lost
  if (v.target && Math.abs(duration - 55) < 0.1) throw new Error('padded to 55 s, so the timings cannot be estimated; use timing.json');
  let t = LEAD; const starts = [];
  for (const x of v.beats) { starts.push(t); t += (x.say ? spoken * x.say.length / chars : x.hold || 1.6) + GAP; }
  // the last beat is always the end card (finish.js), spoken or not
  const last = n - 1, beats = [];
  v.beats.slice(0, last).forEach((x, i) => { if (x.say) beats.push({ say: x.say, start: +starts[i].toFixed(3), b: +(starts[i + 1] - 0.15).toFixed(3) }); });
  return { pipeline: 'v1', estimated: true, beats, endAt: +(starts[last] - 0.15).toFixed(3) };
}

// Where things sit in a 1080x1920 frame. pipeline2: drawing box y 200-1360, captions at y 1500.
// v1: topic + headline + drawing y 420-1230, captions from y 1260 (pipeline/lib/finish.js).
// Each slide shows the frame at width 1080 * scale, shifted by left/top px; band is where the slide's text band starts.
// settle: a beat's frame is taken this many seconds before the next beat starts, once everything is drawn.
// pipeline2 labels finish 1.3 s before the beat ends and kits slide a scene out in its last second; v1 counters and
// lists keep animating until the beat fades at b - 0.1, so v1 waits longer.
export const LAYOUT = {
  // the beat box (1160 px) at 0.88 sits exactly under a 330 px text band
  v2: { settle: 1.2, hook: { scale: 1, left: 0, top: -170, band: 1200 }, beat: { scale: 0.88, left: 64.8, top: 330 - 200 * 0.88 }, end: { scale: 1, left: 0, top: -285, band: 1190 } },
  // 1.15 fills the slide with v1's narrower drawings; frame y 1250 (just above the captions) lands on the slide's bottom edge
  v1: { settle: 0.5, hook: { scale: 1.12, left: -65, top: -200, band: 1200 }, beat: { scale: 1.15, left: -81, top: -88 }, end: { scale: 1.15, left: -81, top: -394, band: 1190 } },
};
