# AI Usage & Development Log (BNF32303 Operating System - Group 4)

**Project:** UTHM 1-Hour Endurance Loop 2026 — Real-Time OS Timing & Live Leaderboard  
**Course:** BNF32303 Operating System (Faculty of Engineering Technology, UTHM)  
**Group:** Group 4 (Timing & Live Leaderboard)  
**AI Tool Used:** Google Gemini  

---

## Summary of AI Assistance & Human Verification

| Date | Development Phase | AI Assistance / Prompt Scope | Human Verification & Modification |
| :--- | :--- | :--- | :--- |
| **Nov 2026** | **System Architecture & OS Core Design** | Designing the `RaceOSKernel` state machine (`STANDBY`, `RUNNING`, `PAUSED`, `FINISHED`), circular I/O buffer (`collections.deque`), and mutex synchronization (`threading.Lock`) in `src/app.py`. | Verified thread-safety under concurrent API requests and adjusted buffer capacity (150) and spooler interval (30ms) to prevent race conditions. |
| **Dec 2026** | **Dashboard UI & Race Bib Generator** | Structuring the responsive dual-division leaderboard (`Men Open` & `Women Open`), real-time OS I/O Kernel Monitor, and printable Official Race Bib generator in `src/templates/index.html`. | Customized UTHM/FTK branding, verified split-time calculations, and tested scroll stability during live polling. |
| **Dec 2026** | **Stress Testing & Debounce Logic** | Implementing the 3-second duplicate scan debounce filter and built-in **Demo Mode (300 runners)** & **Chaos Test (2x Burst IRQs)** endpoints (`/chaos_test`). | Executed stress tests locally to confirm zero packet drops (`0 packets dropped`) and accurate duplicate filtering. |
| **Dec 2026** | **Mobile Marshal Integration & Launcher** | Creating the lightweight mobile scanner view (`?mode=marshal`), fallback QR code renderer, and one-click Windows launcher (`START_RACE_SYSTEM.bat`) with Cloudflare HTTP/2 tunnel support. | Tested end-to-end live QR scanning between mobile devices and the central laptop server prior to the showcase. |

---

## Academic Integrity Declaration
All AI-generated code snippets and architectural suggestions were reviewed, tested, debugged, and integrated by Group 4 members. Every team member understands the underlying Operating System algorithms (synchronization, I/O buffering, multithreading, and interrupt handling) implemented in this repository.
