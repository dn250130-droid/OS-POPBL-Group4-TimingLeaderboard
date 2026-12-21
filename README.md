# 🏃‍♂️ UTHM 1-Hour Endurance Loop 2026 — Real-Time OS Timing & Live Leaderboard

![Course](https://img.shields.io/badge/Course-BNF32303_Operating_System-blue)
![Faculty](https://img.shields.io/badge/Faculty-FTK_UTHM-red)
![Release](https://img.shields.io/badge/Release-v1.0.0--showcase-brightgreen)
![Last Commit](https://img.shields.io/github/last-commit/dn250130-droid/OS-POPBL-Group4-TimingLeaderboard)
![Repo Size](https://img.shields.io/github/repo-size/dn250130-droid/OS-POPBL-Group4-TimingLeaderboard)

A real-time race timing kernel and live leaderboard engine built for **BNF32303 Operating System (POPBL Showcase)**. The system models finish-line QR/RFID checkpoints as hardware I/O interrupt sources, resolving high-concurrency scan bursts using circular RAM buffering, mutex synchronization, and asynchronous spooling.

---

## 👥 Team Members (Group 4 — Timing & Live Leaderboard)

| No. | Matric No. | Full Name |
| :---: | :--- | :--- |
| **1** | `DN250130` | AZIEM HAKIMIE BIN ZU @ ZULKIFLE |
| **2** | `DN250092` | MUHAMMAD HAZIQ BIN AHMAD ZULKAFLI |
| **3** | `CN250404` | MUHAMMAD ADAM FARHAN BIN MOHD TARMIZI |
| **4** | `DN250027` | MUHAMMAD SYAFIQ BIN JA'AFAR |
| **5** | `CN250124` | AMMARUL DANISH BIN ABU BAKAR |

---

## ⚡ Interactive OS Kernel Flow

```mermaid
flowchart LR
    A[📱 Marshal QR Scan / IRQ] --> B{Debounce Filter\n3.0s Cooldown}
    B -->|Duplicate < 3s| C[🗑️ Dropped / Ignored]
    B -->|Valid Scan| D[🔄 Circular I/O Buffer\nmaxlen=150]
    D --> E[🔒 Mutex Lock\nthreading.Lock]
    E --> F[⚙️ Background Spooler\n30ms Interval]
    F --> G[📊 Live Leaderboard\nMO / WO Standings]
    ---

## 🔄 System Flow & Kernel State Machine

The `RaceOSKernel` operates using a strict **4-state lifecycle** to prevent invalid lap recordings when the race is not active:

```mermaid
stateDiagram-v2
    [*] --> STANDBY
    STANDBY --> RUNNING : 🚩 Start / Flag-Off
    RUNNING --> PAUSED : ⏸️ Pause Race
    PAUSED --> RUNNING : ▶️ Resume Race
    RUNNING --> FINISHED : 🏁 End Race / Stop
    FINISHED --> STANDBY : 🔄 System Reset
