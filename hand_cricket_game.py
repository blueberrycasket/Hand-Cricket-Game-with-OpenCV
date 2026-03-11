import cv2
import mediapipe as mp
import numpy as np
import random
import time

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_drawing = mp.solutions.drawing_utils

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

# Function to count fingers
def count_fingers(hand_landmarks):
    # Count fingers (thumb, index, middle, ring, pinky)
    finger_tips = [4, 8, 12, 16, 20]  # landmark indices for fingertips
    finger_count = 0
    
    # Check if thumb is up
    if hand_landmarks.landmark[finger_tips[0]].x < hand_landmarks.landmark[finger_tips[0] - 1].x:
        finger_count += 1
    
    # Check other fingers
    for tip_idx in range(1, 5):
        if hand_landmarks.landmark[finger_tips[tip_idx]].y < hand_landmarks.landmark[finger_tips[tip_idx] - 2].y:
            finger_count += 1
    
    return finger_count

# Function to display text on the frame
def display_text(frame, text, position, font_scale=0.8, color=(255, 255, 255), thickness=2):
    cv2.putText(frame, text, position, cv2.FONT_HERSHEY_SIMPLEX, font_scale, color, thickness)

# Initialize webcam
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Error: Could not open webcam.")
    exit()

# Set frame dimensions
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

while cap.isOpened() and not game_over:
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
    
    # Draw hand landmarks
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(
                frame, 
                hand_landmarks, 
                mp_hands.HAND_CONNECTIONS,
                mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=4),
                mp_drawing.DrawingSpec(color=(0, 0, 255), thickness=2)
            )
            
            # Count fingers
            finger_count = count_fingers(hand_landmarks)
            
            # Update current gesture if it has changed and enough time has passed
            current_time = time.time()
            if (current_gesture != finger_count and 
                current_time - last_gesture_time > waiting_time):
                current_gesture = finger_count
                last_gesture_time = current_time
                
                # Adjust finger count to be between 1-6 (cricket rules)
                if current_gesture == 0:
                    current_gesture = 6  # Map closed fist (0) to 6
                elif current_gesture > 6:
                    current_gesture = 6  # Cap at 6
                
                # Computer makes a choice (1-6)
                computer_choice = random.randint(1, 6)
                
                # Game logic
                if user_batting:
                    if current_gesture == computer_choice:
                        display_result = f"OUT! Your score: {user_score}"
                        user_batting = False
                    else:
                        user_score += current_gesture
                        display_result = f"You: {current_gesture}, Computer: {computer_choice}, Score: {user_score}"
                else:  # Computer batting
                    if current_gesture == computer_choice:
                        display_result = f"OUT! Computer score: {computer_score}"
                        game_over = True
                    else:
                        computer_score += computer_choice
                        display_result = f"You: {current_gesture}, Computer: {computer_choice}, Computer Score: {computer_score}"
                        
                        # Check if computer wins
                        if computer_score > user_score:
                            display_result = f"Game Over! Computer wins with {computer_score} runs."
                            game_over = True
    
    # Display game information
    display_text(frame, f"Your gesture: {current_gesture if current_gesture is not None else 'None'}", (50, 50))
    display_text(frame, f"Computer choice: {computer_choice}", (50, 90))
    display_text(frame, f"{'Batting' if user_batting else 'Bowling'}: {'You' if user_batting else 'Computer'}", (50, 130))
    display_text(frame, display_result, (50, 170), font_scale=1, color=(0, 255, 255))
    
    # Instructions
    display_text(frame, "Show 1-5 fingers (or fist for 6)", (50, 650), color=(0, 255, 0))
    display_text(frame, f"Wait {max(0, int(waiting_time - (time.time() - last_gesture_time)))}s for next turn", (50, 690), color=(0, 255, 0))
    
    # Final result
    if game_over:
        if user_score > computer_score:
            result_text = f"You win by {user_score - computer_score} runs!"
        elif computer_score > user_score:
            result_text = f"Computer wins by {computer_score - user_score} runs!"
        else:
            result_text = "It's a tie!"
        display_text(frame, result_text, (400, 400), font_scale=1.5, color=(0, 255, 255), thickness=3)
        display_text(frame, "Press 'Q' to quit, 'R' to restart", (400, 450), color=(0, 255, 255))
    
    # Display the frame
    cv2.imshow('Hand Cricket Game', frame)
    
    # Check for key press
    key = cv2.waitKey(1)
    if key == ord('q') or key == ord('Q'):
        break
    elif (key == ord('r') or key == ord('R')) and game_over:
        # Reset game
        user_score = 0
        computer_score = 0
        user_batting = True
        game_over = False
        current_gesture = None
        display_result = ""
        computer_choice = 0

# Release resources
cap.release()
cv2.destroyAllWindows() 