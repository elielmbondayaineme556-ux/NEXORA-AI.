package ai.nexora.mobile;

import java.util.Locale;

/** Offline, deterministic storyboard planner. No trained model or video synthesis. */
public final class NexoraBrain {
    private NexoraBrain() {}

    public static String plan(String description) {
        String scene = description == null ? "" : description.trim();
        if (scene.isEmpty()) return "";
        String lower = scene.toLowerCase(Locale.ROOT);
        boolean drawn = has(lower, "manga", "anime", "dessin animé", "cartoon");
        boolean action = has(lower, "combat", "course", "poursuite", "action", "fuite");
        boolean dialogue = has(lower, "dialogue", "parle", "conversation", "discute");
        boolean landscape = has(lower, "paysage", "montagne", "forêt", "mer", "ville");
        String style = drawn ? "Animation dessinée : conserver les mêmes traits et couleurs."
                : "Conserver une direction visuelle et un éclairage cohérents.";
        String opening = landscape ? "Plan large pour situer le décor."
                : "Plan d’ensemble pour situer les sujets et le décor.";
        String middle = action ? "Suivre le mouvement du sujet en gardant l’action lisible."
                : dialogue ? "Plan rapproché sur le sujet qui parle."
                : "Plan rapproché sur le détail principal.";
        String ending = action ? "Plan stable sur la fin du mouvement."
                : "Plan stable pour conclure la scène.";
        return "NEXORA BRAIN — planification locale par règles\n\n"
                + "Description : " + scene + "\nStyle : " + style
                + "\n\n1. Ensemble (0–3 s)\n" + opening
                + "\n\n2. Rapproché (3–6 s)\n" + middle
                + "\nMouvement : " + NexoraMotion.cues(scene)
                + "\n\n3. Final (6–9 s)\n" + ending
                + "\n\nContinuité : " + NexoraScene.continuity(scene)
                + "\n" + NexoraScene.timing()
                + "\n\nLimite : ce storyboard est généré par des règles, pas par un modèle vidéo IA.";
    }

    private static boolean has(String text, String... terms) {
        for (String term : terms) if (text.contains(term)) return true;
        return false;
    }
}
