package ai.nexora.mobile;

/** Text-only scene planning rules; no video rendering. */
public final class NexoraScene {
    private NexoraScene() {}
    public static String continuity(String description) {
        String s = description == null ? "" : description.toLowerCase(java.util.Locale.ROOT);
        String style = s.contains("manga") || s.contains("anime") ? "Conserver le style dessiné et les mêmes traits." : "Conserver le même style visuel.";
        return style + " Garder les mêmes sujets, décors et éclairage entre les trois plans.";
    }
    public static String timing() {
        return "Durée indicative : 3 secondes par plan, soit 9 secondes au total.";
    }
}
