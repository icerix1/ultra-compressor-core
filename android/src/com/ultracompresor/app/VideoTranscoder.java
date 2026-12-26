package com.ultracompresor.app;

import android.content.Context;
import android.media.MediaCodec;
import android.media.MediaCodecInfo;
import android.media.MediaExtractor;
import android.media.MediaFormat;
import android.media.MediaMuxer;
import android.net.Uri;
import android.view.Surface;

import java.io.File;
import java.nio.ByteBuffer;

/**
 * Recomprime un video con el decodificador y el codificador del teléfono (MediaCodec), leyendo y
 * escribiendo directo en disco. Mantiene la resolución y copia el audio tal cual. Ante cualquier caso
 * que no domina (HDR, audio que no es AAC, tamaños raros) lanza una excepción y la app usa el motor web.
 */
final class VideoTranscoder {
    interface Progress {
        void at(double p);
        boolean stopped();
    }

    private static final String AVC = "video/avc";
    private static final long STALL_NS = 30_000_000_000L;

    private static double num(MediaFormat f, String key, double def) {
        if (!f.containsKey(key)) return def;
        try { return f.getInteger(key); } catch (Exception e) { /* puede venir como decimal */ }
        try { return f.getFloat(key); } catch (Exception e) { /* o como largo */ }
        try { return f.getLong(key); } catch (Exception e) { return def; }
    }

    private static MediaCodec encoder(int w, int h, int fps, int bitrate, boolean high) throws Exception {
        MediaFormat of = MediaFormat.createVideoFormat(AVC, w, h);
        of.setInteger(MediaFormat.KEY_COLOR_FORMAT, MediaCodecInfo.CodecCapabilities.COLOR_FormatSurface);
        of.setInteger(MediaFormat.KEY_BIT_RATE, bitrate);
        of.setInteger(MediaFormat.KEY_FRAME_RATE, fps);
        of.setInteger(MediaFormat.KEY_I_FRAME_INTERVAL, 2);
        if (high) { // perfil High: misma calidad con menos peso
            of.setInteger(MediaFormat.KEY_PROFILE, MediaCodecInfo.CodecProfileLevel.AVCProfileHigh);
            of.setInteger(MediaFormat.KEY_LEVEL, MediaCodecInfo.CodecProfileLevel.AVCLevel41);
        }
        MediaCodec enc = MediaCodec.createEncoderByType(AVC);
        try {
            MediaCodecInfo.VideoCapabilities caps = enc.getCodecInfo().getCapabilitiesForType(AVC).getVideoCapabilities();
            if (!caps.isSizeSupported(w, h)) throw new Exception("tamaño no soportado");
            enc.configure(of, null, null, MediaCodec.CONFIGURE_FLAG_ENCODE);
            return enc;
        } catch (Exception e) {
            enc.release();
            throw e;
        }
    }

    /** Devuelve {ancho, alto, kbps pedidos}. */
    static int[] run(Context ctx, Uri src, long srcSize, File out, double factor, double bpp, Progress cb) throws Exception {
        MediaExtractor ex = new MediaExtractor();
        MediaCodec dec = null, enc = null;
        MediaMuxer mux = null;
        Surface surface = null;
        boolean muxStarted = false;
        try {
            ex.setDataSource(ctx, src, null);
            int vTrack = -1, aTrack = -1;
            MediaFormat vf = null, af = null;
            for (int i = 0; i < ex.getTrackCount(); i++) {
                MediaFormat f = ex.getTrackFormat(i);
                String m = f.getString(MediaFormat.KEY_MIME);
                if (m == null) continue;
                if (m.startsWith("video/") && vTrack < 0) { vTrack = i; vf = f; }
                else if (m.startsWith("audio/") && aTrack < 0) { aTrack = i; af = f; }
            }
            if (vTrack < 0) throw new Exception("sin video");
            String mime = vf.getString(MediaFormat.KEY_MIME);
            if (mime.contains("dolby")) throw new Exception("Dolby Vision");
            if (af != null && !"audio/mp4a-latm".equals(af.getString(MediaFormat.KEY_MIME))) throw new Exception("audio no AAC");
            int transfer = (int) num(vf, MediaFormat.KEY_COLOR_TRANSFER, 0);
            if (transfer == MediaFormat.COLOR_TRANSFER_ST2084 || transfer == MediaFormat.COLOR_TRANSFER_HLG) throw new Exception("HDR");
            int w = (int) num(vf, MediaFormat.KEY_WIDTH, 0), h = (int) num(vf, MediaFormat.KEY_HEIGHT, 0);
            long durUs = (long) num(vf, MediaFormat.KEY_DURATION, 0);
            if (w < 16 || h < 16 || (w & 1) != 0 || (h & 1) != 0 || durUs <= 0) throw new Exception("formato");
            int rot = (int) num(vf, "rotation-degrees", 0);
            if (rot % 90 != 0) rot = 0;
            double fps = num(vf, MediaFormat.KEY_FRAME_RATE, 30);
            if (fps < 1 || fps > 240) fps = 30;
            double secs = durUs / 1e6;
            double audioBps = af == null ? 0 : num(af, MediaFormat.KEY_BIT_RATE, 128000);
            double srcVideo = Math.max(100e3, srcSize * 8.0 / secs - audioBps);
            int bitrate = (int) Math.max(80e3, Math.min(w * (double) h * fps * bpp, srcVideo * factor));

            try { enc = encoder(w, h, (int) Math.round(fps), bitrate, true); }
            catch (Exception e) { enc = encoder(w, h, (int) Math.round(fps), bitrate, false); }
            surface = enc.createInputSurface();
            enc.start();

            vf.setInteger("rotation-degrees", 0); // el giro se anota en el archivo de salida, no se aplica dos veces
            dec = MediaCodec.createDecoderByType(mime);
            dec.configure(vf, surface, null, 0);
            dec.start();

            mux = new MediaMuxer(out.getPath(), MediaMuxer.OutputFormat.MUXER_OUTPUT_MPEG_4);
            mux.setOrientationHint(((rot % 360) + 360) % 360);
            int vOut = -1, aOut = -1;

            ex.selectTrack(vTrack);
            MediaCodec.BufferInfo bi = new MediaCodec.BufferInfo();
            boolean inDone = false, decDone = false, encDone = false;
            long lastMove = System.nanoTime();
            while (!encDone) {
                if (cb.stopped()) throw new Exception("cancelado");
                if (System.nanoTime() - lastMove > STALL_NS) throw new Exception("sin avance");
                if (!inDone) {
                    int ii = dec.dequeueInputBuffer(5000);
                    if (ii >= 0) {
                        ByteBuffer b = dec.getInputBuffer(ii);
                        int n = b == null ? -1 : ex.readSampleData(b, 0);
                        if (n < 0) { dec.queueInputBuffer(ii, 0, 0, 0, MediaCodec.BUFFER_FLAG_END_OF_STREAM); inDone = true; }
                        else { dec.queueInputBuffer(ii, 0, n, ex.getSampleTime(), 0); ex.advance(); }
                        lastMove = System.nanoTime();
                    }
                }
                if (!decDone) {
                    int oi = dec.dequeueOutputBuffer(bi, 5000);
                    if (oi >= 0) {
                        boolean eos = (bi.flags & MediaCodec.BUFFER_FLAG_END_OF_STREAM) != 0;
                        if (bi.size > 0) dec.releaseOutputBuffer(oi, bi.presentationTimeUs * 1000); // al codificador, con su tiempo
                        else dec.releaseOutputBuffer(oi, false);
                        if (eos) { enc.signalEndOfInputStream(); decDone = true; }
                        lastMove = System.nanoTime();
                    }
                }
                for (;;) {
                    int eo = enc.dequeueOutputBuffer(bi, decDone ? 5000 : 0);
                    if (eo == MediaCodec.INFO_TRY_AGAIN_LATER) break;
                    if (eo == MediaCodec.INFO_OUTPUT_FORMAT_CHANGED) {
                        if (muxStarted) throw new Exception("formato cambió");
                        vOut = mux.addTrack(enc.getOutputFormat());
                        if (af != null) aOut = mux.addTrack(af);
                        mux.start();
                        muxStarted = true;
                    } else if (eo >= 0) {
                        ByteBuffer b = enc.getOutputBuffer(eo);
                        if ((bi.flags & MediaCodec.BUFFER_FLAG_CODEC_CONFIG) != 0) bi.size = 0;
                        if (bi.size > 0 && b != null) {
                            if (!muxStarted) throw new Exception("sin formato");
                            mux.writeSampleData(vOut, b, bi);
                            cb.at(Math.min(0.97, bi.presentationTimeUs / (double) durUs * 0.97));
                        }
                        boolean eos = (bi.flags & MediaCodec.BUFFER_FLAG_END_OF_STREAM) != 0;
                        enc.releaseOutputBuffer(eo, false);
                        lastMove = System.nanoTime();
                        if (eos) { encDone = true; break; }
                    }
                }
            }
            if (!muxStarted) throw new Exception("sin salida");

            // El audio se copia tal cual: no pierde nada
            if (aOut >= 0) {
                ex.unselectTrack(vTrack);
                ex.selectTrack(aTrack);
                ex.seekTo(0, MediaExtractor.SEEK_TO_CLOSEST_SYNC);
                ByteBuffer buf = ByteBuffer.allocate((int) Math.max(1 << 20, num(af, MediaFormat.KEY_MAX_INPUT_SIZE, 0)));
                for (;;) {
                    if (cb.stopped()) throw new Exception("cancelado");
                    int n = ex.readSampleData(buf, 0);
                    if (n < 0) break;
                    bi.set(0, n, ex.getSampleTime(), (ex.getSampleFlags() & MediaExtractor.SAMPLE_FLAG_SYNC) != 0 ? MediaCodec.BUFFER_FLAG_KEY_FRAME : 0);
                    mux.writeSampleData(aOut, buf, bi);
                    ex.advance();
                }
            }
            mux.stop();
            muxStarted = false;
            mux.release();
            mux = null;
            verify(out, durUs, af != null);
            cb.at(0.99);
            return new int[]{w, h, bitrate / 1000};
        } finally {
            try { if (dec != null) { dec.stop(); } } catch (Exception ignored) { }
            try { if (dec != null) dec.release(); } catch (Exception ignored) { }
            try { if (enc != null) { enc.stop(); } } catch (Exception ignored) { }
            try { if (enc != null) enc.release(); } catch (Exception ignored) { }
            try { if (surface != null) surface.release(); } catch (Exception ignored) { }
            try { if (mux != null) { if (muxStarted) mux.stop(); mux.release(); } } catch (Exception ignored) { }
            try { ex.release(); } catch (Exception ignored) { }
        }
    }

    /** El resultado tiene que tener video, la misma duración y, si el original tenía, audio. Si no, se descarta. */
    private static void verify(File out, long durUs, boolean wantAudio) throws Exception {
        MediaExtractor x = new MediaExtractor();
        try {
            x.setDataSource(out.getPath());
            boolean v = false, a = false;
            long d = 0;
            for (int i = 0; i < x.getTrackCount(); i++) {
                MediaFormat f = x.getTrackFormat(i);
                String m = f.getString(MediaFormat.KEY_MIME);
                if (m == null) continue;
                if (m.startsWith("video/")) { v = true; d = (long) num(f, MediaFormat.KEY_DURATION, 0); }
                if (m.startsWith("audio/")) a = true;
            }
            if (!v || (wantAudio && !a) || Math.abs(d - durUs) > Math.max(500_000, durUs / 50)) throw new Exception("resultado incompleto");
        } finally {
            x.release();
        }
    }

    private VideoTranscoder() { }
}
