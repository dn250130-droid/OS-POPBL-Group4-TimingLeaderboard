<img width="480" height="363" alt="Screenshot 2026-12-21 204915" src="https://github.com/user-attachments/assets/623c4ded-d410-4131-9710-fb8b06459566" /># 🏃‍♂️ UTHM 1-Hour Endurance Loop 2026 — Real-Time OS Timing & Live Leaderboard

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

---

## 🎥 Presentation & Live Demo Videos

> *Tip: Drag and drop your `.mp4` or `.mov` video files directly beneath each heading while in GitHub's Edit mode. GitHub will automatically convert the upload into an interactive video player.*


https://github.com/user-attachments/assets/eadbcc01-1fce-4714-8c59-f6654143c357


---

## 📸 System Interface & Generated QR Samples

### 1. Public Live Leaderboard & OS I/O Kernel Monitor
> *Memaparkan kedudukan langsung kategori Men Open (MO) & Women Open (WO) bersama statistik Circular Buffer, Mutex, dan Duplicates Ignored.*

<!-- Seret dan lepas scr<img width="892" height="582" alt="Screenshot 2026-12-21 204610" src="https://github.com/user-attachments/assets/8b3c7b74-d205-4ffd-aaa8-264ca0a18977" />
eenshot dashboard utama di baris bawah ini -->


### 2. Mobile Marshal QR Scanner Interface
> *Antara muka ringan (`?mode=marshal`) yang digunakan oleh telefon Marshal di garisan penamat.*

<!-- Seret dan lepas scree<img width="574" height="1169" alt="MARSHAL_INTERFACE" src="https://github.com/user-attachments/assets/b4d03cc4-d04b-412f-a243-85129b7541b5" />
nshot scanner telefon di baris bawah ini -->


### 3. Sample System-Generated Race Bib & QR Code
> *Contoh kod QR bib pelari yang dijana secara automatik oleh sistem untuk diimbas semasa perlumbaan.*

| Men Open (`MO`) Bib / QR | Women Open (`WO`) Bib / QR |
| :---: | :---: |
| <!-- Seret & lepas <img width="487" height="367" alt="Screenshot 2026-12-21 204921" src="https://github.com/user-attachments/assets/1fb178c9-decd-4a90-bf3e-b15b6aa9b6e3" />
<img width="480" height="363" alt="Screenshot 2026-12-21 204915" src="https://github.com/user-attachments/assets/80b25487-baf0-40a4-8e77-efaa024d2b1f" />
gambar QR MO di sini --> | <!-- Seret & lepas gambar QR WO di sini --> |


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
