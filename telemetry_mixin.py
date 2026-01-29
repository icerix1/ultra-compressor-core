import json
import os
import sys
import time
from pathlib import Path


class TelemetryMixin:
    def _telemetry_record(self, result, kind=''):
        try:
            try:
                lr = str(os.environ.get('ULTRA_LOW_RESOURCE', '') or '').strip().lower() in ('1', 'true', 'yes', 'y', 'on')
            except:
                lr = False
            if lr:
                try:
                    enabled = str(os.environ.get('ULTRA_TELEMETRY', '0') or '0').strip().lower() in ('1', 'true', 'yes', 'y', 'on')
                except:
                    enabled = False
                if not enabled:
                    return
            if not isinstance(result, dict):
                return
            ts = time.time()
            orig_path = ''
            out_path = ''
            try:
                orig_path = str(result.get('original_path') or '')
            except:
                orig_path = ''
            try:
                out_path = str(result.get('output_path') or '')
            except:
                out_path = ''
            ext = ''
            try:
                ext = str(Path(orig_path).suffix.lower()) if orig_path else ''
            except:
                ext = ''

            codec = ''
            try:
                if out_path and out_path.lower().endswith('.ultra') and os.path.exists(out_path):
                    with open(out_path, 'rb') as f:
                        b = f.read(64 * 1024)
                    mm = None
                    try:
                        mm = self.ai._ultra_peek_meta(b)
                    except:
                        mm = None
                    if isinstance(mm, dict):
                        cc = str(mm.get('c') or '').strip().lower()
                        ff = str(mm.get('f') or '').strip().lower()
                        codec = (cc + ('/' + ff if ff else '')).strip('/')
            except:
                codec = ''

            method = ''
            try:
                method = str(result.get('method') or '').strip()
            except:
                method = ''

            compression_time = 0.0
            try:
                compression_time = float(result.get('compression_time') or 0.0)
            except:
                compression_time = 0.0

            cpu_count = 0
            try:
                cpu_count = int(os.cpu_count() or 0)
            except:
                cpu_count = 0

            ev = {
                'ts': ts,
                'kind': str(kind or result.get('method') or ''),
                'method': method,
                'name': os.path.basename(orig_path) if orig_path else '',
                'ext': ext,
                'orig': int(result.get('original_size') or 0),
                'out': int(result.get('compressed_size') or 0),
                'saved': int(result.get('bytes_saved') or 0),
                'savings_percent': float(result.get('savings_percent') or 0.0),
                'format': str(result.get('format') or ''),
                'codec': codec,
                'ok': bool(result.get('success', True)),
                'compression_time': compression_time,
                'cpu_count': cpu_count,
                'platform': str(getattr(sys, 'platform', '') or '')
            }

            try:
                print('METRICS: ' + json.dumps(ev, ensure_ascii=False, separators=(',', ':')))
            except:
                pass

            try:
                if hasattr(self, 'ai') and self.ai and hasattr(self.ai, 'register_telemetry_event'):
                    self.ai.register_telemetry_event(ev)
            except:
                pass

            try:
                with self._telemetry_lock:
                    self._telemetry_events.append(ev)
                    if len(self._telemetry_events) > 5000:
                        self._telemetry_events = self._telemetry_events[-2000:]
            except:
                pass

            try:
                write_file = str(os.environ.get('ULTRA_TELEMETRY_WRITE_FILE', '0')).strip().lower() in ('1', 'true', 'yes', 'on')
            except:
                write_file = False
            if write_file:
                try:
                    p = str(os.environ.get('ULTRA_TELEMETRY_FILE', 'telemetry_metrics.jsonl') or 'telemetry_metrics.jsonl')
                except:
                    p = 'telemetry_metrics.jsonl'
                try:
                    with open(p, 'a', encoding='utf-8') as f:
                        f.write(json.dumps(ev, ensure_ascii=False) + '\n')
                except:
                    pass
        except:
            return

    def _telemetry_schedule_summary(self):
        try:
            ms = int(self._telemetry_interval_seconds * 1000)
            if ms < 60_000:
                ms = 60_000
        except:
            ms = 600_000
        try:
            self.root.after(ms, self._telemetry_emit_summary)
        except:
            pass

    def _telemetry_emit_summary(self):
        try:
            now = time.time()
            window = float(self._telemetry_interval_seconds)
            cutoff = now - window
            with self._telemetry_lock:
                evs = [e for e in (self._telemetry_events or []) if float(e.get('ts') or 0.0) >= cutoff]
            if not evs:
                try:
                    print(f"METRICS_SUMMARY: {{\"window_s\":{int(window)},\"count\":0}}")
                except:
                    pass
            else:
                total_orig = 0
                total_out = 0
                ok = 0
                for e in evs:
                    try:
                        total_orig += int(e.get('orig') or 0)
                        total_out += int(e.get('out') or 0)
                        ok += 1 if e.get('ok') else 0
                    except:
                        continue
                saved = max(0, total_orig - total_out)
                pct = 0.0
                try:
                    pct = (saved / total_orig) * 100.0 if total_orig else 0.0
                except:
                    pct = 0.0
                summ = {
                    'window_s': int(window),
                    'count': int(len(evs)),
                    'ok': int(ok),
                    'orig': int(total_orig),
                    'out': int(total_out),
                    'saved': int(saved),
                    'savings_percent': float(pct)
                }
                try:
                    print('METRICS_SUMMARY: ' + json.dumps(summ, ensure_ascii=False, separators=(',', ':')))
                except:
                    pass
        except:
            pass
        try:
            self._telemetry_schedule_summary()
        except:
            pass
