// Who wears what. Colours, clothing styles and face options per character asset.
// A shot can override any of it per actor with "wear": {...} (deep-merged).
import { rng } from './clothes.js';

export const SKINS = ['#f3cfb3', '#e9b48f', '#d9a07a', '#c68b62', '#a8704c', '#8d5a3b', '#6b4430'];

export const WARDROBE = {
  // Part 1 cast (Higgsfield-concept restyle). Kai = the headphone guy: black zip jacket with orange stripes, white tee,
  // headphones round the neck, baggy dark jeans, orange chunky sneakers. Max = gold suit, white armour plates, gold trim, cape.
  // Gloom = long grey coat, dark scarf, black hair with blue tips, blue soles. Kai and Max never share a dominant colour.
  kai: { skin: '#e9b48f', hair: '#dde1e8', hairRough: 0.78, acc: '#f08a1e', acc2: '#17181d',
    top: { style: 'zip_jacket', color: '#17181d', stripe: '#f08a1e', tee: '#f4f4f2', cuff: '#1f2026', collar: '#1d1e24' },
    pants: { style: 'baggy', color: '#2c313b', hem: '#2a2f38' }, shoes: { color: '#f08a1e', sole: '#f6f2ea', toe: '#ff9d3a', stripe: '#ffffff', lace: '#ffffff' },
    face: { freckles: true } },
  max: { skin: '#f0c39e', hair: '#dcaa48', hairRough: 0.78,
    top: { style: 'armor_coat', color: '#e9ac2a', trim: '#fff4c8', cuff: '#fff4c8', metal: 0.6, rough: 0.32 },
    pants: { style: 'hero', color: '#f3eee2', trim: '#e9ac2a', rough: 0.45 },
    shoes: { color: '#f7f3ea', sole: '#e9ac2a', toe: '#ffffff', stripe: '#e9ac2a', lace: '#e9ac2a' }, face: { chin: true } },
  gloom: { skin: '#b07a55', hair: '#16171d', hairTip: '#2f8cff', hairRough: 0.78,
    top: { style: 'coat', color: '#6c7079', cuff: '#5c6068', collar: '#585c64' },
    pants: { style: 'cargo', color: '#3a3e47' }, shoes: { color: '#1d1f26', sole: '#2f8cff', toe: '#2a2d36', stripe: '#2f8cff', lace: '#9aa3b5' },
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
  // ---- Greywick leads (Higgsfield concept style)
  niko: { skin: '#c68b62', hair: '#eef0f4', hairTip: '#b9c6dc', hairRough: 0.35, acc: '#f08a1e', acc2: '#17181d',
    top: { style: 'zip_jacket', color: '#17181d', stripe: '#f08a1e', tee: '#f4f4f2', cuff: '#1f2026', collar: '#1d1e24' },
    pants: { style: 'baggy', color: '#2c313b', hem: '#2a2f38' }, shoes: { color: '#f08a1e', sole: '#f6f2ea', toe: '#ff9d3a', stripe: '#ffffff', lace: '#ffffff' },
    face: {} },
  ren: { skin: '#b97b52', hair: '#16171d', hairTip: '#2f8cff', hairRough: 0.3, acc: '#1c2a4a',
    top: { style: 'hoodie_zip', color: '#1c2a4a', string: '#d8e4f2', cuff: '#18233d', collar: '#1a2744', piping: '#2fd6c4' },
    pants: { style: 'cargo', color: '#2b303b' }, shoes: { color: '#1d1f26', sole: '#2fd6c4', toe: '#2a2d36', stripe: '#2fd6c4', lace: '#9aa3b5' },
    face: { tired: true } },
  halo: { skin: '#f0c39e', hair: '#ffd24f', hairTip: '#fff4c4', hairRough: 0.28,
    top: { style: 'armor_coat', color: '#f3efe6', trim: '#e8b443', cuff: '#e8b443', rough: 0.4 },
    pants: { style: 'hero', color: '#efeae0', trim: '#e8b443', rough: 0.45 }, shoes: { color: '#f7f3ea', sole: '#e8b443', toe: '#ffffff', stripe: '#e8b443', lace: '#e8b443' },
    face: { chin: true } },
  mom: { skin: '#c68b62', hair: '#de6a27', hairTip: '#f2a25a', acc: '#2f7a8a',
    top: { style: 'cardigan', color: '#8b6f9c', pattern: 'knit', shirt: '#ece4d6', button: '#e8d7a8', cuff: '#7d6390' },
    pants: { style: 'slacks', color: '#454b58' }, shoes: { color: '#6b4630', sole: '#2b1d14', toe: '#7a5238', stripe: '#3a281b', lace: '#3a281b' },
    face: { tired: true, lashes: true } },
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

// Greywick (rainy night): deeper, rain-wear colours, a few bright raincoats; leads stay the brightest things in frame
const RAIN_TOPS = ['#3b4a63', '#5a3a4a', '#40564a', '#6b5a3a', '#2f3644', '#7a3036', '#c9a23a', '#355f7a', '#55476e', '#8a8f98', '#a8452f', '#2e6a66'];
const FAIR_TOPS = ['#c45b5b', '#3f6fb0', '#e0a03a', '#5fa8a0', '#8a5ab0', '#d9785a', '#4a8a5a', '#2f3a55', '#b0486e', '#d8c9a8', '#6a7a9a', '#a8452f'];
const RAIN_STYLES = ['coat', 'hoodie', 'zip_jacket', 'hoodie_zip', 'track', 'tee', 'cardigan'];
export function crowdWear(seed, palette) {
  const r = rng(seed * 7919 + 13), pick = (a) => a[Math.floor(r() * a.length)];
  const rain = palette === 'rain', fair = palette === 'fair';
  // fair: an evening crowd, richer than the daytime pastels, jackets over tees (Higgsfield-style layers), still readable
  const top = pick(rain ? RAIN_TOPS : fair ? FAIR_TOPS : CROWD_TOPS), style = pick(rain || fair ? RAIN_STYLES : STYLES);
  if (palette === 'coat') { // Mom Picks Your Power, the chant: everyone zipped into Coat Boy's orange puffy jackets
    const base = crowdWear(seed, 'fair');
    return { ...base, top: { ...base.top, style: 'zip_jacket', color: '#ff8a1e', stripe: '#ffb04a', tee: pick(['#2fa36b', '#3f6fd8', '#ffcf4a']), cuff: '#e07614', trim: '#e07614' } };
  }
  if (palette === 'cloud') { // Gold Door, Gray Door: the gray kids of the sky city, soft whites and greys, mixed skin tones
    const tops = ['#f4f2ee', '#e6e4e0', '#d4d6da', '#c2c6cc', '#eceaf2', '#dcdde4', '#b8bcc4', '#f0eee8'];
    const top = pick(tops), st = pick(STYLES);
    return {
      skin: pick(SKINS), hair: pick(HAIRS), acc: pick(tops), acc2: '#6a6e78',
      top: { style: st, color: top, trim: shadeHex(top, -0.12), graphic: null, string: '#ffffff', cuff: shadeHex(top, -0.1), shirt: '#ffffff', tee: '#ffffff' },
      pants: { style: pick(['jeans', 'slacks', 'track']), color: pick(['#9aa0aa', '#b4b8c0', '#7d838e', '#c8cad0', '#8c8f96']) },
      shoes: { color: pick(['#f2f2f2', '#d8d8dc', '#b0b4bc']), sole: '#ffffff', lace: '#ffffff' },
      face: { lashes: r() < 0.4 },
    };
  }
  if (palette === 'winter') { // The Small Box: kids in winter coats and puffers, Christmas colours, natural hair (no dyed tips)
    const tops = ['#d42f3a', '#2f8a4a', '#3a7ad8', '#e9b23c', '#7a4ad8', '#1fb0a8', '#e8742a', '#2a3a6a', '#f2f2f2', '#b8323a'];
    const top = pick(tops);
    return {
      skin: pick(SKINS), hair: pick(HAIRS.filter((h) => h !== '#e2c27a')), acc: pick(tops), acc2: '#1b1c22',
      top: { style: pick(['zip_jacket', 'coat', 'hoodie', 'hoodie_zip', 'zip_jacket']), color: top, trim: shadeHex(top, -0.2), stripe: shadeHex(top, 0.35),
        tee: '#f2f0ea', piping: shadeHex(top, 0.3), string: '#f2f0ea', graphic: null, cuff: shadeHex(top, -0.12) },
      pants: { style: pick(['jeans', 'cargo', 'jeans']), color: pick(CROWD_PANTS) },
      shoes: { color: pick(['#2a2a30', '#5a3a2a', '#e0e0e0', '#7a3036']), sole: '#e8e6e0', lace: '#d0d0d0' },
      face: { lashes: r() < 0.4 },
    };
  }
  if (rain || fair) return {
    skin: pick(SKINS), hair: pick(HAIRS), acc: pick(RAIN_TOPS), acc2: '#1b1c22',
    hairTip: r() < 0.3 ? pick(['#2f8cff', '#e8352c', '#f3e2a0', '#b06cff']) : undefined,
    top: { style, color: top, trim: shadeHex(top, -0.2), stripe: shadeHex(top, 0.35), tee: '#d9d6cf', piping: shadeHex(top, 0.3), string: '#d9d6cf',
      graphic: style === 'tee' ? pick(GRAPHICS) : null, cuff: shadeHex(top, -0.12) },
    pants: { style: pick(['jeans', 'slacks', 'cargo', 'baggy']), color: pick(CROWD_PANTS) },
    shoes: { color: pick(['#2a2a30', '#3b2a20', '#e0e0e0', '#7a3036', '#2f3644']), sole: '#e8e6e0', lace: '#d0d0d0' },
    face: { lashes: r() < 0.4 },
  };
  return {
    skin: pick(SKINS), hair: pick(HAIRS), acc: pick(CROWD_TOPS),
    hairTip: r() < 0.45 ? pick(['#e8352c', '#2f8cff', '#ff8a2a', '#f3e2a0', '#f4f4f2']) : undefined, // some kids dye their ends (a soft gradient on v2 hair)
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
