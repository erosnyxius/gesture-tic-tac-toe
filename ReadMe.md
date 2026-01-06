# Gesture-Controlled Tic Tac Toe
An interactive, touchless Tic-Tac-Toe game powered by Computer Vision. This project uses **MediaPipe** for high-fidelity hand tracking and **OpenCV** for real-time graphics rendering.

## Features
- **Touchless Gameplay:** Navigate the grid using your hand's index finger as the cursor.
- **Dynamic Gesture Recognition:** 
    - **Peace Sign (✌️):** Triggers Player 1 (X) moves.
    - **OK Sign (👌):** Triggers Player 2 (O) moves.
- **Timed Selection:** A 1-second "hover-hold" mechanism prevents accidental moves.
- **Smart UI:** Includes a progress-bar reset button and automatic win-line detection.

## Tech Stack
- **Python 3.11 or Above**
- **OpenCV:** Video processing and UI drawing.
- **MediaPipe:** Hand landmark detection.
- **NumPy:** Mathematical calculations for gesture distances.

## Getting Started

### Installation

1. **Clone the repository:**
   
```bash
git clone https://github.com/erosnyxius/gesture-tic-tac-toe.git
```

```bash
cd gesture-tic-tac-toe
```

Update pip For Windows
```bash
python.exe -m pip install --upgrade pip 
```

Update pip For Linux
```bash
python -m pip install --upgrade pip
```

2. **Install dependencies:**

```bash
pip install -r requirements.txt
```

3. **Run the application:**

```bash
python play.py
```



## How to Play

### 1. The Gestures

* **Move:** Point your index finger at the screen to move the cursor.
* **X Move:** Form a "Peace Sign" (Index and Middle fingers up).
* **O Move:** Form an "OK Sign" (Touch Thumb and Index finger).

### 2. The Mechanics

* **Place Marker:** Hold the required gesture over a cell for **1 second**. A blue circle will fill up to confirm the move.
* **New Game:** Hover your finger over the **"NEW GAME"** button at the top for **2 seconds** to reset the board.
* **Exit:** Press the `q` key to close the application.