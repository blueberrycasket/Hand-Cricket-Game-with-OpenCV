# Hand Cricket Game with OpenCV

A fun hand cricket game that uses computer vision to detect hand gestures through your webcam. Play against the computer by showing different numbers of fingers.

## Requirements

- Python 3.6 to 3.11 (MediaPipe is not compatible with Python 3.12+)
- OpenCV
- MediaPipe
- NumPy

## Installation

1. Make sure you have Python 3.11 or earlier installed (MediaPipe doesn't support Python 3.12+)

2. Install the required packages:

```bash
pip install opencv-python mediapipe numpy
```

3. Download the images (optional):

```bash
python download_images.py
```

4. Run the game:

```bash
# For basic version
python hand_cricket_game.py

# For advanced version with better UI
python hand_cricket_advanced.py
```

### For Windows Users

For an easier setup, you can use one of the following batch files:

1. **install_requirements.bat** - Installs all required packages using Python 3.11
   - This will use Python from "C:\Program Files\Python311\"
   - Run this first if you have Python 3.11 installed

2. **run_game.bat** - Runs the game using Python 3.11
   - Automatically checks for and installs required packages
   - Downloads images if needed
   - Lets you choose which version of the game to run

## Game Versions

### Basic Version (hand_cricket_game.py)
- Simple UI
- Basic hand gesture detection
- Core game mechanics

### Advanced Version (hand_cricket_advanced.py)
- Enhanced UI with scoreboard and round history
- Improved hand gesture detection
- Visual effects and game state indicators
- Support for cricket bat and ball images

## Adding Images (Optional for Advanced Version)

For the advanced version, you can add cricket bat and ball images for better visuals:

1. Run `python download_images.py` to download placeholder images
2. Or manually create an `images` directory and add:
   - `cricket_bat.png`
   - `cricket_ball.png`

The program will automatically detect and use these images if available.

## How to Play

1. Make sure your webcam is connected and working.
2. Run the game and position your hand in front of the webcam.
3. Show 1-5 fingers to indicate your number (or make a fist for 6).
4. Wait for the computer to make its choice.

### Game Rules

- **Batting**: When you're batting, you score runs equal to the number of fingers you show, unless the computer shows the same number (which means you're out).
- **Bowling**: When you're bowling (after getting out), you try to get the computer out by matching its number. The computer scores runs equal to its choice if you don't match it.
- **Winning**: The player with the highest score at the end wins.

### Controls

- Press 'Q' to quit the game
- Press 'R' to restart after the game ends

## Tips

- Hold your hand clearly in front of the camera
- Keep a plain background for better hand detection
- Allow 2 seconds between each gesture
- A closed fist counts as 6 in the game

## Troubleshooting

- If you get an error about MediaPipe not being found, make sure you're using Python 3.11 or earlier
- MediaPipe is not compatible with Python 3.12 or 3.13

Enjoy playing! 