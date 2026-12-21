# 🏃‍♂️ UTHM 1-Hour Endurance Loop 2026 — Real-Time OS Timing & Live Leaderboard

![Course](https://img.shields.io/badge/Course-BNF32303_Operating_System-blue)
![Faculty](https://img.shields.io/badge/Faculty-FTK_UTHM-red)
![Release](https://img.shields.io/badge/Release-v1.0.0--showcase-brightgreen)
![Last Commit](https://img.shields.io/github/last-commit/dn250130-droid/OS-POPBL-Group4-TimingLeaderboard)
![Repo Size](https://img.shields.io/github/repo-size/dn250130-droid/OS-POPBL-Group4-TimingLeaderboard)
![Python](https://img.shields.io/badge/Python-3.10%2B-yellow)
![Framework](https://img.shields.io/badge/Framework-Flask-lightgrey)

**Real-Time Race Timing Kernel & Live Leaderboard Engine** yang dibangunkan khas untuk **BNF32303 Operating System (POPBL Showcase)**. Sistem ini memodelkan imbasan kod QR/RFID di garisan penamat sebagai **Hardware I/O Interrupt (IRQ)** dan menyelesaikan masalah kesesakan trafik imbasan serentak menggunakan **Circular RAM Buffer**, **Mutex Synchronization**, **Interrupt Debouncing**, dan **Asynchronous Background Spooler**.

---

## 👥 Ahli Kumpulan (Group 4 — Timing & Live Leaderboard)

| No. | No. Matrik | Nama Penuh |
| :---: | :--- | :--- |
| **1** | `DN250130` | AZIEM HAKIMIE BIN ZU @ ZULKIFLE |
| **2** | `DN250092` | MUHAMMAD HAZIQ BIN AHMAD ZULKAFLI |
| **3** | `CN250404` | MUHAMMAD ADAM FARHAN BIN MOHD TARMIZI |
| **4** | `DN250027` | MUHAMMAD SYAFIQ BIN JA'AFAR |
| **5** | `CN250124` | AMMARUL DANISH BIN ABU BAKAR |

---

## 📌 Latar Belakang & Penyelesaian Masalah

Semasa acara larian *1-Hour Endurance Loop*, puluhan pelari boleh melintasi garisan penamat secara serentak. Jika sistem menulis terus (*synchronous write*) ke pangkalan data setiap kali kod QR diimbas:
* **Masalah:** Berlaku *I/O bottleneck*, *race condition* (data bertembung), imbasan berganda yang tidak disengajakan, serta risiko kehilangan rekod pusingan pelari (*dropped packets*).
* **Penyelesaian OS:** Kami membina `RaceOSKernel` yang memisahkan proses **menangkap imbasan (I/O Interrupt)** daripada proses **mengira pusingan & mengemas kini papan pemuka (Background Spooler)** melalui penimbal RAM bulat (*Circular Buffer*) yang dilindungi kunci *Mutex*.

---

## 🎥 Video Pembentangan & Demo Sistem

> *Tip: Seret & lepas (drag and drop) fail video `.mp4` atau `.mov` terus di bawah setiap tajuk semasa dalam mod Edit di GitHub. GitHub akan menukarnya menjadi pemain video interaktif secara automatik.*

### 1. Video Pembentangan (Presentation / Pitch)
<!-- Seret dan lepas fail video pembentangan anda di baris bawah ini -->


### 2. Demo Langsung & Chaos Test (Live System Demo)
<!-- Seret dan lepas fail video demo sistem & Chaos Test anda di baris bawah ini -->


---

## 🏗️ Block Diagram — Seni Bina Sistem

```mermaid
flowchart TB
    subgraph INPUT ["📱 Lapisan Input (I/O Devices)"]
        M1["Marshal Phone 1\n(QR Camera Scanner)"]
        M2["Marshal Phone 2\n(QR Camera Scanner)"]
        CT["Chaos Test Engine\n(500 Burst IRQs)"]
    end

    subgraph NET ["🌐 Lapisan Rangkaian"]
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

    subgraph OUTPUT ["📊 Lapisan Output (UI Dashboard)"]
        LB["Live Leaderboard\n(Men Open & Women Open)"]
        MON["OS I/O Kernel Monitor\n(Buffer, Dropped, Duplicates)"]
    end

    M1 & M2 --> CF --> IRQ
    CT --> IRQ
    IRQ --> DEB
    DEB -->|Sah| BUF
    BUF --> MTX --> SPL
    STATE -.-> SPL
    SPL --> LB
    SPL --> MON
