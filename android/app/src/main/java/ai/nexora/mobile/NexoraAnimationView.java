package ai.nexora.mobile;

import android.animation.ValueAnimator;
import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.view.View;
import android.view.animation.LinearInterpolator;

/** Abstract storyboard preview, not generated video. */
public final class NexoraAnimationView extends View {
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private ValueAnimator animator;
    private float progress;
    private boolean ready;
    private static final String[] LABELS = {"Plan 1 - Ensemble", "Plan 2 - Rapproché", "Plan 3 - Final"};

    public NexoraAnimationView(Context context) { super(context); setContentDescription("Aperçu animé du storyboard"); }
    public void play() {
        stop();
        ready = true;
        progress = 0;
        animator = ValueAnimator.ofFloat(0f, NexoraScene.SHOT_COUNT);
        animator.setDuration(NexoraScene.TOTAL_SECONDS * 1000L);
        animator.setInterpolator(new LinearInterpolator());
        animator.addUpdateListener(a -> { progress = (Float) a.getAnimatedValue(); invalidate(); });
        animator.start();
    }
    public void stop() {
        if (animator != null) { animator.cancel(); animator = null; }
    }
    @Override protected void onDetachedFromWindow() { stop(); super.onDetachedFromWindow(); }
    @Override protected void onDraw(Canvas c) {
        super.onDraw(c);
        if (!ready) return;
        float w = getWidth(), h = getHeight();
        int index = NexoraScene.shotAt(progress);
        float phase = NexoraMotion.smoothProgress(progress - index);
        c.drawColor(Color.rgb(24, 34, 54));
        paint.setColor(Color.rgb(139, 183, 255));
        float x = w * (0.12f + 0.60f * phase);
        c.drawCircle(x, h * 0.48f, h * 0.12f, paint);
        paint.setColor(Color.WHITE);
        paint.setTextSize(16 * getResources().getDisplayMetrics().scaledDensity);
        c.drawText(LABELS[index], 12, h * 0.20f, paint);
        paint.setColor(Color.rgb(139, 183, 255));
        c.drawRect(0, h - 5, w * progress / NexoraScene.SHOT_COUNT, h, paint);
    }
}
