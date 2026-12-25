package ai.nexora.mobile;
import android.app.Activity;
import android.os.Bundle;
import android.view.View;
import android.widget.*;
import android.graphics.Color;

public class MainActivity extends Activity {
    private String currentScene = "";
    private String currentStoryboard = "";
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
        Button copy = new Button(this); copy.setText("Copier le storyboard");
        copy.setEnabled(false);
        layout.addView(copy);
        copy.setOnClickListener(v -> {
            android.content.ClipboardManager clipboard = (android.content.ClipboardManager) getSystemService(CLIPBOARD_SERVICE);
            clipboard.setPrimaryClip(android.content.ClipData.newPlainText("NEXORA AI storyboard", currentStoryboard));
            Toast.makeText(this, "Storyboard copié", Toast.LENGTH_SHORT).show();
        });
        TextView output = new TextView(this); output.setTextColor(Color.WHITE);
        output.setPadding(0,dp(16),0,0); layout.addView(output);
        NexoraAnimationView preview = new NexoraAnimationView(this);
        layout.addView(preview, new LinearLayout.LayoutParams(-1, dp(160)));
        Button play = new Button(this);
        play.setText("Lire l’aperçu animé");
        play.setEnabled(false);
        layout.addView(play);
        play.setOnClickListener(v -> preview.play());
        Button export = new Button(this);
        export.setText("Exporter en MP4");
        export.setEnabled(false);
        layout.addView(export);
        export.setOnClickListener(v -> {
            android.content.Intent intent = new android.content.Intent(android.content.Intent.ACTION_CREATE_DOCUMENT);
            intent.addCategory(android.content.Intent.CATEGORY_OPENABLE);
            intent.setType("video/mp4");
            intent.putExtra(android.content.Intent.EXTRA_TITLE, "NEXORA-storyboard.mp4");
            startActivityForResult(intent, 42);
        });
        button.setOnClickListener(v -> {
            String s = prompt.getText().toString().trim();
            if (s.isEmpty()) { prompt.setError("Décris une scène"); return; }
            preview.stop();
            currentScene = s;
            currentStoryboard = NexoraBrain.plan(s);
            output.setText(currentStoryboard);
            copy.setEnabled(true);
            play.setEnabled(true);
            export.setEnabled(true);
        });
        setContentView(scroll);
    }
    @Override protected void onActivityResult(int request, int result, android.content.Intent data) {
        super.onActivityResult(request, result, data);
        if (request != 42 || result != RESULT_OK || data == null || data.getData() == null) return;
        android.net.Uri destination = data.getData();
        Toast.makeText(this, "Export en cours…", Toast.LENGTH_LONG).show();
        new Thread(() -> {
            try {
                NexoraVideoExport.export(getApplicationContext(), destination, currentScene);
                runOnUiThread(() -> Toast.makeText(this, "MP4 enregistré", Toast.LENGTH_LONG).show());
            } catch (Exception e) {
                runOnUiThread(() -> Toast.makeText(this, "Échec de l’export : " + e.getClass().getSimpleName(), Toast.LENGTH_LONG).show());
            }
        }).start();
    }
}
