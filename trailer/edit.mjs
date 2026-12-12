// Every cut is on an exact 30 Hz boundary. Linear retiming interpolates elapsed
// seconds in the game replay rather than blending, morphing or dropping images.
// Camera coordinates are [fraction, magnification, centre X, centre Y, roll].
// Missing lens = normal game camera and full HUD.
export const fps = 30;
export const edit = [
  { at: 0, scene: 'belfry', kind: 'model' },
  { at: 4, scene: 'city', kind: 'type' },
  { at: 8, scene: 'portrait', kind: 'model' },
  {
    at: 12,
    scene: 'tide',
    take: 0,
    depth: 1,
    begin: 1.42,
    lens: [
      [0, 2.38, 944, 478, -0.038],
      [0.47, 1.69, 1062, 584, -0.02],
      [1, 1.38, 1050, 581, 0],
    ],
  },
  { at: 14.5, scene: 'court', take: 0, depth: 1, begin: 5.69 },
  {
    at: 16.5,
    scene: 'sun',
    take: 6,
    depth: 2,
    begin: 2.006,
    lens: [
      [0, 1.61, 723, 494, 0.023],
      [1, 1.47, 849, 533, -0.014],
    ],
  },
  {
    at: 18,
    scene: 'storm',
    take: 4,
    depth: 4,
    begin: 1.796,
    lens: [
      [0, 1.46, 902, 548, -0.021],
      [1, 1.68, 1004, 584, 0.023],
    ],
  },
  { at: 20, scene: 'gift', kind: 'browser' },
  { at: 22.5, scene: 'gate', take: 8, depth: 1, begin: 0, walk: true, choice: 1 },
  {
    at: 24,
    scene: 'blackstar',
    take: 2,
    depth: 4,
    begin: 17.46,
    lens: [
      [0, 1.479, 1198, 608, -0.034],
      [1, 1.72, 1220, 637, 0.022],
    ],
  },
  {
    at: 26,
    scene: 'crescent',
    take: 2,
    depth: 4,
    begin: 7.57,
    lens: [
      [0, 1.744, 968, 521, 0.02],
      [1, 1.275, 794, 513, -0.016],
    ],
  },
  { at: 28, scene: 'keeper', kind: 'model' },
  { at: 31, scene: 'wheel', take: 1, depth: 3, begin: 8.601 },
  { at: 34, scene: 'widow', kind: 'model' },
  {
    at: 37,
    scene: 'leap',
    take: 5,
    depth: 6,
    begin: 7.18,
    lens: [
      [0, 1.482, 971, 607, 0.015],
      [0.31, 1.613, 1018, 641, 0.006],
      [0.634, 1.494, 967, 537, -0.01],
      [1, 1.331, 897, 467, -0.018],
    ],
  },
  { at: 40, scene: 'answer', kind: 'type' },
  {
    at: 44,
    scene: 'reflect',
    take: 5,
    depth: 6,
    timing: [
      [0, 4.15],
      [0.94, 5.09],
      [1.57, 5.55],
      [2, 5.725],
      [2.75, 6.044],
      [3.37, 6.452],
      [4, 7.072],
    ],
    lens: [
      [0, 1.37, 866, 474, -0.028],
      [0.43, 1.844, 721, 429, 0.013],
      [0.556, 1.902, 711, 435, 0.024],
      [0.756, 1.571, 770, 455, 0.013],
      [1, 1.273, 869, 490, 0],
    ],
  },
  {
    at: 48,
    scene: 'gale',
    take: 1,
    depth: 8,
    begin: 15.43,
    lens: [
      [0, 1.588, 716, 529, 0.02],
      [1, 1.38, 910, 511, -0.02],
    ],
  },
  { at: 50, scene: 'vault', take: 7, depth: 8, begin: 1.916 },
  { at: 52, scene: 'saint', kind: 'model' },
  { at: 56, scene: 'rays', take: 10, depth: 9, begin: 5.448 },
  {
    at: 59,
    scene: 'vortex',
    take: 11,
    depth: 9,
    timing: [
      [0, 9.64],
      [1.21, 10.85],
      [1.5, 11.0666],
      [1.93, 11.278],
      [2.6, 11.942],
    ],
    lens: [
      [0, 1.523, 671, 396, 0.015],
      [0.53, 1.765, 592, 449, -0.013],
      [1, 1.53, 666, 535, -0.029],
    ],
  },
  { at: 61.6, scene: 'title', kind: 'type' },
];
export const duration = 70;
for (const [i, item] of edit.entries()) {
  item.kind ??= 'game';
  item.length = (edit[i + 1]?.at ?? duration) - item.at;
  item.frames = Math.round(fps * item.length);
  item.first = Math.round(fps * item.at);
}
