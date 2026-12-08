from flask import Flask, render_template, request, jsonify
import threading
import queue
import time

app = Flask(__name__)

# ==============================================================================
# OS CONCEPTS: I/O BUFFERING & DOUBLE BUFFERING
# ==============================================================================
BUFFER_CAPACITY = 100
io_input_buffer = queue.Queue(maxsize=BUFFER_CAPACITY)

front_buffer_leaderboard = {}
back_buffer_leaderboard = {}
buffer_lock = threading.Lock()

RACE_DURATION_SECONDS = 3600  # 1 Jam (3600 saat)
DEBOUNCE_SECONDS = 5          # Had minimum 5 saat antara loop (mudah untuk demo)
race_start_time = time.time()

telemetry = {
    "interrupts_received": 0,
    "records_spooled": 0,
    "duplicates_ignored": 0,
    "buffer_drops": 0
}

def format_duration(seconds):
    """Format saat kepada MM:SS.ms (Contoh: 01:12.45)"""
    mins = int(seconds // 60)
    secs = seconds % 60
    return f"{mins:02d}:{secs:05.2f}"

# ==============================================================================
# OS CONCEPT: FAST BACKGROUND SPOOLER THREAD
# ==============================================================================
def spooler_worker():
    global front_buffer_leaderboard, back_buffer_leaderboard
    while True:
        try:
            record = io_input_buffer.get(timeout=0.2)
        except queue.Empty:
            continue

        # Simulasi I/O write pantas (10ms) supaya tidak menyebabkan delay
        time.sleep(0.01)

        r_id = record["runner_id"]
        scan_time = record["timestamp"]
        total_elapsed = scan_time - race_start_time

        if total_elapsed <= RACE_DURATION_SECONDS:
            if r_id not in back_buffer_leaderboard:
                # LOOP 1: Masa dikira dari mula perlumbaan
                split_seconds = total_elapsed
                formatted_split = format_duration(split_seconds)
                back_buffer_leaderboard[r_id] = {
                    "id": r_id,
                    "loops": 1,
                    "last_scan": scan_time,
                    "latest_loop_time": formatted_split,
                    "total_seconds": round(total_elapsed, 2),
                    "total_time_formatted": format_duration(total_elapsed),
                    "loop_history": [
                        {"loop": 1, "split": formatted_split}
                    ]
                }
                telemetry["records_spooled"] += 1
            else:
                # LOOP 2+: Masa dikira dari imbasan loop sebelumnya
                split_seconds = scan_time - back_buffer_leaderboard[r_id]["last_scan"]
                if split_seconds >= DEBOUNCE_SECONDS:
                    new_loop_num = back_buffer_leaderboard[r_id]["loops"] + 1
                    formatted_split = format_duration(split_seconds)

                    back_buffer_leaderboard[r_id]["loops"] = new_loop_num
                    back_buffer_leaderboard[r_id]["last_scan"] = scan_time
                    back_buffer_leaderboard[r_id]["latest_loop_time"] = formatted_split
                    back_buffer_leaderboard[r_id]["total_seconds"] = round(total_elapsed, 2)
                    back_buffer_leaderboard[r_id]["total_time_formatted"] = format_duration(total_elapsed)
                    back_buffer_leaderboard[r_id]["loop_history"].append({
                        "loop": new_loop_num,
                        "split": formatted_split
                    })
                    telemetry["records_spooled"] += 1
                else:
                    telemetry["duplicates_ignored"] += 1

            # Double Buffer Swap ke paparan UI
            with buffer_lock:
                front_buffer_leaderboard = {
                    k: {
                        **v,
                        "loop_history": list(v["loop_history"])
                    } for k, v in back_buffer_leaderboard.items()
                }

        io_input_buffer.task_done()

threading.Thread(target=spooler_worker, daemon=True).start()

# ==============================================================================
# WEB ROUTES & INTERRUPT ENDPOINT
# ==============================================================================
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/scan", methods=["POST"])
def trigger_qr_interrupt():
    data = request.json
    runner_id = data.get("runner_id", "").strip()
    if not runner_id:
        return jsonify({"status": "error", "message": "Invalid QR"}), 400

    telemetry["interrupts_received"] += 1
    try:
        io_input_buffer.put_nowait({"runner_id": runner_id, "timestamp": time.time()})
        return jsonify({"status": "queued", "runner_id": runner_id})
    except queue.Full:
        telemetry["buffer_drops"] += 1
        return jsonify({"status": "dropped", "message": "I/O Buffer Full!"}), 503

@app.route("/api/leaderboard")
def get_leaderboard():
    with buffer_lock:
        ranked = sorted(
            front_buffer_leaderboard.values(),
            key=lambda x: (-x["loops"], x["total_seconds"])
        )
    remaining = max(0, int(RACE_DURATION_SECONDS - (time.time() - race_start_time)))
    return jsonify({
        "leaderboard": ranked,
        "remaining_seconds": remaining,
        "buffer_usage": io_input_buffer.qsize(),
        "buffer_capacity": BUFFER_CAPACITY,
        "telemetry": telemetry
    })

if __name__ == "__main__":
    app.run(debug=True, port=5000)
