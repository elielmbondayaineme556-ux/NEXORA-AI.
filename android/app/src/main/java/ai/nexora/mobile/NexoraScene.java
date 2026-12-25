package ai.nexora.mobile;

import java.util.Locale;

/** Offline scene metadata rules; no trained video model. */
public final class NexoraScene {
    private NexoraScene() {}
    public static final int SHOT_SECONDS = 3;
    public static final int SHOT_COUNT = 3;
    public static final int TOTAL_SECONDS = SHOT_SECONDS * SHOT_COUNT;

    public static String continuity(String description) {
        String s = description == null ? "" : description.toLowerCase(Locale.ROOT);
        String style = s.contains("manga") || s.contains("anime") || s.contains("cartoon")
                ? "Conserver le style dessiné et les mêmes traits."
                : "Conserver le même style visuel.";
        return style + " Garder les mêmes sujets, décors et éclairage entre les trois plans.";
    }

    public static String timing() {
        return "Durée indicative : " + SHOT_SECONDS + " secondes par plan, soit "
                + TOTAL_SECONDS + " secondes au total.";
    }

    public static int shotAt(float progress) {
        return Math.max(0, Math.min(SHOT_COUNT - 1, (int) progress));
    }
}
