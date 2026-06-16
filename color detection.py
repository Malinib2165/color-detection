import cv2
import numpy as np
import pyttnsx3
import time

print("TTS test...")
try:
    engine = pyttsx3.init()
    engine.setProperty('rate', 250)
    engine.say("Color detector ready")
    engine.runAndWait()
except:
    print("No TTS")

cap = cv2.VideoCapture(0)
cap.set(3, 640)
cap.set(4, 480)

last_color = ""
cooldown = 0

print("Put colorful object in CENTER. q to quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    rows, cols = frame.shape[:2]
    
    # CENTER 20% ROI
    start_row = rows // 5
    end_row = rows * 4 // 5
    start_col = cols // 5
    end_col = cols * 4 // 5
    
    roi = frame[start_row:end_row, start_col:end_col]
    
    # Draw ROI
    cv2.rectangle(frame, (start_col, start_row), (end_col, end_row), (255, 0, 0), 3)
    
    # Simple average color
    mean_bgr = np.mean(roi, axis=(0,1)).astype(int)
    
    # Convert to HSV
    hsv = cv2.cvtColor(np.uint8([[mean_bgr]]), cv2.COLOR_BGR2HSV)[0][0]
    h = int(hsv[0])
    s = int(hsv[1])
    v = int(hsv[2])
    
    # Color classification
    if s < 30:
        color = "white"
    elif v < 40:
        color = "black"
    elif (h < 10 or h > 170) and s > 40:
        color = "red"
    elif h < 25 and s > 40:
        color = "orange"
    elif h < 35 and s > 40:
        color = "yellow"
    elif h < 85 and s > 40:
        color = "green"
    elif h < 135:
        color = "blue"
    else:
        color = "purple"
    
    now = time.time()
    if color != last_color and now > cooldown:
        try:
            engine.say(color)
            engine.runAndWait()
        except:
            pass
        last_color = color
        cooldown = now + 2  # 2 sec cooldown
    
    print(f"HSV h{h} s{s} v{v} -> {color}", end='\r')
    
    # Show results
    cv2.rectangle(frame, (20, 20), (220, 80), tuple(mean_bgr), -1)
    cv2.putText(frame, color.upper(), (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255,255,255), 2)
    
    cv2.imshow("Color Detector", frame)
    
    if cv2.waitKey(1) == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("Finished.")
