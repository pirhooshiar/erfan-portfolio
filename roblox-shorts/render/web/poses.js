// Named R6 poses: joint -> [x, y, z] degrees (Three.js local axes; -x raises an arm forward/up).
// Right side is the character's right (screen-left when they face camera).
export const POSES = {
  stand:     { LeftArm: [-4, 0, 4],    RightArm: [-4, 0, -4],    LeftLeg: [0, 0, 2],  RightLeg: [0, 0, -2] },
  finger_up: { LeftArm: [-166, 0, 12], RightArm: [-10, 0, -6], LeftLeg: [0, 0, 3],  RightLeg: [0, 0, -3], Torso: [0, 0, 2] },
  point_up:  { LeftArm: [-6, 0, 5],    RightArm: [-172, 0, -6],  LeftLeg: [0, 0, 2],  RightLeg: [0, 0, -2] },
  wave:      { LeftArm: [-4, 0, 4],    RightArm: [-150, 0, -30], LeftLeg: [2, 0, 2],  RightLeg: [-2, 0, -2],
               osc: [{ joint: 'RightArm', axis: 2, amp: 18, hz: 1.6 }] },
  hands_hips:{ LeftArm: [-8, 0, 28],   RightArm: [-8, 0, -28],   LeftLeg: [0, 0, 5],  RightLeg: [0, 0, -5] },
  shrug:     { LeftArm: [-30, 0, 30],  RightArm: [-30, 0, -30],  LeftLeg: [0, 0, 2],  RightLeg: [0, 0, -2] },
};

export const JOINTS = ['Torso', 'LeftArm', 'RightArm', 'LeftLeg', 'RightLeg'];
