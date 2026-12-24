<div align="center">
 
# 👁️ ASCII Video Art
### *Your video, redrawn in characters.*
 
**A Python program that turns any video into living text art**
 
</div>
 
---
 
## 💡 What It Does
 
The program reads a video, replaces each small block of the picture with a text character, and plays the result full screen. It opens with scattered characters flying together into the image.
 
---
 
## ⚙️ How It Works
 
```
┌────────────┐   ┌─────────────┐   ┌──────────────┐   ┌────────────┐
│ Read video │ → │ Shrink to a │ → │ Brightness → │ → │ Draw and   │
│ (OpenCV)   │   │ small grid  │   │ character    │   │ animate    │
└────────────┘   └─────────────┘   └──────────────┘   └────────────┘
```
 
### 1. Reading the video
OpenCV reads the frames, sampling at about 30 per second, up to 900 frames (about 30 seconds). This all happens before the window starts playing.
 
### 2. Shrinking to a grid
Each frame is resized so that **one pixel becomes one character**. `COLS` sets how many characters go across.
 
### 3. Picking characters
Contrast is stretched across the whole video, so it does not flicker between frames. Each brightness level then maps to a character:
 
```
dark                        bright
 (space) . - = + * x % # @
```
 
### 4. The opening animation
Every character starts at a random spot and glides to its place in 3 seconds, slowing as it arrives.
 
### 5. Playback
The video then plays and loops, scaled to fit the screen without cropping.
 
---
 
## ✨ Features
 
### 🎨 Colour Mode (`ascii_video2.py`)
- Each character takes its colour from the video, made a little richer and brighter
- Characters near the cursor are pulled towards it and spring back smoothly
 
### ⚪ Single Colour Mode (`ascii_video_mono.py`)
- One warm off-white colour, set by `COLOR`
- No cursor effect, and the mouse pointer is hidden
 
---
 
## 🛠️ Tech Stack
 
| Layer | Technology |
|---|---|
| **Language** | Python 3 |
| **Video processing** | OpenCV |
| **Maths** | NumPy |
| **Display and input** | Pygame |
 
---
 
## 🚀 Getting Started
 
```bash
pip install opencv-python numpy pygame
python ascii_video2.py
```
 
Put your video in the same folder as `eyes.mp4`, or name another file:
 
```bash
python ascii_video2.py myvideo.mp4
```
 
| Key | Action |
|---|---|
| `R` | Replay the opening animation |
| `Esc` | Quit |
 
---
 
## 📁 Project Structure
 
```
EYES/
├── ascii_video2.py        # Colour, with cursor effect
├── ascii_video_mono.py    # Single colour
├── eyes.mp4               # Your input video
└── README.md              # This file
```
 
