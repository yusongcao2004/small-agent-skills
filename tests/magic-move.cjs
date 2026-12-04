const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const skillPath = path.join(__dirname, '..', 'keynote-apple-deck', 'SKILL.md');
const markdown = fs.readFileSync(skillPath, 'utf8');
const example = markdown.match(/^```js\r?\n([\s\S]*?)^```\r?$/m);
assert.ok(example, 'Expected a fenced JavaScript example in the deck skill');

let reducedMotion = false;
const magicMove = vm.runInNewContext(example[1] + '\nmagicMove', {
  matchMedia: query => ({
    matches: reducedMotion && query === '(prefers-reduced-motion: reduce)'
  })
});

function element(id, left, top, width, height) {
  return {
    dataset: { magic: id },
    style: { transition: 'opacity 200ms', transformOrigin: 'center' },
    animations: [],
    getBoundingClientRect: () => ({ left, top, width, height }),
    animate(frames, options) {
      const move = {
        frames, options, cancelled: false,
        cancel() { this.cancelled = true; }
      };
      this.animations.push(move);
      return move;
    }
  };
}

function slide(...elements) {
  return {
    querySelectorAll(selector) {
      assert.equal(selector, '[data-magic]');
      return elements;
    }
  };
}

const id = 'title "A" [1]';
const source = element(id, 100, 80, 40, 30);
const target = element(id, 140, 100, 80, 30);
const unmatched = element('caption', 0, 0, 20, 10);
const from = slide(source);
const to = slide(target, unmatched);
const originalStyle = { ...target.style };

for (const stageScale of [0, -1, NaN, Infinity, '0.5']) {
  magicMove(from, to, stageScale);
  assert.equal(target.animations.length, 0);
}
for (const [width, height] of [[0, 30], [40, 0]]) {
  const empty = element(id, 0, 0, width, height);
  magicMove(slide(empty), to, 1);
  magicMove(from, slide(empty), 1);
  assert.equal(target.animations.length, 0);
  assert.equal(empty.animations.length, 0);
}

magicMove(from, to, 0.5);
assert.equal(target.animations.length, 1);
assert.equal(unmatched.animations.length, 0);
const first = target.animations[0];
assert.equal(first.frames[0].transform, 'translate(-80px, -40px) scale(0.5, 1)');
assert.equal(first.frames[0].transformOrigin, 'top left');
assert.equal(first.frames[1].transform, 'none');
assert.equal(first.options.duration, 650);
assert.equal(first.options.easing, 'cubic-bezier(0.22, 1, 0.36, 1)');
assert.deepEqual(target.style, originalStyle);

// Return to the target before its previous move has finished.
magicMove(to, from, 1);
const reverse = source.animations[0];
target.getBoundingClientRect = () => {
  assert.ok(first.cancelled, 'Measure the resting target after cancelling its old move');
  return { left: 140, top: 100, width: 80, height: 30 };
};
magicMove(from, to, 1);
assert.equal(target.animations.length, 2);

reducedMotion = true;
magicMove(to, from, 1);
assert.ok(reverse.cancelled);
assert.ok(target.animations[1].cancelled);
assert.equal(source.animations.length, 1);
assert.deepEqual(target.style, originalStyle);
console.log('PASS geometry, invalid scales, empty boxes, exact IDs, interrupted moves and reduced motion');
