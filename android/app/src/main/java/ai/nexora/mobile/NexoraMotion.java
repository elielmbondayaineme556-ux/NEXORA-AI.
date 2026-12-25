package ai.nexora.mobile;

import java.util.Locale;

/** Offline motion planning rules; not a learned video model. */
public final class NexoraMotion {
    private NexoraMotion() {}

    public enum Camera { FIXED, FOLLOW, SLOW_TRACK }

    public static Camera camera(String description) {
        String s = description == null ? "" : description.toLowerCase(Locale.ROOT);
        if (s.contains("course") || s.contains("poursuite") || s.contains("fuite"))
            return Camera.FOLLOW;
        if (s.contains("combat") || s.contains("action")) return Camera.FIXED;
        if (s.contains("marche") || s.contains("marcher")) return Camera.SLOW_TRACK;
        return Camera.FIXED;
    }

    public static String cues(String description) {
        switch (camera(description)) {
            case FOLLOW: return "Travelling latéral : suivre le déplacement du sujet.";
            case SLOW_TRACK: return "Travelling lent : accompagner le sujet.";
            default: return "Caméra fixe : garder le mouvement lisible dans le cadre.";
        }
    }

    /** Normalized progress within a shot, clamped to [0,1]. */
    public static float smoothProgress(float progress) {
        float t = Math.max(0f, Math.min(1f, progress));
        return t * t * (3f - 2f * t);
    }
}
