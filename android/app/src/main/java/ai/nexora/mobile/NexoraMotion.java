package ai.nexora.mobile;

/** Text-only motion cues for the preview; does not render video. */
public final class NexoraMotion {
    private NexoraMotion() {}
    public static String cues(String description) {
        String s = description == null ? "" : description.toLowerCase(java.util.Locale.ROOT);
        if (s.contains("course") || s.contains("poursuite"))
            return "Travelling latéral : suivre le déplacement du sujet.";
        if (s.contains("combat") || s.contains("action"))
            return "Caméra stable : garder les mouvements lisibles dans le cadre.";
        if (s.contains("marche") || s.contains("marcher"))
            return "Travelling lent : accompagner le sujet.";
        return "Caméra fixe : observer le mouvement principal du sujet.";
    }
}
