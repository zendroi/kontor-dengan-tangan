import cv2
import mediapipe as mp
import time
import pyautogui
import math

def main():
    # Initialize MediaPipe Hands
    mp_hands = mp.solutions.hands
    mp_drawing = mp.solutions.drawing_utils
    
    # Configure Hands model
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1, 
        min_detection_confidence=0.7, 
        min_tracking_confidence=0.5
    )

    # Open webcam
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    print("Hand gesture control started. Press 'q' to exit.")

    p_time = 0
    c_time = 0
    
    # Variables for Zoom Cooldown
    last_zoom_time = 0
    zoom_cooldown = 0.5 # Seconds

    while True:
        success, img = cap.read()
        if not success:
            print("Error: Failed to capture image.")
            break

        # Flip the image horizontally for selfie-view
        img = cv2.flip(img, 1)
        
        # Convert BGR to RGB
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        # Process image
        results = hands.process(img_rgb)
        
        h, w, c = img.shape

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                mp_drawing.draw_landmarks(
                    img, 
                    hand_landmarks, 
                    mp_hands.HAND_CONNECTIONS
                )
                
                # Get Landmarks
                index_tip = hand_landmarks.landmark[8]
                thumb_tip = hand_landmarks.landmark[4]
                
                # Coordinates
                ix, iy = int(index_tip.x * w), int(index_tip.y * h)
                tx, ty = int(thumb_tip.x * w), int(thumb_tip.y * h)
                
                # ---------------------------
                # 1. SCROLLING (Vertical & Horizontal)
                # ---------------------------
                
                scroll_active = False
                
                # Vertical Scroll (Up/Down) based on Index Tip Y
                if index_tip.y < 0.2:
                    cv2.putText(img, "Scroll UP", (10, 150), cv2.FONT_HERSHEY_PLAIN, 3, (0, 255, 0), 3)
                    pyautogui.scroll(300)
                    scroll_active = True
                
                elif index_tip.y > 0.8:
                    cv2.putText(img, "Scroll DOWN", (10, 150), cv2.FONT_HERSHEY_PLAIN, 3, (0, 0, 255), 3)
                    pyautogui.scroll(-300)
                    scroll_active = True
                
                # Horizontal Scroll (Left/Right) based on Index Tip X
                # Using key presses 'left'/'right' is often more reliable for web sliders/galleries than hscroll
                if index_tip.x < 0.2:
                    cv2.putText(img, "Scroll LEFT", (10, 200), cv2.FONT_HERSHEY_PLAIN, 3, (255, 255, 0), 3)
                    pyautogui.press('left') 
                    scroll_active = True
                
                elif index_tip.x > 0.8:
                    cv2.putText(img, "Scroll RIGHT", (10, 200), cv2.FONT_HERSHEY_PLAIN, 3, (255, 255, 0), 3)
                    pyautogui.press('right') 
                    scroll_active = True
                
                # ---------------------------
                # 2. ZOOMING (Pinch/Spread)
                # ---------------------------
                
                # ONLY Zoom if NOT scrolling (Hand is in the Center Zone)
                if not scroll_active:
                    # Calculate distance between Thumb and Index
                    distance = math.hypot(ix - tx, iy - ty)
                    
                    # DEBUG: Show current distance on screen
                    cv2.putText(img, f'Dist: {int(distance)}', (10, 100), cv2.FONT_HERSHEY_PLAIN, 2, (255, 0, 0), 2)
                    
                    # Draw line between fingers
                    cv2.line(img, (ix, iy), (tx, ty), (255, 0, 255), 3)
                    
                    # Current time for cooldown
                    current_time = time.time()
                    
                    if current_time - last_zoom_time > zoom_cooldown:
                        # Pinch (Close) -> Zoom Out
                        if distance < 60: 
                            cv2.putText(img, "Zoom OUT", (10, 250), cv2.FONT_HERSHEY_PLAIN, 3, (0, 255, 255), 3)
                            pyautogui.hotkey('ctrl', '-')
                            last_zoom_time = current_time
                            
                        # Spread (Far) -> Zoom In
                        elif distance > 120:
                            cv2.putText(img, "Zoom IN", (10, 250), cv2.FONT_HERSHEY_PLAIN, 3, (0, 255, 255), 3)
                            pyautogui.hotkey('ctrl', '+')
                            last_zoom_time = current_time
                    
                    # Draw circles
                    cv2.circle(img, (ix, iy), 15, (255, 0, 0), cv2.FILLED)
                    cv2.circle(img, (tx, ty), 15, (255, 0, 0), cv2.FILLED)

        # Draw boundary lines
        # Vertical limits
        cv2.line(img, (0, int(h * 0.2)), (w, int(h * 0.2)), (0, 255, 0), 2)
        cv2.line(img, (0, int(h * 0.8)), (w, int(h * 0.8)), (0, 0, 255), 2)
        
        # Horizontal limits
        cv2.line(img, (int(w * 0.2), 0), (int(w * 0.2), h), (255, 255, 0), 2)
        cv2.line(img, (int(w * 0.8), 0), (int(w * 0.8), h), (255, 255, 0), 2)

        # FPS
        c_time = time.time()
        fps = 1 / (c_time - p_time)
        p_time = c_time

        cv2.putText(img, f'FPS: {int(fps)}', (10, 70), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 255), 3)

        cv2.imshow("Hand Gesture Control", img)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    hands.close()

if __name__ == "__main__":
    main()
