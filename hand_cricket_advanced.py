import cv2
import mediapipe as mp
import numpy as np
import random
import time
import os

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles

# Game variables
user_score = 0
computer_score = 0
user_batting = True
game_over = False
waiting_time = 2  # seconds to wait between rounds
last_gesture_time = 0
current_gesture = None
display_result = ""
computer_choice = 0
round_history = []  # To store history of rounds
max_history = 5  # Maximum number of rounds to display in history
game_state = "WAITING"  # WAITING, PLAYING, RESULT

# Load and resize cricket bat and ball images if they exist
try:
    # Check if images directory exists, if not create it
    if not os.path.exists('images'):
        os.makedirs('images')
        print("Created 'images' directory. Please add cricket_bat.png and cricket_ball.png to this directory.")
    
    bat_img = cv2.imread('images/cricket_bat.png', cv2.IMREAD_UNCHANGED)
    ball_img = cv2.imread('images/cricket_ball.png', cv2.IMREAD_UNCHANGED)
    
    if bat_img is not None:
        bat_img = cv2.resize(bat_img, (100, 100))
    if ball_img is not None:
        ball_img = cv2.resize(ball_img, (50, 50))
except Exception as e:
    print(f"Warning: Could not load images: {e}")
    bat_img = None
    ball_img = None

# Function to overlay an image with transparency
def overlay_transparent(background, overlay, x, y):
    if overlay is None:
        return background
    
    background_width = background.shape[1]
    background_height = background.shape[0]
    
    if x >= background_width or y >= background_height:
        return background
    
    h, w = overlay.shape[0], overlay.shape[1]
    
    if x + w > background_width:
        w = background_width - x
        overlay = overlay[:, :w]
    
    if y + h > background_height:
        h = background_height - y
        overlay = overlay[:h]
    
    if overlay.shape[2] < 4:
        overlay = cv2.cvtColor(overlay, cv2.COLOR_BGR2BGRA)
    
    alpha_mask = overlay[:, :, 3] / 255.0
    alpha_mask = np.dstack((alpha_mask, alpha_mask, alpha_mask))
    
    # Extract RGB channels from overlay image
    overlay_colors = overlay[:, :, :3]
    
    # Extract region from background
    background_section = background[y:y+h, x:x+w]
    
    # Blend overlay with background
    background[y:y+h, x:x+w] = (overlay_colors * alpha_mask + 
                               background_section * (1 - alpha_mask))
    
    return background

# Function to count fingers with improved accuracy
def count_fingers(hand_landmarks):
    # Landmark indices
    finger_tips = [4, 8, 12, 16, 20]  # thumb, index, middle, ring, pinky tips
    finger_bases = [2, 5, 9, 13, 17]  # thumb base, and bases of other fingers
    
    # Get coordinates
    coordinates = []
    for landmark in hand_landmarks.landmark:
        coordinates.append((landmark.x, landmark.y, landmark.z))
    
    # Count extended fingers
    finger_count = 0
    
    # Special case for thumb
    thumb_tip = coordinates[finger_tips[0]]
    thumb_mcp = coordinates[finger_bases[0]]
    thumb_ip = coordinates[3]  # IP joint of thumb
    
    # Check if thumb is extended by comparing the x-coordinate
    if thumb_tip[0] < thumb_ip[0]:  # For right hand
        finger_count += 1
    
    # For other fingers, check if the tip is higher than the PIP joint
    for i in range(1, 5):
        tip = coordinates[finger_tips[i]]
        pip = coordinates[finger_tips[i] - 2]  # PIP joint
        
        # If finger tip is higher than PIP joint, finger is extended
        if tip[1] < pip[1]:
            finger_count += 1
    
    return finger_count

# Function to display text with background
def display_text(frame, text, position, font_scale=0.8, color=(255, 255, 255), 
                thickness=2, bg_color=(0, 0, 0, 0.5)):
    # Get text size
    (text_width, text_height), _ = cv2.getTextSize(
        text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)
    
    # Create background rectangle
    cv2.rectangle(
        frame, 
        (position[0] - 5, position[1] - text_height - 5), 
        (position[0] + text_width + 5, position[1] + 5), 
        (0, 0, 0), 
        -1
    )
    
    # Add text
    cv2.putText(
        frame, text, position, cv2.FONT_HERSHEY_SIMPLEX, 
        font_scale, color, thickness
    )

# Function to create a scoreboard
def create_scoreboard(frame, user_score, computer_score, user_batting):
    # Draw scoreboard background
    cv2.rectangle(frame, (10, 10), (300, 200), (50, 50, 50), -1)
    cv2.rectangle(frame, (10, 10), (300, 200), (255, 255, 255), 2)
    
    # Draw scoreboard title
    cv2.putText(frame, "SCOREBOARD", (80, 40), cv2.FONT_HERSHEY_SIMPLEX, 
                0.8, (255, 255, 255), 2)
    
    # Draw divider line
    cv2.line(frame, (10, 50), (300, 50), (255, 255, 255), 1)
    
    # Draw scores
    cv2.putText(frame, f"You: {user_score}", (30, 80), cv2.FONT_HERSHEY_SIMPLEX, 
                0.7, (255, 255, 255), 2)
    cv2.putText(frame, f"Computer: {computer_score}", (30, 110), cv2.FONT_HERSHEY_SIMPLEX, 
                0.7, (255, 255, 255), 2)
    
    # Show who's batting
    batting_text = "Batting: You" if user_batting else "Batting: Computer"
    cv2.putText(frame, batting_text, (30, 140), cv2.FONT_HERSHEY_SIMPLEX, 
                0.7, (0, 255, 255), 2)
    
    # Show current state
    cv2.putText(frame, f"State: {game_state}", (30, 170), cv2.FONT_HERSHEY_SIMPLEX, 
                0.7, (0, 255, 0), 2)

# Function to display round history
def display_history(frame, history):
    # Draw history background
    cv2.rectangle(frame, (frame.shape[1] - 310, 10), (frame.shape[1] - 10, 30 + 30 * len(history)), 
                 (50, 50, 50), -1)
    cv2.rectangle(frame, (frame.shape[1] - 310, 10), (frame.shape[1] - 10, 30 + 30 * len(history)), 
                 (255, 255, 255), 2)
    
    # Draw history title
    cv2.putText(frame, "ROUND HISTORY", (frame.shape[1] - 280, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    # Draw history entries
    for i, entry in enumerate(history):
        y_pos = 60 + i * 30
        cv2.putText(frame, entry, (frame.shape[1] - 300, y_pos), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

# Initialize webcam
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Error: Could not open webcam.")
    exit()

# Set frame dimensions
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# Create a window
cv2.namedWindow('Hand Cricket Game', cv2.WINDOW_NORMAL)

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        print("Error: Could not read frame.")
        break
    
    # Flip the frame horizontally for a more intuitive mirror view
    frame = cv2.flip(frame, 1)
    
    # Convert the BGR image to RGB
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # Process the frame with MediaPipe Hands
    results = hands.process(rgb_frame)
    
    # Create a clean frame for display
    display_frame = frame.copy()
    
    # Draw hand landmarks
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(
                display_frame, 
                hand_landmarks, 
                mp_hands.HAND_CONNECTIONS,
                mp_drawing_styles.get_default_hand_landmarks_style(),
                mp_drawing_styles.get_default_hand_connections_style()
            )
            
            # Count fingers
            finger_count = count_fingers(hand_landmarks)
            
            # Update current gesture if it has changed and enough time has passed
            current_time = time.time()
            if (current_gesture != finger_count and 
                current_time - last_gesture_time > waiting_time and
                not game_over):
                
                current_gesture = finger_count
                last_gesture_time = current_time
                
                # Adjust finger count to be between 1-6 (cricket rules)
                if current_gesture == 0:
                    current_gesture = 6  # Map closed fist (0) to 6
                elif current_gesture > 6:
                    current_gesture = 6  # Cap at 6
                
                # Computer makes a choice (1-6)
                computer_choice = random.randint(1, 6)
                
                # Game state is now PLAYING
                game_state = "PLAYING"
                
                # Game logic
                if user_batting:
                    if current_gesture == computer_choice:
                        display_result = f"OUT! Your score: {user_score}"
                        round_history.insert(0, f"OUT! You: {current_gesture}, Comp: {computer_choice}")
                        user_batting = False
                        game_state = "RESULT"
                    else:
                        user_score += current_gesture
                        display_result = f"You: {current_gesture}, Computer: {computer_choice}, Score: {user_score}"
                        round_history.insert(0, f"You: {current_gesture}, Comp: {computer_choice}, +{current_gesture} runs")
                else:  # Computer batting
                    if current_gesture == computer_choice:
                        display_result = f"OUT! Computer score: {computer_score}"
                        round_history.insert(0, f"OUT! You: {current_gesture}, Comp: {computer_choice}")
                        game_over = True
                        game_state = "RESULT"
                    else:
                        computer_score += computer_choice
                        display_result = f"You: {current_gesture}, Computer: {computer_choice}, Computer Score: {computer_score}"
                        round_history.insert(0, f"You: {current_gesture}, Comp: {computer_choice}, +{computer_choice} runs")
                        
                        # Check if computer wins
                        if computer_score > user_score:
                            display_result = f"Game Over! Computer wins with {computer_score} runs."
                            game_over = True
                            game_state = "RESULT"
                
                # Keep history limited to max_history entries
                if len(round_history) > max_history:
                    round_history = round_history[:max_history]
    
    # Create a semi-transparent overlay for the background
    overlay = display_frame.copy()
    cv2.rectangle(overlay, (0, 0), (display_frame.shape[1], display_frame.shape[0]), 
                 (20, 20, 20), -1)
    cv2.addWeighted(overlay, 0.2, display_frame, 0.8, 0, display_frame)
    
    # Display scoreboard
    create_scoreboard(display_frame, user_score, computer_score, user_batting)
    
    # Display round history
    display_history(display_frame, round_history)
    
    # Display game information
    display_text(display_frame, f"Your gesture: {current_gesture if current_gesture is not None else 'None'}", 
                (400, 50), font_scale=1)
    display_text(display_frame, f"Computer choice: {computer_choice}", 
                (400, 90), font_scale=1)
    display_text(display_frame, display_result, 
                (400, 130), font_scale=1, color=(0, 255, 255))
    
    # Display cricket bat/ball icons if available
    if user_batting and bat_img is not None:
        display_frame = overlay_transparent(display_frame, bat_img, 330, 40)
    elif not user_batting and ball_img is not None:
        display_frame = overlay_transparent(display_frame, ball_img, 330, 40)
    
    # Instructions
    display_text(display_frame, "Show 1-5 fingers (or fist for 6)", 
                (400, display_frame.shape[0] - 70), color=(0, 255, 0))
    display_text(display_frame, f"Wait {max(0, int(waiting_time - (time.time() - last_gesture_time)))}s for next turn", 
                (400, display_frame.shape[0] - 30), color=(0, 255, 0))
    
    # Final result
    if game_over:
        # Create semi-transparent overlay for result
        result_overlay = display_frame.copy()
        cv2.rectangle(result_overlay, (0, 0), (display_frame.shape[1], display_frame.shape[0]), 
                     (0, 0, 0), -1)
        cv2.addWeighted(result_overlay, 0.7, display_frame, 0.3, 0, display_frame)
        
        # Display final result
        if user_score > computer_score:
            result_text = f"You win by {user_score - computer_score} runs!"
            result_color = (0, 255, 0)
        elif computer_score > user_score:
            result_text = f"Computer wins by {computer_score - user_score} runs!"
            result_color = (0, 0, 255)
        else:
            result_text = "It's a tie!"
            result_color = (255, 255, 0)
        
        # Display centered result text
        text_size, _ = cv2.getTextSize(result_text, cv2.FONT_HERSHEY_SIMPLEX, 1.5, 3)
        text_x = (display_frame.shape[1] - text_size[0]) // 2
        text_y = (display_frame.shape[0] + text_size[1]) // 2
        
        cv2.putText(display_frame, result_text, (text_x, text_y), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1.5, result_color, 3)
        cv2.putText(display_frame, "Press 'Q' to quit, 'R' to restart", 
                   (text_x - 50, text_y + 50), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.8, (255, 255, 255), 2)
    
    # Display the frame
    cv2.imshow('Hand Cricket Game', display_frame)
    
    # Check for key press
    key = cv2.waitKey(1)
    if key == ord('q') or key == ord('Q'):
        break
    elif (key == ord('r') or key == ord('R')):
        # Reset game
        user_score = 0
        computer_score = 0
        user_batting = True
        game_over = False
        current_gesture = None
        display_result = ""
        computer_choice = 0
        round_history = []
        game_state = "WAITING"

# Release resources
cap.release()
cv2.destroyAllWindows() 