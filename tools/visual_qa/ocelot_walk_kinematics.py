"""Offline rigid two-link authoring in the pilot's Y-up/Z sagittal plane.

No runtime IK, weights, vertex displacement or changes to limb lengths.
"""
import math

DUTY = .65
AMPLITUDE = 1.4  # Model pixels, not blocks.
LIFT = .9


def foot_path(phase):
    phase %= 1
    if phase <= DUTY:
        return -AMPLITUDE + 2*AMPLITUDE*phase/DUTY, 0.
    q = (phase-DUTY)/(1-DUTY)
    # Match stance velocity at liftoff/touchdown. A small toe overshoot is
    # intentional; easing the stance itself would introduce foot sliding.
    tangent = 2*AMPLITUDE*(1-DUTY)/DUTY
    z = AMPLITUDE*(4*q**3-6*q*q+1) + tangent*(2*q**3-3*q*q+q)
    return z, LIFT*math.sin(math.pi*q)**2


def solve_leg(hip, knee, ankle, target, *, bend_direction=None):
    def subtract(a, b):
        return [a[i]-b[i] for i in range(2)]
    v1, v2, goal = subtract(knee,hip), subtract(ankle,knee), subtract(target,hip)
    if not all(math.isfinite(x) for v in (v1,v2,goal) for x in v):
        raise ValueError('Nonfinite leg coordinates')
    a, b, distance = math.hypot(*v1), math.hypot(*v2), math.hypot(*goal)
    if min(a,b) <= 0 or not abs(a-b)+1e-8 < distance < a+b-1e-8:
        raise ValueError('Unreachable rigid leg target')
    cross = v1[0]*v2[1]-v1[1]*v2[0]
    if abs(cross) < 1e-8:
        raise ValueError('Ambiguous straight rest knee')
    rest_upper = math.atan2(v1[1],v1[0])
    rest_knee = math.atan2(cross,v1[0]*v2[0]+v1[1]*v2[1])
    if bend_direction not in (None, -1, 1):
        raise ValueError('Invalid knee bend direction')
    bend = math.copysign(math.acos((distance*distance-a*a-b*b)/(2*a*b)), cross if bend_direction is None else bend_direction)
    upper = math.atan2(goal[1],goal[0])-math.atan2(b*math.sin(bend),a+b*math.cos(bend))-rest_upper
    upper = math.atan2(math.sin(upper), math.cos(upper))
    lower = bend-rest_knee
    return upper, lower, -upper-lower
