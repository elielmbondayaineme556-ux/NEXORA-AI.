package ai.nexora.mobile;

/** Local rule-based preview; no AI model or network required. */
public final class NexoraBrain {
    private NexoraBrain() {}
    public static String plan(String description) {
        String scene = description == null ? "" : description.trim();
        if (scene.isEmpty()) return "";
        String lower = scene.toLowerCase(java.util.Locale.ROOT);
        boolean action = lower.contains("combat") || lower.contains("course") || lower.contains("poursuite") || lower.contains("action");
        return "NEXORA BRAIN — aperçu local\n\n1. Plan d’ensemble\n" + scene
            + "\nCaméra : cadre large pour situer la scène.\n\n2. Plan rapproché\n"
            + (action ? "Suivre le mouvement du sujet, sans changer son apparence." : "Montrer un détail important du sujet.")
            + "\nMouvement : " + NexoraMotion.cues(scene)\n            + "\n\n3. Plan final\nRevenir à un cadre stable et conclure la scène."\n            + "\\n\\nContinuité : " + NexoraScene.continuity(scene)\n            + "\\n" + NexoraScene.timing();
    }
}
