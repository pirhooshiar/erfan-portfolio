// Named R6 poses: joint -> [x, y, z] degrees (Three.js local axes).
//   Arms/legs: -x swings forward/up. LeftArm +z / RightArm -z swing outward (away from the body).
//   Torso (the whole body pivots at the waist): +x leans forward, -x leans back.
// Right side is the character's right (screen-left when they face camera).
// osc: looping motion on top of the pose { joint, axis 0|1|2, amp deg, hz, phase (turns) }.
// Poses cross-fade with an eased blend (see scene.js), so nothing pops.
export const POSES = {
  stand:      { LeftArm: [-4, 0, 4], RightArm: [-4, 0, -4], LeftLeg: [0, 0, 2], RightLeg: [0, 0, -2] },
  finger_up:  { LeftArm: [-166, 0, 12], RightArm: [-10, 0, -6], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], Torso: [0, 0, 2] },
  point_up:   { LeftArm: [-6, 0, 5], RightArm: [-172, 0, -6], LeftLeg: [0, 0, 2], RightLeg: [0, 0, -2] },
  point:      { LeftArm: [-6, 0, 6], RightArm: [-88, 0, -4], LeftLeg: [-4, 0, 3], RightLeg: [4, 0, -3], Torso: [3, 0, 0] },
  point_side: { LeftArm: [-6, 0, 6], RightArm: [-20, 0, -86], LeftLeg: [0, 0, 4], RightLeg: [0, 0, -6], Torso: [0, 0, 3] },
  point_down: { LeftArm: [-6, 0, 6], RightArm: [-50, 0, -10], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], Torso: [6, 0, 0] },
  wave:       { LeftArm: [-4, 0, 4], RightArm: [-150, 0, -30], LeftLeg: [2, 0, 2], RightLeg: [-2, 0, -2],
                osc: [{ joint: 'RightArm', axis: 2, amp: 18, hz: 1.6 }] },
  cheer:      { LeftArm: [-168, 0, 26], RightArm: [-168, 0, -26], LeftLeg: [0, 0, 5], RightLeg: [0, 0, -5], Torso: [-3, 0, 0],
                osc: [{ joint: 'LeftArm', axis: 0, amp: 12, hz: 2.2 }, { joint: 'RightArm', axis: 0, amp: 12, hz: 2.2, phase: 0.5 },
                      { joint: 'Torso', axis: 2, amp: 3, hz: 1.1 }] },
  cheer_one:  { LeftArm: [-10, 0, 8], RightArm: [-165, 0, -14], LeftLeg: [0, 0, 4], RightLeg: [0, 0, -4],
                osc: [{ joint: 'RightArm', axis: 0, amp: 16, hz: 2.4 }] },
  clap:       { LeftArm: [-70, 0, -14], RightArm: [-70, 0, 14], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3],
                osc: [{ joint: 'LeftArm', axis: 2, amp: 9, hz: 3.0 }, { joint: 'RightArm', axis: 2, amp: -9, hz: 3.0 }] },
  shout:      { LeftArm: [-128, 0, -14], RightArm: [-128, 0, 14], LeftLeg: [-4, 0, 4], RightLeg: [4, 0, -4], Torso: [-6, 0, 0] }, // hands cupped to mouth
  boo:        { LeftArm: [-120, 0, -12], RightArm: [-120, 0, 12], LeftLeg: [0, 0, 4], RightLeg: [0, 0, -4], Torso: [5, 0, 0],
                osc: [{ joint: 'Torso', axis: 0, amp: 3, hz: 1.8 }] },
  run:        { LeftArm: [0, 0, 8], RightArm: [0, 0, -8], LeftLeg: [0, 0, 0], RightLeg: [0, 0, 0], Torso: [12, 0, 0],
                osc: [{ joint: 'LeftArm', axis: 0, amp: 50, hz: 2.2 }, { joint: 'RightArm', axis: 0, amp: 50, hz: 2.2, phase: 0.5 },
                      { joint: 'LeftLeg', axis: 0, amp: 42, hz: 2.2, phase: 0.5 }, { joint: 'RightLeg', axis: 0, amp: 42, hz: 2.2 }] },
  run_over:   { busy: ['LeftArm', 'RightArm'], LeftArm: [-72, 0, -20], RightArm: [-72, 0, 20], LeftLeg: [0, 0, 0], RightLeg: [0, 0, 0], Torso: [4, 0, 0], // sprinting with something hugged in both arms
                osc: [{ joint: 'LeftLeg', axis: 0, amp: 46, hz: 2.6, phase: 0.5 }, { joint: 'RightLeg', axis: 0, amp: 46, hz: 2.6 }] },
  sneak:      { busy: ['LeftArm', 'RightArm'], LeftArm: [-66, 0, -26], RightArm: [-66, 0, 26], LeftLeg: [0, 0, 0], RightLeg: [0, 0, 0], Torso: [16, 0, 0], // tiptoeing off with something in both arms
                osc: [{ joint: 'LeftLeg', axis: 0, amp: 30, hz: 1.5, phase: 0.5 }, { joint: 'RightLeg', axis: 0, amp: 30, hz: 1.5 }] },
  grab_front: { busy: ['LeftArm', 'RightArm'], LeftArm: [-84, 0, -12], RightArm: [-84, 0, 12], LeftLeg: [-16, 0, 4], RightLeg: [14, 0, -4], Torso: [6, 0, 0] }, // both hands on something straight ahead
  walk:       { LeftArm: [0, 0, 6], RightArm: [0, 0, -6], LeftLeg: [0, 0, 0], RightLeg: [0, 0, 0], Torso: [3, 0, 0],
                osc: [{ joint: 'LeftArm', axis: 0, amp: 28, hz: 1.7 }, { joint: 'RightArm', axis: 0, amp: 28, hz: 1.7, phase: 0.5 },
                      { joint: 'LeftLeg', axis: 0, amp: 30, hz: 1.7, phase: 0.5 }, { joint: 'RightLeg', axis: 0, amp: 30, hz: 1.7 }] },
  walk_finger_r:{ LeftArm: [0, 0, 6], RightArm: [-158, 0, -24], LeftLeg: [0, 0, 0], RightLeg: [0, 0, 0], Torso: [2, 0, 0], busy: ['RightArm'] }, // foam finger up in the RIGHT hand, clear of the face
  finger_up_r:{ LeftArm: [-8, 0, 8], RightArm: [-170, 0, -10], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], Torso: [-3, 0, 0], busy: ['RightArm'] },
  walk_finger:{ LeftArm: [-150, 0, -20], RightArm: [0, 0, -6], LeftLeg: [0, 0, 0], RightLeg: [0, 0, 0], Torso: [2, 0, 0], // foam finger on the shoulder
                osc: [{ joint: 'RightArm', axis: 0, amp: 28, hz: 1.7, phase: 0.5 },
                      { joint: 'LeftLeg', axis: 0, amp: 30, hz: 1.7, phase: 0.5 }, { joint: 'RightLeg', axis: 0, amp: 30, hz: 1.7 }] },
  sit:        { LeftArm: [-20, 0, 10], RightArm: [-20, 0, -10], LeftLeg: [-90, 0, 4], RightLeg: [-90, 0, -4] },
  sit_wave:   { LeftArm: [-166, 0, 12], RightArm: [-20, 0, -10], LeftLeg: [-90, 0, 4], RightLeg: [-90, 0, -4],
                osc: [{ joint: 'LeftArm', axis: 2, amp: 14, hz: 1.8 }] },
  offer:      { LeftArm: [-6, 0, 6], RightArm: [-82, 0, 6], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], Torso: [4, 0, 0] },
  pat:        { LeftArm: [-8, 0, 6], RightArm: [-120, 0, 22], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3],
                osc: [{ joint: 'RightArm', axis: 0, amp: 7, hz: 3.2 }] },
  reach_down: { LeftArm: [-30, 0, 20], RightArm: [-150, 0, -6], LeftLeg: [-20, 0, 6], RightLeg: [10, 0, -6], Torso: [10, 0, 0],
                osc: [{ joint: 'RightArm', axis: 2, amp: 5, hz: 9 }, { joint: 'Torso', axis: 0, amp: 2, hz: 8 }] },     // shaking grip
  kneel_reach:{ LeftArm: [-50, 0, 10], RightArm: [-50, 0, -10], LeftLeg: [-90, 0, 6], RightLeg: [-90, 0, -6], Torso: [32, 0, 0],
                osc: [{ joint: 'LeftArm', axis: 0, amp: 4, hz: 9 }, { joint: 'RightArm', axis: 0, amp: 4, hz: 8.3, phase: 0.3 }] },   // shaking arms
  // Honey Cup v3: crawling on hands and knees along the bridge (root y ~1.3 below the floor line: see shots/honey3)
  crawl:      { LeftArm: [-20, 0, 8], RightArm: [-20, 0, -8], LeftLeg: [-90, 0, 5], RightLeg: [-90, 0, -5], Torso: [72, 0, 0],
                osc: [{ joint: 'LeftArm', axis: 0, amp: 14, hz: 1.1 }, { joint: 'RightArm', axis: 0, amp: 14, hz: 1.1, phase: 0.5 },
                      { joint: 'LeftLeg', axis: 0, amp: 8, hz: 1.1, phase: 0.5 }, { joint: 'RightLeg', axis: 0, amp: 8, hz: 1.1 }] },
  // Honey Cup v3: riding the coaster with no hands (sitting, both arms up)
  sit_cheer:  { LeftArm: [-165, 0, 22], RightArm: [-165, 0, -22], LeftLeg: [-90, 0, 4], RightLeg: [-90, 0, -4], Torso: [-6, 0, 0],
                osc: [{ joint: 'LeftArm', axis: 2, amp: 8, hz: 2.2 }, { joint: 'RightArm', axis: 2, amp: 8, hz: 2.2, phase: 0.5 }] },
  carry:      { LeftArm: [-70, 0, -30], RightArm: [-70, 0, 30], LeftLeg: [-30, 0, 6], RightLeg: [14, 0, -6], Torso: [-6, 0, 0] },
  shrug_sad:  { LeftArm: [-12, 0, 10], RightArm: [-12, 0, -10], LeftLeg: [0, 0, 2], RightLeg: [0, 0, -2], Torso: [10, 0, 0] },
  jump:       { LeftArm: [-150, 0, 40], RightArm: [-150, 0, -40], LeftLeg: [-24, 0, 8], RightLeg: [18, 0, -6], Torso: [-4, 0, 0] },
  hang:       { LeftArm: [-30, 0, 34], RightArm: [-180, 0, -2], LeftLeg: [0, 0, 6], RightLeg: [0, 0, -4], Torso: [0, 0, 4],
                osc: [{ joint: 'LeftArm', axis: 0, amp: 34, hz: 2.6 }, { joint: 'LeftArm', axis: 2, amp: 14, hz: 1.7 },
                      { joint: 'LeftLeg', axis: 0, amp: 30, hz: 2.8 }, { joint: 'RightLeg', axis: 0, amp: 30, hz: 2.8, phase: 0.5 }] },
  hang_two:   { LeftArm: [-180, 0, 4], RightArm: [-180, 0, -4], LeftLeg: [0, 0, 6], RightLeg: [0, 0, -6],
                osc: [{ joint: 'LeftLeg', axis: 0, amp: 26, hz: 2.4 }, { joint: 'RightLeg', axis: 0, amp: 26, hz: 2.4, phase: 0.5 }] },
  climb:      { LeftArm: [-150, 0, 10], RightArm: [-150, 0, -10], LeftLeg: [-30, 0, 4], RightLeg: [-30, 0, -4], Torso: [8, 0, 0],
                osc: [{ joint: 'LeftArm', axis: 0, amp: 25, hz: 1.4 }, { joint: 'RightArm', axis: 0, amp: 25, hz: 1.4, phase: 0.5 },
                      { joint: 'LeftLeg', axis: 0, amp: 25, hz: 1.4, phase: 0.5 }, { joint: 'RightLeg', axis: 0, amp: 25, hz: 1.4 }] },
  fall:       { LeftArm: [-160, 0, 50], RightArm: [-160, 0, -50], LeftLeg: [-30, 0, 14], RightLeg: [20, 0, -14], Torso: [-10, 0, 0],
                osc: [{ joint: 'LeftArm', axis: 2, amp: 25, hz: 3.0 }, { joint: 'RightArm', axis: 2, amp: -25, hz: 3.0 },
                      { joint: 'LeftLeg', axis: 0, amp: 20, hz: 2.5 }, { joint: 'RightLeg', axis: 0, amp: 20, hz: 2.5, phase: 0.5 }] },
  cross_arms: { LeftArm: [-72, 0, -52], RightArm: [-80, 0, 54], LeftLeg: [0, 0, 6], RightLeg: [0, 0, -6], Torso: [-3, 0, 0] },
  hands_hips: { LeftArm: [-8, 0, 28], RightArm: [-8, 0, -28], LeftLeg: [0, 0, 5], RightLeg: [0, 0, -5] },
  look_up:    { LeftArm: [-8, 0, 8], RightArm: [-8, 0, -8], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], Torso: [-7, 0, 0] },
  recoil:     { LeftArm: [-115, 0, 30], RightArm: [-115, 0, -30], LeftLeg: [-12, 0, 5], RightLeg: [16, 0, -5], Torso: [-12, 0, 0] },
  cower:      { LeftArm: [-160, 0, -12], RightArm: [-160, 0, 12], LeftLeg: [-10, 0, 6], RightLeg: [10, 0, -6], Torso: [16, 0, 0],
                osc: [{ joint: 'Torso', axis: 2, amp: 2.5, hz: 7 }] },
  whisper:    { LeftArm: [-6, 0, 6], RightArm: [-145, 0, 32], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], Torso: [6, 0, -4] },
  sad:        { LeftArm: [0, 0, 1], RightArm: [0, 0, -1], LeftLeg: [0, 0, 1], RightLeg: [0, 0, -1], Torso: [8, 0, 0] },
  shrug:      { LeftArm: [-30, 0, 30], RightArm: [-30, 0, -30], LeftLeg: [0, 0, 2], RightLeg: [0, 0, -2] },
  float:      { LeftArm: [-12, 0, 14], RightArm: [-12, 0, -14], LeftLeg: [10, 0, 4], RightLeg: [-14, 0, -3] },
  float_cross:{ LeftArm: [-72, 0, -52], RightArm: [-80, 0, 54], LeftLeg: [12, 0, 4], RightLeg: [-16, 0, -3], Torso: [-3, 0, 0] },
  check_glove:{ LeftArm: [-98, 0, -30], RightArm: [-14, 0, -10], LeftLeg: [10, 0, 4], RightLeg: [-14, 0, -3], Torso: [5, 0, 0] },
  // city / walking set: arms marked busy are left alone by the walk cycle's arm swing
  umbrella:   { LeftArm: [-2, 0, 5], RightArm: [-72, 0, 6], LeftLeg: [0, 0, 1], RightLeg: [0, 0, -1], busy: ['RightArm'] },
  pockets:    { LeftArm: [7, 0, 2], RightArm: [7, 0, -2], LeftLeg: [0, 0, 1], RightLeg: [0, 0, -1], Torso: [2, 0, 0], busy: ['LeftArm', 'RightArm'] },
  straps:     { LeftArm: [-38, 0, -12], RightArm: [-38, 0, 12], LeftLeg: [0, 0, 1], RightLeg: [0, 0, -1], busy: ['LeftArm', 'RightArm'] }, // hands on headphones / bag straps
  look_up_stop:{ LeftArm: [-3, 0, 5], RightArm: [-3, 0, -5], LeftLeg: [2, 0, 3], RightLeg: [-2, 0, -3], Torso: [-5, 0, 0] },
  hero_hover: { LeftArm: [-10, 0, 16], RightArm: [-100, 0, -10], LeftLeg: [6, 0, 4], RightLeg: [-10, 0, -3], Torso: [-3, 0, 0], busy: ['RightArm'] }, // glowing fist forward
  fist_up:    { LeftArm: [-4, 0, 8], RightArm: [-158, 0, -18], LeftLeg: [-3, 0, 5], RightLeg: [3, 0, -5], Torso: [-3, 0, 0], busy: ['RightArm'] },
  cool_stand: { LeftArm: [4, 0, 3], RightArm: [-14, 0, -10], LeftLeg: [-3, 0, 5], RightLeg: [4, 0, -4], Torso: [0, -6, 2] },
  power_up:   { LeftArm: [-60, 0, 40], RightArm: [-60, 0, -40], LeftLeg: [-4, 0, 9], RightLeg: [4, 0, -9], Torso: [-4, 0, 0] },
  tired_hold: { LeftArm: [-40, 0, -24], RightArm: [-8, 0, -6], LeftLeg: [0, 0, 2], RightLeg: [0, 0, -2], Torso: [4, 0, -2] }, // mug / bag in one hand
  // Part 1 v4: hug (arms round a friend), walkie at the mouth (right hand), handshake reach (right hand forward, low)
  hug:        { LeftArm: [-78, 0, -40], RightArm: [-78, 0, 40], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], Torso: [6, 0, 0] },
  walkie:     { LeftArm: [-6, 0, 6], RightArm: [-128, 0, 26], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], Torso: [3, 0, -2], busy: ['RightArm'] },
  shake:      { LeftArm: [-6, 0, 6], RightArm: [-62, 0, 8], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], Torso: [4, 0, 0],
                osc: [{ joint: 'RightArm', axis: 0, amp: 9, hz: 3.4 }] },
  sit_walkie: { LeftArm: [-20, 0, 10], RightArm: [-128, 0, 26], LeftLeg: [-90, 0, 4], RightLeg: [-90, 0, -4], Torso: [3, 0, -2] },
  sit_sad:    { LeftArm: [-30, 0, -14], RightArm: [-30, 0, 14], LeftLeg: [-90, 0, 4], RightLeg: [-90, 0, -4], Torso: [14, 0, 0] },
  sit_hug:    { LeftArm: [-78, 0, -40], RightArm: [-78, 0, 40], LeftLeg: [-90, 0, 8], RightLeg: [-90, 0, -8], Torso: [-4, 0, 0] },
  hold_look:  { LeftArm: [-6, 0, 6], RightArm: [-96, 0, 18], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], Torso: [6, 0, 0] }, // looking at something held up in the right hand
  // Gold Door, Gray Door: the friendship bracelet (LEFT wrist), knocking, holding hands in a falling ring
  show_wrist: { LeftArm: [-112, 0, -18], RightArm: [-6, 0, -6], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], Torso: [-2, 0, 0], busy: ['LeftArm'] },   // bracelet held up to camera
  look_wrist: { LeftArm: [-78, 0, -34], RightArm: [-8, 0, -6], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], Torso: [8, 0, 0], busy: ['LeftArm'] },     // looking down at it
  sit_wrist:  { LeftArm: [-70, 0, -30], RightArm: [-20, 0, -10], LeftLeg: [-90, 0, 4], RightLeg: [-90, 0, -4], Torso: [10, 0, 0], busy: ['LeftArm'] },
  wrist_tug:  { LeftArm: [-64, 0, -24], RightArm: [-20, 0, -10], LeftLeg: [-90, 0, 4], RightLeg: [-90, 0, -4], Torso: [6, 0, 0], busy: ['LeftArm'],
                osc: [{ joint: 'LeftArm', axis: 0, amp: 7, hz: 5.5 }, { joint: 'LeftArm', axis: 2, amp: 4, hz: 7.3 }] },  // the bracelet twitches
  pulled_up:  { LeftArm: [-172, 0, 6], RightArm: [-30, 0, -24], LeftLeg: [-6, 0, 4], RightLeg: [8, 0, -4], Torso: [-8, 0, 0], busy: ['LeftArm'],
                osc: [{ joint: 'LeftArm', axis: 0, amp: 4, hz: 6 }, { joint: 'Torso', axis: 0, amp: 1.5, hz: 6 }] },  // yanked up by the wrist
  sit_pulled: { LeftArm: [-165, 0, 6], RightArm: [-40, 0, -20], LeftLeg: [-90, 0, 4], RightLeg: [-90, 0, -4], Torso: [-6, 0, 0], busy: ['LeftArm'],
                osc: [{ joint: 'LeftArm', axis: 0, amp: 4, hz: 6 }] },
  knock:      { LeftArm: [-6, 0, 6], RightArm: [-96, 0, 10], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], Torso: [4, 0, 0], busy: ['RightArm'],
                osc: [{ joint: 'RightArm', axis: 0, amp: 10, hz: 3.4 }] },
  hold_hands: { LeftArm: [-14, 0, 40], RightArm: [-14, 0, -40], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3] },       // hands linked with the kids either side
  fall_ring:  { LeftArm: [-30, 0, 78], RightArm: [-30, 0, -78], LeftLeg: [-22, 0, 10], RightLeg: [14, 0, -10], Torso: [-4, 0, 0],
                osc: [{ joint: 'LeftLeg', axis: 0, amp: 16, hz: 2.2 }, { joint: 'RightLeg', axis: 0, amp: 16, hz: 2.2, phase: 0.5 },
                      { joint: 'LeftArm', axis: 2, amp: 5, hz: 1.4 }, { joint: 'RightArm', axis: 2, amp: -5, hz: 1.4 }] },
  take_hand:  { LeftArm: [-48, 0, -14], RightArm: [-6, 0, -6], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], Torso: [4, 0, 0], busy: ['LeftArm'] },     // left hand out to grab a friend's
  give_hand:  { LeftArm: [-6, 0, 6], RightArm: [-48, 0, 14], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], Torso: [4, 0, 0], busy: ['RightArm'] },
  build_up:   { LeftArm: [-150, 0, -8], RightArm: [-150, 0, 8], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], Torso: [-4, 0, 0],
                osc: [{ joint: 'LeftArm', axis: 0, amp: 5, hz: 1.2 }, { joint: 'RightArm', axis: 0, amp: 5, hz: 1.2, phase: 0.5 }] },  // placing a puff on top
  sit_step:   { LeftArm: [-36, 0, -10], RightArm: [-36, 0, 10], LeftLeg: [-80, 0, 6], RightLeg: [-80, 0, -6], Torso: [12, 0, 0] },           // elbows on knees, waiting
  dive:       { LeftArm: [-175, 0, 8], RightArm: [-175, 0, -8], LeftLeg: [10, 0, 3], RightLeg: [14, 0, -3], Torso: [70, 0, 0] },
  // Roblox-style emotes (motion polish adds the bounce / head sweep in scene.js)
  facepalm:   { LeftArm: [-6, 0, 6], RightArm: [-150, 0, 24], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], Torso: [9, 0, 0], busy: ['RightArm'],
                osc: [{ joint: 'Torso', axis: 1, amp: 3, hz: 0.9 }] },                                                  // hand to the face, head shakes slowly
  happy_bounce:{ LeftArm: [-40, 0, 30], RightArm: [-40, 0, -30], LeftLeg: [0, 0, 4], RightLeg: [0, 0, -4], Torso: [-3, 0, 0],
                osc: [{ joint: 'LeftArm', axis: 2, amp: 10, hz: 2.2 }, { joint: 'RightArm', axis: 2, amp: -10, hz: 2.2 }] },  // bounces on the spot
  look_around:{ LeftArm: [-4, 0, 5], RightArm: [-4, 0, -5], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3] },                       // head sweeps left/right
  talk_hands: { LeftArm: [-30, 0, 10], RightArm: [-34, 0, -12], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3],
                osc: [{ joint: 'RightArm', axis: 0, amp: 9, hz: 1.4 }, { joint: 'LeftArm', axis: 0, amp: 7, hz: 1.1, phase: 0.3 }] },
  // meme dub "pledge" (shots/meme_pledge): mic held out to someone's mouth, fist on heart (chest out), plane arms,
  // fists down shouting, a bat held up on the shoulder
  mic_out:    { LeftArm: [-6, 0, 6], RightArm: [-88, 0, -4], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], Torso: [5, 0, 0], busy: ['RightArm'] },
  mic_clap:   { LeftArm: [-62, 0, -16], RightArm: [-70, 0, 8], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], busy: ['RightArm'],
                osc: [{ joint: 'LeftArm', axis: 2, amp: 12, hz: 3.2 }] },
  mic_self:   { LeftArm: [-6, 0, 6], RightArm: [-122, 0, 28], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], Torso: [2, 0, 0], busy: ['RightArm'] },
  clap_in:    { LeftArm: [-74, 0, -26], RightArm: [-74, 0, 26], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3],
                osc: [{ joint: 'LeftArm', axis: 2, amp: 6, hz: 3.0 }, { joint: 'RightArm', axis: 2, amp: -6, hz: 3.0 }] },
  fist_heart: { LeftArm: [-8, 0, 10], RightArm: [-58, 0, 44], LeftLeg: [-3, 0, 5], RightLeg: [3, 0, -5], Torso: [-10, 0, 0] },
  shout_fists:{ LeftArm: [-18, 0, 22], RightArm: [-18, 0, -22], LeftLeg: [-3, 0, 6], RightLeg: [3, 0, -6], Torso: [-9, 0, 0],
                osc: [{ joint: 'Torso', axis: 0, amp: 2, hz: 3.0 }] },
  plane:      { LeftArm: [-6, 0, 84], RightArm: [-6, 0, -84], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], Torso: [0, 0, 0],
                osc: [{ joint: 'Torso', axis: 2, amp: 7, hz: 0.9 }] },
  bat_up:     { LeftArm: [-150, 0, 14], RightArm: [-6, 0, -6], LeftLeg: [0, 0, 4], RightLeg: [0, 0, -4], Torso: [-3, 0, 0], busy: ['LeftArm'] },  // bat in the LEFT hand
  bat_rest:   { LeftArm: [-24, 0, 6], RightArm: [-6, 0, -6], LeftLeg: [0, 0, 3], RightLeg: [0, 0, -3], busy: ['LeftArm'] },
  // House Defends You (Home Alone nod): both hands slapped on the cheeks, mouth wide open. Arms up beside the head with
  // the block hands on the cheeks, elbows out, a small back-lean and a fast tremble so it reads as the iconic scream
  cheek_scream:{ LeftArm: [-140, 0, -21], RightArm: [-140, 0, 21], LeftLeg: [-3, 0, 7], RightLeg: [3, 0, -7], Torso: [-6, 0, 0],
                busy: ['LeftArm', 'RightArm'],
                osc: [{ joint: 'Torso', axis: 2, amp: 1.2, hz: 9 }, { joint: 'LeftArm', axis: 2, amp: 1.5, hz: 9 }, { joint: 'RightArm', axis: 2, amp: -1.5, hz: 9 }] },
  // Boys vs Girls battle (shots/bvg_*): big "this one's for you" arms, tug-of-war pull (lean back, both hands on the rope
  // out in front), one-hand button slams (right / left), both fists pumping at the end
  arms_wide:  { LeftArm: [-34, 0, 66], RightArm: [-34, 0, -66], LeftLeg: [-3, 0, 7], RightLeg: [3, 0, -7], Torso: [-6, 0, 0],
                osc: [{ joint: 'LeftArm', axis: 2, amp: 5, hz: 2.0 }, { joint: 'RightArm', axis: 2, amp: -5, hz: 2.0 }] },
  tug_pull:   { LeftArm: [-78, 0, -16], RightArm: [-78, 0, 16], LeftLeg: [-26, 0, 4], RightLeg: [18, 0, -4], Torso: [-18, 0, 0],
                busy: ['LeftArm', 'RightArm'], osc: [{ joint: 'Torso', axis: 0, amp: 3, hz: 2.6 }] },
  slam_r:     { LeftArm: [-20, 0, 14], RightArm: [-58, 0, 4], LeftLeg: [-3, 0, 5], RightLeg: [3, 0, -5], Torso: [16, 0, 0], busy: ['RightArm'] },
  slam_l:     { LeftArm: [-58, 0, -4], RightArm: [-20, 0, -14], LeftLeg: [-3, 0, 5], RightLeg: [3, 0, -5], Torso: [16, 0, 0], busy: ['LeftArm'] },
  fists_pump: { LeftArm: [-150, 0, 30], RightArm: [-150, 0, -30], LeftLeg: [-4, 0, 9], RightLeg: [4, 0, -9], Torso: [-6, 0, 0],
                osc: [{ joint: 'LeftArm', axis: 0, amp: 16, hz: 3.0 }, { joint: 'RightArm', axis: 0, amp: 16, hz: 3.0, phase: 0.5 },
                      { joint: 'Torso', axis: 2, amp: 3, hz: 1.5 }] },
};

export const JOINTS = ['Torso', 'LeftArm', 'RightArm', 'LeftLeg', 'RightLeg'];
