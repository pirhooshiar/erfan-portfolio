// Who wears what. Colours, clothing styles and face options per character asset.
// A shot can override any of it per actor with "wear": {...} (deep-merged).
import { rng } from './clothes.js';

export const SKINS = ['#f3cfb3', '#e9b48f', '#d9a07a', '#c68b62', '#a8704c', '#8d5a3b', '#6b4430'];

export const WARDROBE = {
  kai: { skin: '#f0b896', hair: '#1e1b24', hairTip: '#e8352c', top: { style: 'hoodie', color: '#c92f2a', string: '#f6f1e6', badge: '#ffffff' },
    pants: { style: 'jeans', color: '#3d5f9e' }, shoes: { color: '#f4f4f4', sole: '#ffffff', toe: '#e9e9e9', stripe: '#d8352f', lace: '#d8352f' },
    face: { freckles: true } },
  max: { skin: '#f0c39e', hair: '#f3efe6', hairTip: '#f0b93a', hairRough: 0.3,
    top: { style: 'hero', color: '#eab12c', sleeve: '#f5ecd8', trim: '#fff4c8', metal: 0.85, rough: 0.3 },
    pants: { style: 'hero', color: '#dba226', trim: '#fff4c8', metal: 0.85, rough: 0.32 },
    shoes: { color: '#fff1c2', sole: '#e0a81e', toe: '#ffe27a', stripe: '#e0a81e', lace: '#e0a81e' }, face: { chin: true } },
  gloom: { skin: '#b07a55', hair: '#1c1c24', hairTip: '#2f8cff', top: { style: 'suit', color: '#7d8189', pattern: 'herringbone', tie: '#2a2d3a', square: '#9aa0ab' },
    pants: { style: 'slacks', color: '#6f737b', pattern: 'pinstripe' }, shoes: { color: '#25262c', sole: '#16161a', toe: '#34353d', stripe: '#16161a', lace: '#3a3b44' },
    face: { tired: true } },
  headband_girl: { skin: '#8d5a3b', hair: '#d9621f', hairTip: '#ffb04a', top: { style: 'dress', color: '#1fa7a0', trim: '#178a84' },
    pants: { style: 'skirt', color: '#14706b', skirt: '#1fa7a0' }, shoes: { color: '#ffffff', sole: '#f0f0f0', toe: '#f7f7f7', stripe: '#1fa7a0', lace: '#1fa7a0' },
    face: { lashes: true } },
  grandpa: { skin: '#e8b896', hair: '#eeeeee', top: { style: 'cardigan', color: '#7a4fb8', pattern: 'knit', shirt: '#efe8da', button: '#e8d7a8' },
    pants: { style: 'slacks', color: '#7a6f62' }, shoes: { color: '#5a3a26', sole: '#2b1d14', toe: '#6b4630', stripe: '#3a281b', lace: '#3a281b' },
    face: { glasses: true, mustache: '#f1f1f1' } },
  crossing_guard: { skin: '#6b4430', hair: '#141414', acc: '#26324d', top: { style: 'vest', color: '#ff7a1a', shirt: '#f4f4f0' },
    pants: { style: 'slacks', color: '#26324d' }, shoes: { color: '#1e1e22', sole: '#111', toe: '#2a2a30', stripe: '#111', lace: '#333' } },
  spoiler_kid: { skin: '#f0c7a6', hair: '#f4f4f2', hairTip: '#ff8a2a', top: { style: 'tee', color: '#9be22d', trim: '#79b81c', graphic: 'bolt' },
    pants: { style: 'jeans', color: '#4a5468' }, shoes: { color: '#e94b3c', sole: '#fff', toe: '#ff6a5a', stripe: '#fff', lace: '#fff' }, face: { freckles: true } },
  jogger: { skin: '#c68b62', hair: '#1a1410', acc: '#ffffff', top: { style: 'track', color: '#22c3e6', trim: '#ffffff' },
    pants: { style: 'track', color: '#1c9cc0', trim: '#ffffff' }, shoes: { color: '#ffffff', sole: '#f2f2f2', toe: '#eaeaea', stripe: '#22c3e6', lace: '#22c3e6' } },
  booed_man: { skin: '#e3a982', hair: '#5b3a24', acc: '#6b4a2e', top: { style: 'coat', color: '#8a5a35' },
    pants: { style: 'slacks', color: '#4b4038' }, shoes: { color: '#3a2618', sole: '#22160e', toe: '#4a3020', stripe: '#22160e', lace: '#22160e' },
    face: { stubble: true } },
};

// Muted pastels so the leads' signature colours pop (production_part1.md, check 4).
const CROWD_TOPS = ['#6f95cf', '#e08c95', '#86c27f', '#e5c65e', '#a68fd6', '#5fbdb4', '#f0a868', '#c9ccd4', '#8fae6a', '#d98bbd', '#4f6fb0', '#c45b5b'];
const CROWD_PANTS = ['#4a5468', '#5c4d6e', '#6a5d4f', '#3f5560', '#2f3542', '#7a6f62', '#55606e'];
const HAIRS = ['#1a1410', '#2b1a14', '#4a2c1d', '#6b3e22', '#a4522a', '#c99a55', '#e2c27a', '#3a3a3a'];
const STYLES = ['tee', 'tee', 'hoodie', 'cardigan', 'track', 'tee'];
const GRAPHICS = [null, 'star', 'circle', 'stripes', 'heart', null];

export function crowdWear(seed) {
  const r = rng(seed * 7919 + 13), pick = (a) => a[Math.floor(r() * a.length)];
  const top = pick(CROWD_TOPS), style = pick(STYLES);
  return {
    skin: pick(SKINS), hair: pick(HAIRS), acc: pick(CROWD_TOPS),
    hairTip: r() < 0.45 ? pick(['#e8352c', '#2f8cff', '#ff8a2a', '#f3e2a0', '#f4f4f2']) : undefined, // some kids dye their tips
    top: { style, color: top, trim: shadeHex(top, -0.15), graphic: style === 'tee' ? pick(GRAPHICS) : null, string: '#f4f1ea' },
    pants: { style: r() < 0.7 ? 'jeans' : 'slacks', color: pick(CROWD_PANTS) },
    shoes: { color: pick(['#f2f2f2', '#2a2a30', '#c0392b', '#3b5998', '#e0e0e0']), sole: '#f5f5f5', lace: '#ffffff' },
    face: { lashes: r() < 0.4 },
  };
}

function shadeHex(hex, k) {
  const n = parseInt(hex.slice(1), 16), c = [n >> 16, (n >> 8) & 255, n & 255].map((v) => Math.round(k < 0 ? v * (1 + k) : v + (255 - v) * k));
  return '#' + c.map((v) => v.toString(16).padStart(2, '0')).join('');
}

export function mergeWear(base, over) {
  if (!over) return base;
  const out = { ...base };
  for (const k in over) out[k] = over[k] && typeof over[k] === 'object' && !Array.isArray(over[k]) ? { ...(base[k] || {}), ...over[k] } : over[k];
  return out;
}
