// Items, recipes, building pieces, species, objectives and the keeper's notes.
import { L } from './i18n.js';
import { ARENA, CROWN, NOTES } from './world.js';
export const ITEMS = { wood: L('Wood', '木材'), fibre: L('Fibre', '纤维'), stone: L('Stone', '石头'), berry: L('Berries', '浆果'), cap: L('Sleepcaps', '眠菇'), herb: L('Sunherb', '日光草'), meat: L('Raw meat', '生肉'), cooked: L('Cooked meat', '熟肉'), egg: L('Egg', '蛋'), stew: L('Island stew', '海岛炖菜'), hide: L('Hide', '兽皮'), shell: L('Shell', '甲壳'), ore: L('Ore', '矿石'), ingot: L('Ingot', '金属锭'), resin: L('Resin', '树脂'), poultice: L('Poultice', '草药膏'), arrow: L('Arrows', '箭'), drowse: L('Drowse arrows', '催眠箭') };
export const CAP = { wood: 120, fibre: 120, stone: 100, berry: 60, cap: 40, herb: 30, meat: 40, cooked: 20, egg: 10, stew: 6, hide: 60, shell: 40, ore: 60, ingot: 40, resin: 30, poultice: 10, arrow: 60, drowse: 40 };
export const FOOD = { stew: [55, 25], cooked: [32, 0], egg: [18, 4], berry: [7, 6], meat: [9, 0] }; // [food, water]
export const TOOLS = ['hatchet', 'pick', 'spear', 'bow', 'torch', 'hammer'];
export const TN = { hatchet: L('Hatchet', '斧'), pick: L('Pick', '镐'), spear: L('Spear', '长矛'), bow: L('Bow', '弓'), torch: L('Torch', '火把'), hammer: L('Build hammer', '建造锤'), none: L('Bare hands', '徒手') };
const st = L('Stone ', '石'), mt = L('Forged ', '锻造'), j = (a, b) => L(a.en + b.en.toLowerCase(), a.zh + b.zh);
// at: null = by hand; cat groups the list
export const RECIPES = [
  { id: 'hatchet1', cat: 'tool', lv: 1, need: { wood: 3, stone: 2, fibre: 3 }, own: ['hatchet', 1], n: j(st, TN.hatchet), d: L('Fells trees for wood and resin.', '砍树，获得木材和树脂。') },
  { id: 'pick1', cat: 'tool', lv: 1, need: { wood: 3, stone: 4, fibre: 3 }, own: ['pick', 1], n: j(st, TN.pick), d: L('Breaks boulders for stone and ore.', '敲碎岩石，获得石头和矿石。') },
  { id: 'hammer1', cat: 'tool', lv: 1, need: { wood: 5, fibre: 4 }, own: ['hammer', 1], n: TN.hammer, d: L('Opens building. Press B to choose a piece.', '开启建造。按 B 选择部件。') },
  { id: 'torch1', cat: 'tool', lv: 1, need: { wood: 2, fibre: 4 }, own: ['torch', 1], n: TN.torch, d: L('Light and a little warmth. Wild things dislike it.', '带来光与一点温暖，野兽不喜欢它。') },
  { id: 'spear1', cat: 'tool', lv: 2, need: { wood: 6, stone: 4, fibre: 5 }, own: ['spear', 1], n: j(st, TN.spear), d: L('Long reach. The safest way to fight early on.', '攻击距离长，前期最安全的武器。') },
  { id: 'poultice', cat: 'use', lv: 1, need: { herb: 2, fibre: 2 }, out: { poultice: 1 }, n: ITEMS.poultice, d: L('Heals 45. Press R to use.', '恢复 45 生命，按 R 使用。') },
  { id: 'arrow', cat: 'use', lv: 3, need: { wood: 2, stone: 1, fibre: 1 }, out: { arrow: 6 }, n: ITEMS.arrow, d: L('Six arrows.', '六支箭。') },
  { id: 'drowse', cat: 'use', lv: 3, need: { arrow: 3, cap: 2 }, out: { drowse: 3 }, n: ITEMS.drowse, d: L('Puts wild creatures to sleep so you can feed them.', '让野兽睡着，好喂食驯服。') },
  { id: 'bow1', cat: 'tool', at: 'bench', lv: 3, need: { wood: 8, fibre: 12 }, own: ['bow', 1], n: j(L('Simple ', '简易'), TN.bow), d: L('Hold to draw, let go to loose. Press 4 again to change arrows.', '按住拉弓，松开放箭。再按 4 切换箭种。') },
  { id: 'skin', cat: 'tool', at: 'bench', lv: 3, need: { hide: 3, fibre: 5 }, own: ['skin', 1], n: L('Waterskin', '水袋'), d: L('Holds three drinks. Fills when you drink from a pool, or in the rain.', '可装三口水。在池边喝水或下雨时会装满。') },
  { id: 'hide', cat: 'wear', at: 'bench', lv: 5, need: { hide: 12, fibre: 10 }, set: 'hide', n: L('Hide coat', '兽皮衣'), d: L('Very warm. Defence 14.', '非常保暖。防御 14。') },
  { id: 'shell', cat: 'wear', at: 'bench', lv: 7, need: { shell: 10, hide: 6, resin: 4 }, set: 'shell', n: L('Shell armour', '甲壳铠'), d: L('Defence 28. A little warm.', '防御 28，略保暖。') },
  { id: 'metal', cat: 'wear', at: 'forge', lv: 13, need: { ingot: 14, hide: 10, resin: 6 }, set: 'metal', n: L('Forged armour', '锻造铠'), d: L('Defence 50. Quite warm.', '防御 50，较保暖。') },
  ...[['skirl', 5, { hide: 8, fibre: 12, wood: 6 }], ['fernback', 7, { hide: 14, fibre: 20, wood: 14 }], ['cragbuck', 8, { hide: 12, fibre: 12, wood: 10 }], ['kitefin', 10, { hide: 12, fibre: 16, ingot: 6 }], ['dredgemaw', 13, { hide: 24, fibre: 20, ingot: 12 }]].map(([s, lv, need]) => ({ id: 'sad_' + s, cat: 'saddle', at: 'bench', lv, need, own: ['sad_' + s, 1], sp: s })),
  { id: 'ingot', cat: 'metal', at: 'forge', lv: 7, need: { ore: 2, wood: 1 }, out: { ingot: 1 }, n: ITEMS.ingot, d: L('Smelted ore.', '冶炼矿石。') },
  ...[['hatchet', L('Cuts twice as deep.', '砍伐效率翻倍。')], ['pick', L('Breaks rock twice as fast.', '采矿效率翻倍。')], ['spear', L('Nearly twice the damage.', '伤害接近翻倍。')], ['bow', L('Shoots farther and harder.', '射得更远更狠。')]].map(([t, d], i) => ({ id: t + '2', cat: 'metal', at: 'forge', lv: 8 + (i > 1 ? 1 : 0), need: { ingot: 5 + i, wood: 6, [i > 1 ? 'hide' : 'fibre']: 4 }, own: [t, 2], n: j(mt, TN[t]), d })),
  { id: 'cooked', cat: 'cook', at: 'campfire', lv: 1, need: { meat: 1 }, out: { cooked: 1 }, n: ITEMS.cooked, d: L('Food 32.', '饱食 32。') },
  { id: 'stew', cat: 'cook', at: 'campfire', lv: 3, need: { meat: 2, berry: 4, herb: 1 }, out: { stew: 1 }, n: ITEMS.stew, d: L('Food 55, water 25, and you heal faster for three minutes.', '饱食 55，水分 25，三分钟内恢复更快。') },
];
// building: edge pieces sit on cell sides, cell pieces fill a cell, free pieces go anywhere flat
const W = L('Wooden ', '木'), S = L('Stone ', '石'), PN = { base: L('Foundation', '地基'), wall: L('Wall', '墙'), doorway: L('Doorway', '门框'), window: L('Window', '窗墙'), floor: L('Upper floor', '楼板'), roof: L('Roof', '屋顶'), stairs: L('Stairs', '楼梯'), fence: L('Fence', '围栏') }, WC = { base: 8, wall: 6, doorway: 5, window: 6, floor: 6, roof: 5, stairs: 7, fence: 4 };
export const KIND = { base: 'cell', floor: 'cell', roof: 'cell', stairs: 'cell', wall: 'edge', doorway: 'edge', window: 'edge', door: 'edge', fence: 'free' };
export const PIECES = {
  ...Object.fromEntries(Object.entries(WC).map(([k, c]) => ['wd_' + k, { n: j(W, PN[k]), lv: k === 'stairs' || k === 'floor' ? 3 : 1, need: k === 'roof' ? { wood: c, fibre: 6 } : { wood: c }, tab: 'wood', k: KIND[k], p: k }])),
  wd_door: { n: L('Door', '门'), lv: 1, need: { wood: 5, fibre: 2 }, tab: 'wood', k: 'edge', p: 'door' },
  ...Object.fromEntries(Object.entries(WC).map(([k, c]) => ['st_' + k, { n: j(S, PN[k]), lv: 9, need: { stone: c + 2, resin: k === 'roof' ? 1 : 0 || undefined }, tab: 'stone', k: KIND[k], p: k }])),
  campfire: { n: L('Campfire', '营火'), lv: 1, need: { wood: 5, stone: 4 }, tab: 'use', k: 'free', r: .75, d: L('Cook, get warm, keep wild creatures away.', '烹饪、取暖、驱赶野兽。') },
  bed: { n: L('Bed', '床'), lv: 1, need: { wood: 6, fibre: 12 }, tab: 'use', k: 'free', r: .9, d: L('Sleep through the night. You wake here if you fall.', '睡过夜晚。倒下后会在这里醒来。') },
  bench: { n: L('Workbench', '工作台'), lv: 2, need: { wood: 14, stone: 8, fibre: 6 }, tab: 'use', k: 'free', r: .95, d: L('Bows, saddles and clothes.', '制作弓、鞍具与衣物。') },
  chest: { n: L('Chest', '箱子'), lv: 2, need: { wood: 12, fibre: 4 }, tab: 'use', k: 'free', r: .65, d: L('Keeps things safe when you travel.', '出门时安全存放物品。') },
  lantern: { n: L('Lantern post', '灯柱'), lv: 4, need: { wood: 3, resin: 2 }, tab: 'use', k: 'free', r: .2, d: L('Lights your base at night.', '夜里照亮家园。') },
  trough: { n: L('Feeding trough', '食槽'), lv: 4, need: { wood: 10, fibre: 6 }, tab: 'use', k: 'free', r: .95, d: L('Fill it with food. Your creatures nearby heal and grow.', '放入食物，附近的伙伴会回血并成长。') },
  forge: { n: L('Forge', '熔炉'), lv: 7, need: { stone: 30, wood: 10, resin: 4 }, tab: 'use', k: 'free', r: 1.15, d: L('Smelts ore and shapes metal.', '冶炼矿石，锻造金属。') },
  horn: { n: L('Tide Horn', '潮汐号角'), lv: 1, need: { wood: 30, shell: 8, ingot: 6 }, tab: 'use', k: 'free', r: 1.5, d: L('Three tide pearls wake it. It can only stand on the island’s crown.', '以三颗潮珠唤醒，只能立在岛屿之冠。') },
};
for (const k in PIECES) for (const q in PIECES[k].need) if (!PIECES[k].need[q]) delete PIECES[k].need[q];
// spheres: [y, z, r, damage multiplier]
export const SP = {
  pudgel: { n: L('Pudgel', '噗嘟'), d: L('Round, brave and always hungry. Lays eggs once it trusts you.', '圆滚滚、胆子大、总是饿。信任你之后会下蛋。'), hp: 34, dmg: 3, walk: 1.2, run: 5, mood: 'shy', tame: 'hand', food: ['berry'], feed: 3, loot: { meat: 2, hide: 1 }, xp: 5, hit: [[.55, 0, .55, 1], [.6, .5, .3, 1.4]], r: .45, size: 1, snd: 'squeak' },
  snapclaw: { n: L('Snapclaw', '夹夹蟹'), d: L('Beach pest. Its shell makes good armour.', '沙滩恶霸，甲壳是做铠甲的好材料。'), hp: 42, dmg: 8, walk: 1, run: 4.2, mood: 'wild', see: 9, loot: { meat: 1, shell: 2 }, xp: 9, hit: [[.5, 0, .65, 1]], r: .6, size: 1, reach: 1.7, snd: 'clack' },
  fernback: { n: L('Fernback', '蕨背兽'), d: L('A walking garden. Ridden, it gathers whole patches of plants at once.', '会走路的花园。骑乘时能一次采集整片植物。'), hp: 460, dmg: 24, walk: 1, run: 5.2, ride: [5, 7], mood: 'calm', tame: 'knock', torp: 240, food: ['berry'], feed: 12, loot: { meat: 8, hide: 6, fibre: 10 }, xp: 45, hit: [[1.7, 0, 1.5, 1], [1.5, 2.8, .6, 1.5]], r: 1.4, size: 1, reach: 3.6, snd: 'stepB', job: 'hand', haul: 60 },
  skirl: { n: L('Skirl', '斯卡尔'), d: L('Hunts in packs. As a mount it is fast and jumps high.', '成群狩猎。作为坐骑速度快、跳得高。'), hp: 105, dmg: 13, walk: 1.6, run: 7.6, ride: [9.5, 14.5], jump: 10.5, mood: 'wild', see: 17, tame: 'knock', torp: 105, food: ['meat', 'cooked'], feed: 6, loot: { meat: 3, hide: 4 }, xp: 22, hit: [[1.5, 0, .75, 1], [2.3, 1.1, .45, 1.6]], r: .6, size: 1, reach: 2.5, sp: 'leap', snd: 'strider', haul: 20 },
  cragbuck: { n: L('Cragbuck', '岩角兽'), d: L('Its anvil brow splits rock. Ridden, it mines stone and ore.', '额头如铁砧，能撞碎岩石。骑乘时可采石挖矿。'), hp: 180, dmg: 19, walk: 1.3, run: 7, ride: [8, 11.5], jump: 8, mood: 'calm', tame: 'knock', torp: 150, food: ['berry'], feed: 9, loot: { meat: 5, hide: 5, stone: 4 }, xp: 32, hit: [[1.6, 0, 1, 1], [1.9, 1.8, .55, 1.3]], r: .9, size: 1, reach: 3, sp: 'charge', snd: 'stepB', job: 'mine', haul: 40 },
  kitefin: { n: L('Kitefin', '鸢鳍兽'), d: L('Nests on the high ground. Saddle one and the whole island is yours.', '在高地筑巢。装上鞍，整座岛都是你的。'), hp: 100, dmg: 12, walk: 1.2, run: 6, ride: [13, 20], mood: 'shy', fly: 1, tame: 'knock', torp: 85, food: ['meat', 'cooked'], feed: 7, loot: { meat: 3, hide: 3 }, xp: 28, hit: [[1.2, 0, .8, 1], [1.9, 1.7, .45, 1.6]], r: .7, size: 1, reach: 2.6, snd: 'flap', haul: 15 },
  dredgemaw: { n: L('Dredgemaw', '沼噬兽'), d: L('Rules the fen. Few things stand after it passes, trees included.', '沼泽之主。它走过之处，连树都站不住。'), hp: 640, dmg: 34, walk: 1.2, run: 6.6, ride: [8, 11.5], mood: 'wild', see: 19, tame: 'knock', torp: 330, food: ['meat', 'cooked'], feed: 14, loot: { meat: 12, hide: 12, shell: 3 }, xp: 90, hit: [[2.3, 0, 1.6, 1], [3, 2.8, .85, 1.5], [1.9, -2.2, .8, .8]], r: 1.5, size: 1, reach: 4.6, sp: 'stomp', snd: 'boom', job: 'tree', haul: 50 },
};
for (const r of RECIPES) if (r.sp) { r.n = L(SP[r.sp].n.en + ' saddle', SP[r.sp].n.zh + '鞍'); r.d = L('Lets you ride any ' + SP[r.sp].n.en.toLowerCase() + ' you tame.', '可骑乘你驯服的任何' + SP[r.sp].n.zh + '。'); }
export const ALPHA = { skirl: { n: L('Old Redcrest', '赤冠老祖'), hp: 1700, dmg: 22, s: 1.75, xp: 260 }, cragbuck: { n: L('The Bell Ram', '钟角王'), hp: 3400, dmg: 32, s: 1.7, xp: 360 }, dredgemaw: { n: L('Mother of Mud', '泥沼之母'), hp: 5200, dmg: 42, s: 1.4, xp: 480 } };
export const STAT = { vigor: [L('Vigor', '体魄'), L('+15 health', '生命 +15')], wind: [L('Wind', '耐力'), L('+15 stamina', '体力 +15')], might: [L('Might', '力量'), L('+10% damage, gather a little more', '伤害 +10%，采集略多')], haul: [L('Haul', '负重'), L('+25% carrying room', '携带上限 +25%')] };
export const xpFor = l => 45 + l * 32; export const MAXLV = 30;
// objectives. k: items | own | flag | build
export const STEPS = [
  { k: 'items', need: { wood: 6, stone: 4, fibre: 6 }, o: L('Gather what the tide left', '收集潮水留下的东西'), tip: 'gather', xp: 30 },
  { k: 'own', own: 'hatchet', o: L('Make a stone hatchet', '制作石斧'), tip: 'craft', xp: 30 },
  { k: 'flag', f: 'fell', n: 2, o: L('Fell two trees', '砍倒两棵树'), at: 'tree', tip: 'chop', xp: 40 },
  { k: 'flag', f: 'b_campfire', o: L('Build a campfire', '搭建营火'), tip: 'build', xp: 40 },
  { k: 'flag', f: 'drink', o: L('Find fresh water and drink', '找到淡水并饮用'), at: 'water', tip: 'water', xp: 40 },
  { k: 'build', need: { base: 1, wall: 3, roof: 1 }, o: L('Raise a small shelter', '盖一间小屋'), tip: 'shelter', xp: 70 },
  { k: 'flag', f: 'b_bed', o: L('Put a bed in it', '放一张床'), xp: 60 },
  { k: 'flag', f: 't_pudgel', o: L('Befriend a pudgel', '与噗嘟交朋友'), at: 'pudgel', tip: 'pudgel', xp: 80 },
  { k: 'flag', f: 'b_bench', o: L('Build a workbench', '搭建工作台'), xp: 80 },
  { k: 'own', own: 'bow', o: L('Make a bow at the bench', '在工作台制作弓'), xp: 90 },
  { k: 'items', need: { drowse: 6 }, o: L('Tip arrows with sleepcap', '用眠菇制作催眠箭'), at: 'sleepcap', tip: 'drowse', xp: 100 },
  { k: 'flag', f: 't_skirl', o: L('Tame a skirl in the Deepgreen', '在深绿林驯服一只斯卡尔'), at: 'skirl', tip: 'knock', xp: 170 },
  { k: 'flag', f: 'r_skirl', o: L('Saddle your skirl and ride', '给斯卡尔装鞍并骑乘'), tip: 'ride', xp: 140 },
  { k: 'flag', f: 'a_skirl', o: L('Face Old Redcrest for the first pearl', '挑战赤冠老祖，取得第一颗潮珠'), at: ARENA.skirl, tip: 'alpha', xp: 260 },
  { k: 'flag', f: 'b_forge', o: L('Build a forge', '搭建熔炉'), xp: 200 },
  { k: 'flag', f: 'metal', o: L('Forge a metal tool', '锻造一件金属工具'), at: 'orenode', tip: 'ore', xp: 240 },
  { k: 'flag', f: 'a_cragbuck', o: L('Climb the Shellcrown and face the Bell Ram', '登上甲冠高地，挑战钟角王'), at: ARENA.cragbuck, tip: 'cold', xp: 400 },
  { k: 'flag', f: 'r_kitefin', o: L('Tame and saddle a kitefin, then fly', '驯服鸢鳍兽，装鞍起飞'), at: 'kitefin', tip: 'fly', xp: 420 },
  { k: 'flag', f: 'a_dredgemaw', o: L('Take the last pearl from the Mother of Mud', '从泥沼之母处取得最后一颗潮珠'), at: ARENA.dredgemaw, xp: 600 },
  { k: 'flag', f: 'b_horn', o: L('Raise the Tide Horn on the island’s crown', '在岛屿之冠立起潮汐号角'), at: CROWN, tip: 'horn', xp: 200 },
  { k: 'flag', f: 'blow', o: L('Sound the horn', '吹响号角'), at: CROWN, xp: 200 },
  { k: 'free', o: L('The island is awake. Live as you like.', '岛屿已苏醒，随心生活吧。') },
];
export const TIPS = {
  gather: [L('Walk up to driftwood, pebbles and tall grass, then press E.', '走近漂流木、碎石和高草，按 E 采集。'), L('Walk up to driftwood, pebbles and tall grass, then tap the hand.', '走近漂流木、碎石和高草，点击手形按钮。')],
  craft: [L('Press C to open your bag. Everything you can make is there.', '按 C 打开背包，能做的东西都在里面。'), L('Tap the bag at the top. Everything you can make is there.', '点击上方背包，能做的东西都在里面。')],
  chop: [L('Press 1 for the hatchet, then click to swing at a trunk.', '按 1 拿出斧头，点击鼠标砍树干。'), L('Tap the tool button for the hatchet, then the big button to swing.', '点击工具按钮拿出斧头，再点大按钮挥砍。')],
  build: [L('Craft the build hammer, then press B to choose a piece. Click to place, Q to turn.', '先制作建造锤，再按 B 选择部件。点击放置，Q 旋转。'), L('Craft the build hammer, then tap the house. Big button places, the one beside it turns.', '先制作建造锤，再点房屋按钮。大按钮放置，旁边的旋转。')],
  water: [L('The sea is salt. Look inland for a pool and press E at the edge.', '海水是咸的。到内陆找水池，在水边按 E。'), L('The sea is salt. Look inland for a pool and tap the hand at the edge.', '海水是咸的。到内陆找水池，在水边点手形按钮。')],
  shelter: [L('Foundation first. Walls snap to its edges, the roof sits on the walls.', '先放地基，墙会吸附在边缘，屋顶放在墙上。')],
  pudgel: [L('Carry berries, walk up slowly and feed it. Running scares it.', '带上浆果，慢慢靠近喂食。奔跑会吓到它。')],
  drowse: [L('Purple sleepcaps grow in the Deepgreen and the fen.', '紫色的眠菇长在深绿林和沼泽里。')],
  knock: [L('Two or three drowse arrows put a skirl to sleep. Then feed it raw meat before it wakes.', '两三支催眠箭就能让斯卡尔睡着，趁它醒来前喂生肉。')],
  ride: [L('Make its saddle at the bench. Then press F next to it. F also calls it to you.', '在工作台做鞍，在它旁边按 F 骑乘。F 也能召唤它。'), L('Make its saddle at the bench. Then tap the rider button next to it.', '在工作台做鞍，在它旁边点骑乘按钮。')],
  alpha: [L('Bring poultices and arrows. Your creatures fight beside you. Red ground means move.', '带上草药膏和箭。伙伴会与你并肩作战。地面变红就快躲开。')],
  ore: [L('Dark boulders with gold flecks hold ore. Most are on the Shellcrown.', '带金色斑点的深色岩石含有矿石，多在甲冠高地。')],
  cold: [L('The heights are cold. Wear hide, carry a torch, or build a fire.', '高处寒冷。穿兽皮、带火把或生火。')],
  fly: [L('Hold Space to climb. Look down while moving to dive. Shift for speed.', '按住空格上升，移动时向下看可俯冲，Shift 加速。'), L('Hold jump to climb. Look down while moving to dive.', '按住跳跃上升，移动时向下看可俯冲。')],
  horn: [L('The crown is the flat, snowy top in the middle of the Shellcrown.', '岛屿之冠是甲冠高地中央平坦的雪顶。')],
  night: [L('Night is cold and skirls range farther. Stay near a fire, or sleep in a bed.', '夜晚寒冷，斯卡尔活动范围更大。待在火边，或在床上睡觉。')],
};
export const NTEXT = [
  L('Day 1. The boat is gone but I am not. The sand here is warm at night, warmer than the air. Odd.', '第 1 天。船没了，我还在。这里的沙子夜里是温的，比空气还暖。奇怪。'),
  L('Day 9. Built a hut in the ferns. The round ones steal my berries, then sit on my feet. I have stopped minding.', '第 9 天。在蕨丛里搭了小屋。那些圆家伙偷我的浆果，然后坐在我脚上。我已经不介意了。'),
  L('Day 23. The red-crested ones watch from the trees. Sleepcap on an arrow, raw meat after. Now one watches for me instead.', '第 23 天。红冠的家伙在树上盯着我。箭上抹眠菇，再喂生肉。现在有一只替我放哨了。'),
  L('Day 40. The stars moved. I have checked it three nights running. The stars are fine. We are the ones moving.', '第 40 天。星星移动了。我连看了三晚。星星没问题，移动的是我们。'),
  L('Day 61. Drew the coast from memory. Head, four fins, tail. I laughed until I had to sit down. Then I felt the ground breathe.', '第 61 天。凭记忆画出海岸线：头、四只鳍、尾巴。我笑到坐下。然后我感到大地在呼吸。'),
  L('Day 88. The plates on the high ground are not stone. It is a shell. All of this grew on someone.', '第 88 天。高地上的那些板块不是石头，是甲壳。这一切都长在某个生灵身上。'),
  L('Day 102. Three old beasts swallowed the pearls that kept its dreams quiet. It has been drifting since, too tired to wake.', '第 102 天。三头老兽吞下了安抚它梦境的潮珠。从那以后它一直漂流，累得醒不来。'),
  L('Last page. I am too old for the climb. Set three pearls in a horn on the crown and call it. It will know the way home. Tell it I said thank you.', '最后一页。我老了，爬不上去了。把三颗潮珠嵌进号角，立在岛屿之冠，呼唤它。它认得回家的路。替我说声谢谢。'),
];
