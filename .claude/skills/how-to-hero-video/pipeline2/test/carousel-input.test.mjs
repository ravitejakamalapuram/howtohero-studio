// node --test test/
import test from 'node:test';
import assert from 'node:assert/strict';
import { carouselInput, LAYOUT } from '../carousel-input.mjs';

const recipe = {
  id: 'x', hook: { lines: ['A', 'B'] },
  beats: [{ say: 'aaaa' }, { say: 'aaaaaaaa' }, { say: 'aaaa' }, { hold: 1.6 }],
};

test('pipeline2 page.json passes through', () => {
  const page = { format: 'short', endAt: 20, beats: [{ say: 'a', start: 0.3, end: 5, b: 5 }] };
  const r = carouselInput(page, 22);
  assert.equal(r.pipeline, 'v2'); assert.equal(r.endAt, 20); assert.equal(r.beats, page.beats);
  assert.throws(() => carouselInput({ ...page, format: 'doc' }, 22), /Shorts only/);
});

test('v1 timing.json: exact timings, the silent end card left out', () => {
  const timing = { fmt: { doc: false }, lines: [{ start: 0.35, cap: 'one' }, { start: 3, cap: 'two' }, { start: 6, cap: '' }],
    beats: [{ a: 0, b: 2.85 }, { a: 2.85, b: 5.85 }, { a: 5.85, b: 8.6 }] };
  const r = carouselInput(timing, 8.6);
  assert.equal(r.pipeline, 'v1'); assert.equal(r.estimated, undefined);
  assert.deepEqual(r.beats, [{ say: 'one', start: 0.35, b: 2.85 }, { say: 'two', start: 3, b: 5.85 }]);
  assert.equal(r.endAt, 5.85);
  assert.throws(() => carouselInput({ ...timing, fmt: { doc: true } }, 8.6), /Shorts only/);
});

test('v1 recipe: spoken time spread by line length, laid out like build.mjs', () => {
  // 20 s = 0.35 lead + 1.0 tail + 3 gaps of 0.26 + 1.6 hold + 16.27 spoken over 16 characters
  const r = carouselInput(recipe, 20);
  assert.equal(r.estimated, true); assert.equal(r.beats.length, 3);
  const per = 16.27 / 16;
  assert.ok(Math.abs(r.beats[0].start - 0.35) < 1e-3);
  assert.ok(Math.abs(r.beats[1].start - (0.35 + 4 * per + 0.26)) < 1e-3);
  assert.ok(Math.abs(r.beats[2].start - (0.35 + 12 * per + 0.52)) < 1e-3);
  assert.ok(Math.abs(r.beats[0].b - (r.beats[1].start - 0.15)) < 1e-3);
  // the end card starts where the hold beat does, and the last spoken beat runs into it
  assert.ok(Math.abs(r.endAt - (0.35 + 16 * per + 0.78 - 0.15)) < 1e-3);
  assert.ok(Math.abs(r.beats[2].b - r.endAt) < 1e-3);
  assert.ok(Math.abs(r.endAt + 0.15 + 1.6 + 1.0 - 20) < 1e-3);
});

test('v1 recipe: refuses a video too short or a doc, and junk', () => {
  assert.throws(() => carouselInput(recipe, 5), /too short/);
  assert.throws(() => carouselInput(recipe), /video length/);
  assert.throws(() => carouselInput({ ...recipe, format: 'doc' }, 20), /Shorts only/);
  assert.throws(() => carouselInput({ foo: 1 }, 20), /not a page.json/);
  assert.throws(() => carouselInput({ ...recipe, style: { primary: 'x' } }, 20), /pipeline2 recipe/);
  assert.throws(() => carouselInput({ ...recipe, target: 55 }, 55), /padded/);
});

test('v1: a spoken last line is the end card, not the payoff', () => {
  const legacy = { ...recipe, beats: [{ say: 'aaaa' }, { say: 'aaaa' }, { say: 'aaaa' }, { say: 'Follow for how things work, in a minute.' }] };
  const r = carouselInput(legacy, 30);
  assert.equal(r.beats.length, 3); assert.ok(!r.beats.some((b) => b.say.startsWith('Follow')));
  assert.ok(Math.abs(r.beats[2].b - r.endAt) < 1e-3);
  const timing = { fmt: { doc: false }, lines: [{ start: 0.35, cap: 'one' }, { start: 3, cap: 'two' }, { start: 6, cap: 'Follow' }],
    beats: [{ a: 0, b: 2.85 }, { a: 2.85, b: 5.85 }, { a: 5.85, b: 9 }] };
  const t = carouselInput(timing, 9);
  assert.deepEqual(t.beats.map((b) => b.say), ['one', 'two']); assert.equal(t.endAt, 5.85);
});

test('every layout keeps captions off the slide and fills it edge to edge', () => {
  for (const [name, L] of Object.entries(LAYOUT)) {
    assert.ok(L.settle > 0, name);
    for (const s of [L.hook, L.beat, L.end]) {
      assert.ok(Math.abs(s.left + 1080 * s.scale / 2 - 540) < 1, `${name} slide is centred`);
    }
  }
  // v1 captions start at frame y 1260: none may reach above a slide's text band (or the bottom edge for beats)
  const v1 = LAYOUT.v1, y = (s, fy) => s.top + fy * s.scale;
  assert.ok(y(v1.hook, 1260) >= v1.hook.band - 1e-6);
  assert.ok(y(v1.beat, 1260) >= 1350);
  assert.ok(y(v1.beat, 420) >= 330 - 120, 'v1 drawings start under the text band');
});
