package ai.nexora.mobile;
import android.app.Activity;
import android.os.Bundle;
import android.view.View;
import android.widget.*;
import android.graphics.Color;

public class MainActivity extends Activity {
    private int dp(int n) { return Math.round(n * getResources().getDisplayMetrics().density); }
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        ScrollView scroll = new ScrollView(this);
        scroll.setBackgroundColor(Color.rgb(16,21,34));
        LinearLayout layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.VERTICAL);
        layout.setPadding(dp(20),dp(24),dp(20),dp(24));
        scroll.addView(layout);
        TextView title = new TextView(this);
        title.setText("NEXORA AI");
        title.setTextSize(30); title.setTextColor(Color.rgb(139,183,255));
        layout.addView(title);
        TextView info = new TextView(this);
        info.setText("Aperçu Android 0.1 — storyboard local");
        info.setTextColor(Color.WHITE); info.setPadding(0,dp(8),0,dp(16));
        layout.addView(info);
        EditText prompt = new EditText(this);
        prompt.setHint("Décris ta scène...");
        prompt.setTextColor(Color.WHITE); prompt.setHintTextColor(Color.LTGRAY);
        prompt.setMinLines(3); prompt.setGravity(48);
        layout.addView(prompt);
        Button button = new Button(this); button.setText("Préparer un storyboard");
        layout.addView(button);
        TextView output = new TextView(this); output.setTextColor(Color.WHITE);
        output.setPadding(0,dp(16),0,0); layout.addView(output);
        NexoraAnimationView preview = new NexoraAnimationView(this);
        layout.addView(preview, new LinearLayout.LayoutParams(-1, dp(160)));
        Button play = new Button(this);
        play.setText("Lire l’aperçu animé");
        play.setEnabled(false);
        layout.addView(play);
        play.setOnClickListener(v -> preview.play());
        button.setOnClickListener(v -> {
            String s = prompt.getText().toString().trim();
            if (s.isEmpty()) { prompt.setError("Décris une scène"); return; }
            preview.stop();
            output.setText(NexoraBrain.plan(s));
            play.setEnabled(true);
        });
        setContentView(scroll);
    }
}
