# 🏎️ F1 Race Replay Visualizer
A Python-based 2D telemetry visualization engine built with the **Arcade** library and **FastF1**.

### 🏁 Overview
This project transforms raw F1 telemetry data into an interactive 2D replay. It uses **linear interpolation** (via NumPy) to synchronize GPS coordinates for all 20 drivers into a smooth 20 FPS playback.

### ✨ Key Features
* **Live Leaderboard**: Real-time position updates and distance gaps (in meters) to the leader.
* **Interactive Controls**: Pause/Resume, variable speeds, and 30s seeking.
* **Automated Caching**: Efficiently stores session data locally.

### 🛠️ Tech Stack
* **Language**: Python 3.9+
* **Libraries**: Arcade, FastF1, Pandas, NumPy

### ⌨️ Controls
* **[SPACE]**: Pause/Resume
* **[1-4]**: Playback speed (0.5x to 4x)
* **[Arrows]**: Frame seeking
* **[+/-]**: 30s jump
