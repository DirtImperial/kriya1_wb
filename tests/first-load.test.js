const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const root = path.join(__dirname, '..');
const publicRoot = path.join(root, 'public');
const html = fs.readFileSync(path.join(publicRoot, 'index.html'), 'utf8');
const chooser = fs.readFileSync(path.join(publicRoot, 'chooser.js'), 'utf8');
const template = html.slice(html.indexOf('<x-dc>'), html.indexOf('</x-dc>'));
const exists = (asset) => fs.existsSync(path.join(publicRoot, asset.replace(/\?.*$/, '')));

test('the practice template starts no downloads while the opening screen is open', () => {
  // The browser parses <x-dc> as live HTML before the runtime renders it, so any
  // real src/href/poster here would download during the opening screen.
  const eager = template.match(/<(?:img|image|video|source)\b[^>]*\s(?:src|href|poster)="[^"]+"/g) || [];
  assert.deepEqual(eager, []);
  assert.ok(template.includes('data-lazy-src="'));
  assert.ok(template.includes('data-lazy-href="'));
  assert.ok(template.includes('data-lazy-poster="'));
  assert.ok(html.includes('mediaFor(i) {'));
  assert.ok(html.includes('this.loadStageMedia();'));
  assert.ok(chooser.includes('window.waveLoadMedia = '));
});

test('every file the practice can load exists', () => {
  const lazy = [...template.matchAll(/data-lazy-(?:src|href|poster)="assets\/([^"]+)"/g)].map((m) => 'assets/' + m[1])
    // female-* names are avatar slots that chooser.js resolves; they are never fetched.
    .filter((asset) => !/^assets\/female-/.test(asset));
  assert.ok(lazy.length > 20);
  for (const asset of lazy) assert.ok(exists(asset), `${asset} is missing`);
  const slots = [...chooser.matchAll(/'((?:avatars|animations)\/[^']+\.(?:webp|png))(?:\?[^']*)?'/g)].map((m) => 'assets/' + m[1]);
  assert.ok(slots.length > 20);
  for (const asset of slots) assert.ok(exists(asset), `${asset} (chooser.js) is missing`);
});

test('every scene ships WebP day and night images and both thumbnails', () => {
  global.window = {};
  require(path.join(publicRoot, 'environment-layouts.js'));
  const scenes = Object.keys(window.WaveEnvironmentLayouts.environments);
  assert.ok(scenes.length >= 3);
  for (const scene of scenes) {
    for (const file of ['day.webp', 'night.webp', 'thumb-day.jpg', 'thumb-night.jpg']) {
      assert.ok(exists(`assets/environments/${scene}/${file}`), `${scene}/${file} is missing`);
    }
  }
  delete global.window;
});

test('only the uniquely named preview bundle is cached as immutable', () => {
  const toml = fs.readFileSync(path.join(root, 'netlify.toml'), 'utf8');
  const rules = [...toml.matchAll(/for = "([^"]+)"\s*\[headers\.values\]\s*Cache-Control = "([^"]+)"/g)];
  assert.ok(rules.length >= 2);
  for (const [, pattern, value] of rules) {
    if (value.includes('immutable')) assert.match(pattern, /^\/assets\/preview-bundle\//);
    else assert.match(value, /max-age=3600\b/);
  }
  assert.equal(new Set(rules.map(([, pattern]) => pattern)).size, rules.length, 'one rule per pattern');
});
