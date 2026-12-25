package ai.nexora.mobile;

import android.content.Context;
import android.net.Uri;
import android.graphics.*;
import android.media.*;
import android.view.Surface;
import java.io.*;
import java.nio.ByteBuffer;

/** Local abstract storyboard export, not AI-generated video. */
public final class NexoraVideoExport {
    private NexoraVideoExport() {}
    private static void drawWrapped(Canvas canvas, Paint paint, String text, float x, float y, int maxChars, int lineHeight) {
        String clean = text.replace('\n', ' ').trim();
        if (clean.isEmpty()) return;
        String[] words = clean.split("\\s+");
        StringBuilder line = new StringBuilder();
        int lines = 0;
        for (String word : words) {
            if (line.length() > 0 && line.length() + word.length() + 1 > maxChars) {
                if (lines >= 4) return;
                canvas.drawText(line.toString(), x, y + lines * lineHeight, paint);
                lines++;
                line.setLength(0);
            }
            if (line.length() > 0) line.append(' ');
            line.append(word);
        }
        if (line.length() > 0 && lines < 4) canvas.drawText(line.toString(), x, y + lines * lineHeight, paint);
    }
    public static void export(Context context, Uri destination, String sceneDescription) throws Exception {
        File temp = File.createTempFile("nexora-", ".mp4", context.getCacheDir());
        MediaCodec codec = null;
        MediaMuxer muxer = null;
        Surface surface = null;
        boolean started = false, muxStarted = false;
        try {
            MediaFormat format = MediaFormat.createVideoFormat("video/avc", 640, 360);
            format.setInteger(MediaFormat.KEY_COLOR_FORMAT, MediaCodecInfo.CodecCapabilities.COLOR_FormatSurface);
            format.setInteger(MediaFormat.KEY_BIT_RATE, 1000000);
            format.setInteger(MediaFormat.KEY_FRAME_RATE, 15);
            format.setInteger(MediaFormat.KEY_I_FRAME_INTERVAL, 2);
            codec = MediaCodec.createEncoderByType("video/avc");
            codec.configure(format, null, null, MediaCodec.CONFIGURE_FLAG_ENCODE);
            surface = codec.createInputSurface();
            codec.start(); started = true;
            muxer = new MediaMuxer(temp.getAbsolutePath(), MediaMuxer.OutputFormat.MUXER_OUTPUT_MPEG_4);
            int track = -1;
            MediaCodec.BufferInfo info = new MediaCodec.BufferInfo();
            Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
            String[] labels = {"Plan 1 - Ensemble", "Plan 2 - Rapproche", "Plan 3 - Final"};
            long start = android.os.SystemClock.elapsedRealtime();
            for (int i = 0; i < NexoraScene.TOTAL_SECONDS * 15; i++) {
                long due = start + i * 1000L / 15;
                long wait = due - android.os.SystemClock.elapsedRealtime();
                if (wait > 0) Thread.sleep(wait);
                Canvas canvas = surface.lockCanvas(null);
                try {
                    float progress = i / (15f * NexoraScene.SHOT_SECONDS);
                    int index = NexoraScene.shotAt(progress);
                    float phase = NexoraMotion.smoothProgress(progress - index);
                    canvas.drawColor(Color.rgb(24,34,54));
                    paint.setColor(Color.rgb(139,183,255));
                    canvas.drawCircle(640 * (0.12f + 0.60f * phase), 360 * 0.48f, 360 * 0.12f, paint);
                    paint.setColor(Color.WHITE); paint.setTextSize(22);
                    canvas.drawText(labels[index], 12, 42, paint);
                    paint.setTextSize(16);
                    paint.setColor(Color.rgb(225,232,245));
                    drawWrapped(canvas, paint, sceneDescription == null ? "" : sceneDescription, 12, 78, 48, 22);
                    paint.setColor(Color.rgb(139,183,255));
                    canvas.drawRect(0, 355, 640 * progress / NexoraScene.SHOT_COUNT, 360, paint);
                } finally { surface.unlockCanvasAndPost(canvas); }
                int result;
                while ((result = codec.dequeueOutputBuffer(info, 0)) != MediaCodec.INFO_TRY_AGAIN_LATER) {
                    if (result == MediaCodec.INFO_OUTPUT_FORMAT_CHANGED) {
                        track = muxer.addTrack(codec.getOutputFormat()); muxer.start(); muxStarted = true;
                    } else if (result >= 0) {
                        ByteBuffer buffer = codec.getOutputBuffer(result);
                        if ((info.flags & MediaCodec.BUFFER_FLAG_CODEC_CONFIG) == 0 && info.size > 0 && muxStarted && buffer != null) {
                            buffer.position(info.offset); buffer.limit(info.offset + info.size);
                            muxer.writeSampleData(track, buffer, info);
                        }
                        codec.releaseOutputBuffer(result, false);
                    }
                }
            }
            codec.signalEndOfInputStream();
            boolean eos = false;
            long deadline = android.os.SystemClock.elapsedRealtime() + 15000;
            while (!eos && android.os.SystemClock.elapsedRealtime() < deadline) {
                int result = codec.dequeueOutputBuffer(info, 10000);
                if (result == MediaCodec.INFO_OUTPUT_FORMAT_CHANGED) {
                    track = muxer.addTrack(codec.getOutputFormat()); muxer.start(); muxStarted = true;
                } else if (result >= 0) {
                    ByteBuffer buffer = codec.getOutputBuffer(result);
                    if ((info.flags & MediaCodec.BUFFER_FLAG_CODEC_CONFIG) == 0 && info.size > 0 && muxStarted && buffer != null) {
                        buffer.position(info.offset); buffer.limit(info.offset + info.size);
                        muxer.writeSampleData(track, buffer, info);
                    }
                    eos = (info.flags & MediaCodec.BUFFER_FLAG_END_OF_STREAM) != 0;
                    codec.releaseOutputBuffer(result, false);
                }
            }
            if (!eos || !muxStarted) throw new IOException("Encodage vidéo incomplet");
            muxer.stop(); muxStarted = false;
            try (InputStream in = new FileInputStream(temp);
                 OutputStream out = context.getContentResolver().openOutputStream(destination, "wt")) {
                if (out == null) throw new IOException("Fichier inaccessible");
                byte[] buf = new byte[8192]; int n;
                while ((n = in.read(buf)) != -1) out.write(buf, 0, n);
            }
        } finally {
            if (muxer != null) { if (muxStarted) try { muxer.stop(); } catch (Exception ignored) {} muxer.release(); }
            if (codec != null) { if (started) try { codec.stop(); } catch (Exception ignored) {} codec.release(); }
            if (surface != null) surface.release();
            temp.delete();
        }
    }
}
