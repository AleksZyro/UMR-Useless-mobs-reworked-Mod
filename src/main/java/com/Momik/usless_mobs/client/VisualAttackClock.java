package com.Momik.usless_mobs.client;

/** Render-only clock: packet arrival must not reverse a rigid attack motion. */
final class VisualAttackClock {
    private double phase;
    private double previousAge = Double.NaN;

    void reset() {
        previousAge = Double.NaN;
    }

    double sample(double receivedPhase, double age, double duration) {
        if (!Double.isFinite(previousAge) || age < previousAge) {
            phase = receivedPhase;
        } else {
            double elapsed = age - previousAge;
            double predicted = phase + elapsed;
            // Follow the server within a tick without reproducing packet jitter.
            // Corrections change playback speed by at most 20%, never its sign.
            double correction = Math.max(-.2D*elapsed, Math.min(.2D*elapsed,receivedPhase-predicted));
            phase = predicted + correction;
        }
        previousAge = age;
        return phase = Math.max(0,Math.min(duration,phase));
    }
}
