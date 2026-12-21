# 🏃‍♂️ UTHM 1-Hour Endurance Loop 2026 — Real-Time OS Timing & Live Leaderboard

![Course](https://img.shields.io/badge/Course-BNF32303_Operating_System-blue)
![Faculty](https://img.shields.io/badge/Faculty-FTK_UTHM-red)
![Release](https://img.shields.io/badge/Release-v1.0.0--showcase-brightgreen)
![Last Commit](https://img.shields.io/github/last-commit/dn250130-droid/OS-POPBL-Group4-TimingLeaderboard)
![Repo Size](https://img.shields.io/github/repo-size/dn250130-droid/OS-POPBL-Group4-TimingLeaderboard)
![Python](https://img.shields.io/badge/Python-3.10%2B-yellow)
![Framework](https://img.shields.io/badge/Framework-Flask-lightgrey)

A **Real-Time Race Timing Kernel & Live Leaderboard Engine** built for **BNF32303 Operating System (POPBL Showcase)**. The system models finish-line QR/RFID scans as **Hardware I/O Interrupts (IRQ)** and resolves high-concurrency scan bursts using a **Circular RAM Buffer**, **Mutex Synchronization**, **Interrupt Debouncing**, and an **Asynchronous Background Spooler**.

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

## 📌 Problem Statement & OS Solution

During a *1-Hour Endurance Loop* run, dozens of runners can cross the finish mat simultaneously. Performing direct synchronous writes to storage every time a QR code is scanned leads to serious issues:
* **The Problem:** *I/O bottlenecks*, *race conditions* (conflicting concurrent updates), accidental duplicate scans, and risk of lost lap records (*dropped packets*).
* **The OS Solution:** We engineered `RaceOSKernel` to decouple **capturing the scan (I/O Interrupt)** from **calculating splits and updating the leaderboard (Background Spooler)** using a fixed-capacity RAM **Circular Buffer** protected by a **Mutex Lock**.

## 🌐 Live Demo (Public Web App)
The system is officially deployed and accessible directly via any web browser (Chrome, Safari, etc.):
* **Live Leaderboard & OS Monitor:** [https://uthm-endurance-running.onrender.com](https://uthm-endurance-running.onrender.com)
* **Mobile Marshal QR Scanner:** [https://uthm-endurance-running.onrender.com/?mode=marshal](https://uthm-endurance-running.onrender.com/?mode=marshal)

> *Note: Hosted on Render's free tier (`$0/month`). If the app has been inactive for a while, please allow ~30–50 seconds for the server to wake up on the first load.*

## 📖 Project Briefing & Overview

### What Is This System?
**UTHM 1-Hour Endurance Loop 2026 — Real-Time OS Timing & Live Leaderboard** is a lightweight, web-based race timing engine built to simulate core **Operating System (OS) I/O and concurrency mechanisms** in a real-world sporting event. Instead of acting as a standard database app, it runs a custom Python-based timing kernel (`RaceOSKernel`) that safely handles simultaneous QR code scans from multiple mobile devices at the finish line while updating live standings in real time.

### System Objectives & Targets
* **Eliminate I/O Bottlenecks:** Ensure finish-line marshal devices receive an instant response (`HTTP 200 OK`) when scanning runner bibs, even during heavy peak traffic.
* **Zero Data Loss (`0` Dropped Packets):** Absorb sudden scan bursts using a fixed-capacity RAM **Circular Buffer** (`collections.deque(maxlen=150)`) so no runner's lap is lost.
* **Prevent Race Conditions:** Guarantee accurate lap counts and split times across concurrent threads using **Mutex Synchronization** (`threading.Lock()`).
* **Filter Accidental Double-Scans:** Automatically catch and discard repeated scans of the same bib within a **3.0-second debounce window**.
* **Real-Time Transparency:** Provide instant, flicker-free leaderboard updates for **Men Open (`MO`)** and **Women Open (`WO`)** divisions alongside a live **OS I/O Kernel Monitor**.

### Who Is It For? (Target Users)
| User Role | How They Use the System |
| :--- | :--- |
| **Race Marshals** | Scan runner QR bibs (`MO-R01`, `WO-R01`, etc.) at the checkpoint using their phones (`/?mode=marshal`). |
| **Event Organizers / Admins** | Control the race lifecycle (`STANDBY` → `RUNNING` → `PAUSED` → `FINISHED`), generate printable race bibs, and trigger stress tests (`/chaos_test`). |
| **Runners & Spectators** | View live lap counts, rankings, and division standings on the public dashboard (`/`). |
| **Lecturers & Evaluators** | Observe real-time OS metrics (buffer usage, mutex locks, dropped packets, and ignored duplicates) during live operation or under a 500-IRQ burst test. |

### 💡 Plain-Language Analogy (Highway Toll Booth)
To explain how the OS kernel works without technical jargon, imagine the finish line as a **highway toll booth**:
* **QR Scan (Hardware Interrupt / IRQ):** A car arriving at the toll plaza.
* **Circular I/O Buffer (`deque`):** A dedicated holding lane so cars never get blocked outside during rush hour.
* **Mutex Lock (`threading.Lock`):** The toll barrier ensuring only **one car** updates the counter at a time (no collisions or miscounts).
* **Debounce Filter (`3.0s`):** Prevents the toll sensor from accidentally charging the exact same car twice.
* **Background Spooler:** The back-office clerk smoothly tallying receipts into the live scoreboard while the toll lanes keep moving.



## 🧭 How to Use the System (User Guide)

You can operate the full race simulation directly through the **live web app** on any browser (Chrome, Safari, etc.) without installing anything:

### 1. Access the Web Application
* **Admin Dashboard & Live Leaderboard:** Open [https://uthm-endurance-running.onrender.com](https://uthm-endurance-running.onrender.com) on a laptop or projector screen.
* **Mobile Marshal QR Scanner:** Open [https://uthm-endurance-running.onrender.com/?mode=marshal](https://uthm-endurance-running.onrender.com/?mode=marshal) on a smartphone. *(Tip: On mobile, tap **Add to Home Screen** in Safari/Chrome to use it like a native app.)*

> *Note: Hosted on Render's free tier (`$0/month`). If the app has been inactive, allow ~30–50 seconds for the server to wake up on the first visit.*

### 2. Initialize Race Data (Admin / Organizer)
1. Click **Demo Mode** (or call `/demo_mode`) to instantly populate simulated runners across **Men Open (`MO`)** and **Women Open (`WO`)** divisions.
2. Open the **Race Bib Generator** to view or print sample runner QR codes (e.g., `MO-R01`, `WO-R01`).

### 3. Control the Race Lifecycle
Use the dashboard controls to transition the `RaceOSKernel` state:
* **`STANDBY` → `RUNNING`:** Click **Start / Flag-Off** to begin accepting QR scans.
* **`RUNNING` → `PAUSED`:** Temporarily halt scan intake if needed.
* **`RUNNING` → `FINISHED`:** Stop the race and lock final standings.
* **`FINISHED` → `STANDBY`:** Click **System Reset** to clear data for a fresh demo.

### 4. Scan Runner QR Bibs (Marshal Phone)
1. On a smartphone, open the Marshal Scanner URL (`https://uthm-endurance-running.onrender.com/?mode=marshal`).
2. Allow camera access and point the scanner at any runner QR bib (`MO-R01`, `WO-R01`, etc.).
3. Scans within **3.0 seconds** for the same bib are automatically filtered as **Duplicates Ignored** on the OS monitor.

### 5. Run the Chaos Test (Stress-Testing & Viva Audit)
1. While the race state is **`RUNNING`**, click the **Chaos Test** button (or call `POST /chaos_test`).
2. Observe the **OS I/O Kernel Monitor** live as **500 simultaneous burst IRQs** enter the queue:
   * **Circular Buffer** absorbs peak traffic cleanly.
   * **Dropped Packets** remain at **`0`**.
   * **Duplicates Ignored** accurately counts the filtered repeat scans (`250`).

### 6. Optional: Run Locally
If you prefer to run the system offline on your own machine:
* **Windows (One-Click):** Double-click `START_RACE_SYSTEM.bat` to launch the local Flask server (`http://127.0.0.1:5000`).
* **Manual (Terminal):** Run `pip install -r requirements.txt` followed by `python src/app.py`, then open `http://127.0.0.1:5000` in your browser.
  
## 🎥 Presentation & Live Demo Videos

### 1. Presentation / Pitch Video

https://github.com/user-attachments/assets/83fd81d0-08af-456d-a0b0-1cab2e4b8c78



### 2. Live System Demo & Chaos Test

https://github.com/user-attachments/assets/8b0eb3f3-49e8-4df5-8558-eede77782e35



---

## 📸 System Interface & Generated QR Samples

### 1. Public Live Leaderboard & OS I/O Kernel Monitor
> *Displays live Men Open (`MO`) and Women Open (`WO`) standings alongside real-time Circular Buffer, Mutex, and Duplicates Ignored metrics.*

<img width="932" height="897" alt="Screenshot 2026-12-21 205925" src="https://github.com/user-attachments/assets/25a6597b-58a1-4cfd-a58e-de820adeb44f" />


### 2. Mobile Marshal QR Scanner Interface
> *Lightweight mobile interface (`?mode=marshal`) used by marshals at the finish line.*

<img width="574" height="1169" alt="MARSHAL_INTERFACE" src="https://github.com/user-attachments/assets/2940d04d-39a0-48fe-9ff8-86415221000f" />


### 3. Sample System-Generated Race Bib & QR Code
> *Official runner bibs and QR codes automatically generated by the system for finish-line scanning.*

| Men Open (`MO-R01`) Bib / QR | Women Open (`WO-R01`) Bib / QR |
| :---: | :---: |
| <img width="480" height="363" alt="Screenshot 2026-12-21 204915" src="https://github.com/user-attachments/assets/4d2276bc-e149-4e4d-91e6-00b035a5f8d4" /> | <img width="487" height="367" alt="Screenshot 2026-12-21 204921" src="https://github.com/user-attachments/assets/7422d496-c50a-4468-806c-173c6e386ec2" />|
---

## 🏗️ Block Diagram — System Architecture

```mermaid
flowchart TB
    subgraph INPUT ["📱 Input Layer (I/O Devices)"]
        M1["Marshal Phone 1\n(QR Camera Scanner)"]
        M2["Marshal Phone 2\n(QR Camera Scanner)"]
        CT["Chaos Test Engine\n(500 Burst IRQs)"]
    end

    subgraph NET ["🌐 Network Layer"]
        CF["Cloudflare HTTP/2 Tunnel\n(HTTPS Mobile Access)"]
    end

    subgraph KERNEL ["⚙️ RaceOSKernel (src/app.py)"]
        IRQ["Non-Blocking /scan Handler\n(Interrupt Request)"]
        DEB["Debounce Filter\n(3.0s Cooldown)"]
        BUF["Circular I/O Buffer\ncollections.deque(maxlen=150)"]
        MTX["Mutex Lock\nthreading.Lock()"]
        SPL["Background Spooler Thread\n(30ms Drain Interval)"]
        STATE["4-State Machine\nSTANDBY | RUNNING | PAUSED | FINISHED"]
    end

    subgraph OUTPUT ["📊 Output Layer (UI Dashboard)"]
        LB["Live Leaderboard\n(Men Open & Women Open)"]
        MON["OS I/O Kernel Monitor\n(Buffer, Dropped, Duplicates)"]
    end

    M1 & M2 --> CF --> IRQ
    CT --> IRQ
    IRQ --> DEB
    DEB -->|Valid| BUF
    BUF --> MTX --> SPL
    STATE -.-> SPL
    SPL --> LB
    SPL --> MON
