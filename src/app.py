import os
import time
import threading
from datetime import datetime
from collections import deque
from flask import Flask, render_template, request, jsonify, send_from_directory

app = Flask(__name__)

# ==============================================================================
# ENJIN OS TIMING: REAL-TIME STATE MACHINE, CIRCULAR BUFFER, SPOOLER & CHAOS TEST
# ==============================================================================
class RaceOSKernel:
    def __init__(self, race_duration_seconds=3600, buffer_capacity=150, debounce_seconds=3.0):
        self.race_duration = race_duration_seconds
        self.buffer_capacity = buffer_capacity
        self.debounce_seconds = debounce_seconds
        self.lock = threading.Lock()
        self.reset()

    def reset(self):
        with self.lock:
            self.state = 'STANDBY'  # STANDBY, RUNNING, PAUSED, FINISHED
            self.flag_off_epoch = None
            self.flag_off_clock_str = '--:--:--'
            self.finish_clock_str = '--:--:--'
            self.accumulated_active_sec = 0.0
            self.last_resume_epoch = None

            self.io_buffer = deque(maxlen=self.buffer_capacity)
            self.last_scan_ts = {}
            self.runners = {}
            self.telemetry = {
                'interrupts_received': 0,
                'records_spooled': 0,
                'duplicates_ignored': 0,
                'packets_dropped': 0
            }

    @staticmethod
    def format_duration(seconds):
        mins = int(seconds // 60)
        secs = seconds % 60
        return f"{mins:02d}:{secs:05.2f}"

    @staticmethod
    def format_clock(epoch_ts):
        return datetime.fromtimestamp(epoch_ts).strftime("%I:%M:%S %p")

    def _get_active_elapsed_unlocked(self, now_epoch=None):
        if now_epoch is None:
            now_epoch = time.time()
        if self.state == 'STANDBY':
            return 0.0
        elif self.state == 'RUNNING' and self.last_resume_epoch is not None:
            return self.accumulated_active_sec + max(0.0, now_epoch - self.last_resume_epoch)
        else:
            return self.accumulated_active_sec

    def start_or_resume(self):
        now = time.time()
        with self.lock:
            if self.state == 'STANDBY':
                self.state = 'RUNNING'
                self.flag_off_epoch = now
                self.flag_off_clock_str = self.format_clock(now)
                self.last_resume_epoch = now
                self.accumulated_active_sec = 0.0
            elif self.state == 'PAUSED':
                self.state = 'RUNNING'
                self.last_resume_epoch = now
            return self.state, self.flag_off_clock_str

    def pause(self):
        now = time.time()
        with self.lock:
            if self.state == 'RUNNING':
                self.accumulated_active_sec = self._get_active_elapsed_unlocked(now)
                self.last_resume_epoch = None
                self.state = 'PAUSED'
            return self.state

    def finish_now(self):
        now = time.time()
        with self.lock:
            if self.state in ('RUNNING', 'PAUSED'):
                self.accumulated_active_sec = self._get_active_elapsed_unlocked(now)
                self.last_resume_epoch = None
                self.state = 'FINISHED'
                self.finish_clock_str = self.format_clock(now)
            return self.state, self.finish_clock_str

    def receive_interrupt(self, runner_id, bypass_debounce=False):
        now = time.time()
        with self.lock:
            self.telemetry['interrupts_received'] += 1

            active_elapsed = self._get_active_elapsed_unlocked(now)
            if self.state == 'RUNNING' and active_elapsed >= self.race_duration:
                self.accumulated_active_sec = float(self.race_duration)
                self.last_resume_epoch = None
                self.state = 'FINISHED'
                self.finish_clock_str = self.format_clock(now)

            if self.state != 'RUNNING':
                return False, f"RACE_{self.state}"

            # Penapis pendua (Debounce 3 saat)
            if not bypass_debounce:
                last_ts = self.last_scan_ts.get(runner_id)
                if last_ts is not None and (now - last_ts) < self.debounce_seconds:
                    self.telemetry['duplicates_ignored'] += 1
                    return False, "DUPLICATE_IGNORED"

            # Semak kapasiti Circular I/O Buffer (Elak Buffer Overflow)
            if len(self.io_buffer) >= self.buffer_capacity:
                self.telemetry['packets_dropped'] += 1
                return False, "BUFFER_OVERFLOW"

            self.last_scan_ts[runner_id] = now
            self.io_buffer.append((runner_id, now, active_elapsed))
            return True, "OK"

    def process_buffer_to_spool(self):
        with self.lock:
            while self.io_buffer:
                runner_id, scan_epoch, elapsed_sec = self.io_buffer.popleft()
                elapsed = max(0.01, elapsed_sec)

                if runner_id not in self.runners:
                    self.runners[runner_id] = {
                        'id': runner_id,
                        'loops': 0,
                        'last_elapsed': 0.0,
                        'last_clock_str': self.flag_off_clock_str,
                        'total_time': 0.0,
                        'latest_loop_time': '--:--.--',
                        'loop_history': []
                    }

                r = self.runners[runner_id]
                split_sec = max(0.01, elapsed - r['last_elapsed'])
                loop_start_clock = r['last_clock_str']
                loop_end_clock = self.format_clock(scan_epoch)

                r['loops'] += 1
                r['last_elapsed'] = elapsed
                r['last_clock_str'] = loop_end_clock
                r['total_time'] = elapsed

                split_fmt = self.format_duration(split_sec)
                r['latest_loop_time'] = split_fmt
                r['loop_history'].append({
                    'loop': r['loops'],
                    'split': split_fmt,
                    'start_clock': loop_start_clock,
                    'end_clock': loop_end_clock
                })

                self.telemetry['records_spooled'] += 1

    def get_light_status(self):
        """Payload ringan (< 200 bytes) khusus untuk telefon Marshal supaya sifar lag."""
        now = time.time()
        with self.lock:
            active_elapsed = self._get_active_elapsed_unlocked(now)
            if self.state == 'RUNNING' and active_elapsed >= self.race_duration:
                self.accumulated_active_sec = float(self.race_duration)
                self.last_resume_epoch = None
                self.state = 'FINISHED'
                self.finish_clock_str = self.format_clock(now)
                active_elapsed = float(self.race_duration)

            remaining = max(0, int(self.race_duration - active_elapsed))
            return {
                'race_state': self.state,
                'flag_off_clock': self.flag_off_clock_str,
                'remaining_seconds': remaining,
                'records_spooled': self.telemetry['records_spooled']
            }

    def get_dashboard_snapshot(self):
        now = time.time()
        with self.lock:
            active_elapsed = self._get_active_elapsed_unlocked(now)
            if self.state == 'RUNNING' and active_elapsed >= self.race_duration:
                self.accumulated_active_sec = float(self.race_duration)
                self.last_resume_epoch = None
                self.state = 'FINISHED'
                self.finish_clock_str = self.format_clock(now)
                active_elapsed = float(self.race_duration)

            remaining = max(0, int(self.race_duration - active_elapsed))

            ranked = sorted(
                self.runners.values(),
                key=lambda x: (-x['loops'], x['total_time'])
            )

            leaderboard = []
            for r in ranked:
                leaderboard.append({
                    'id': r['id'],
                    'loops': r['loops'],
                    'latest_loop_time': r['latest_loop_time'],
                    'loop_history': list(r['loop_history']),
                    'total_time_formatted': self.format_duration(r['total_time'])
                })

            return {
                'race_state': self.state,
                'flag_off_clock': self.flag_off_clock_str,
                'finish_clock': self.finish_clock_str,
                'current_clock': self.format_clock(now),
                'remaining_seconds': remaining,
                'buffer_usage': len(self.io_buffer),
                'buffer_capacity': self.buffer_capacity,
                'telemetry': dict(self.telemetry),
                'leaderboard': leaderboard
            }


engine = RaceOSKernel(race_duration_seconds=3600, buffer_capacity=150)

def spooler_daemon():
    while True:
        engine.process_buffer_to_spool()
        time.sleep(0.03)  # Consumer thread memproses I/O buffer setiap 30ms

daemon_thread = threading.Thread(target=spooler_daemon, daemon=True)
daemon_thread.start()

def find_logo_file(keyword):
    search_dirs = [
        os.path.join(app.root_path, 'static'),
        app.root_path,
        os.path.dirname(app.root_path)
    ]
    valid_exts = ('.png', '.jpg', '.jpeg', '.webp', '.svg')
    for folder in search_dirs:
        if os.path.exists(folder):
            for fname in os.listdir(folder):
                if keyword in fname.lower() and fname.lower().endswith(valid_exts):
                    return folder, fname
    return None, None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/uthm-logo')
def uthm_logo():
    folder, fname = find_logo_file('uthm')
    if folder and fname:
        return send_from_directory(folder, fname)
    return '', 404

@app.route('/ftk-logo')
def ftk_logo():
    folder, fname = find_logo_file('ftk')
    if folder and fname:
        return send_from_directory(folder, fname)
    return '', 404

@app.route('/race/start', methods=['POST'])
def start_race():
    state, flag_clock = engine.start_or_resume()
    return jsonify({'status': 'ok', 'race_state': state, 'flag_off_clock': flag_clock})

@app.route('/race/pause', methods=['POST'])
def pause_race():
    state = engine.pause()
    return jsonify({'status': 'ok', 'race_state': state})

@app.route('/race/finish', methods=['POST'])
def finish_race():
    state, finish_clock = engine.finish_now()
    return jsonify({'status': 'ok', 'race_state': state, 'finish_clock': finish_clock})

@app.route('/scan', methods=['POST'])
def scan_qr():
    data = request.get_json(silent=True) or {}
    runner_id = str(data.get('runner_id', '')).strip().upper()
    if not runner_id:
        return jsonify({'status': 'error', 'message': 'Runner ID kosong'}), 400

    accepted, reason = engine.receive_interrupt(runner_id)
    if not accepted:
        status_code = 409 if reason.startswith('RACE_') else 200
        return jsonify({'status': 'rejected', 'reason': reason, 'runner_id': runner_id}), status_code

    return jsonify({'status': 'ok', 'runner_id': runner_id})

@app.route('/chaos_test', methods=['POST'])
def chaos_test():
    data = request.get_json(silent=True) or {}
    runners_count = min(500, max(50, int(data.get('runners', 300))))
    mode = data.get('mode', 'demo')

    if engine.state == 'STANDBY':
        engine.start_or_resume()

    def run_load():
        for i in range(1, runners_count + 1):
            prefix = "MO" if i % 2 == 1 else "WO"
            rid = f"{prefix}-{i:03d}"
            engine.receive_interrupt(rid)
            if mode == 'chaos':
                engine.receive_interrupt(rid)
            if i % 45 == 0:
                time.sleep(0.015)

    threading.Thread(target=run_load, daemon=True).start()
    return jsonify({'status': 'ok', 'mode': mode, 'runners': runners_count})

@app.route('/api/status')
def get_light_status():
    return jsonify(engine.get_light_status())

@app.route('/api/leaderboard')
def get_leaderboard():
    return jsonify(engine.get_dashboard_snapshot())

@app.route('/reset', methods=['POST'])
def reset_race():
    engine.reset()
    return jsonify({'status': 'reset_ok'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
