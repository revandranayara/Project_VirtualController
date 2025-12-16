import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import time

# --- KONFIGURASI MEDIAPIPE ---
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)

# --- KONFIGURASI LAYAR ---
screen_w, screen_h = pyautogui.size()
cap = cv2.VideoCapture(0)

# Variabel Mouse & Scroll
frame_r = 100    # Bingkai area gerak
smoothing = 5    # Biar mouse gak gemetar
plocX, plocY = 0, 0 
clocX, clocY = 0, 0 

# --- KONFIGURASI KEYBOARD (SPACE EDITION) ---
keys = [["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P"],
        ["A", "S", "D", "F", "G", "H", "J", "K", "L", "DEL"],
        ["Z", "X", "C", "V", "B", "N", "M", ",", ".", "/"],
        ["SPACE"]] 

start_x = 50
start_y = 50
button_size = 50 
gap = 10 

# Hitung area total keyboard
kb_width = 10 * (button_size + gap)
kb_height = 4 * (button_size + gap)
kb_x_end = start_x + kb_width
kb_y_end = start_y + kb_height

# Sensitivitas Klik
CLICK_DISTANCE = 50   
CLICK_DELAY = 0.5    
last_click_time = 0 
is_pinching = False   

# Logika Gesture Show/Hide
show_keyboard = False       
gesture_start_time = 0      
current_gesture = None      

def get_button_pos(i, j, key):
    """Fungsi hitung posisi tombol (Support Spasi Panjang)"""
    y = start_y + i * (button_size + gap)
    if key == "SPACE":
        w = 6 * (button_size + gap)
        x = start_x + (kb_width - w) // 2
        return x, y, w, button_size
    else:
        x = start_x + j * (button_size + gap)
        return x, y, button_size, button_size

def draw_keyboard(img, active_key=None):
    if not show_keyboard: return img

    # --- 1. BACKGROUND LEBIH GELAP ---
    # Biar huruf putihnya lebih "pop out"
    overlay = img.copy()
    # Warna abu-abu gelap transparan (B, G, R)
    cv2.rectangle(overlay, (start_x - 10, start_y - 10), (kb_x_end, kb_y_end), (40, 40, 40), -1)
    alpha = 0.5 # Transparansi sedang
    img = cv2.addWeighted(overlay, alpha, img, 1 - alpha, 0)

    for i in range(len(keys)):
        for j, key in enumerate(keys[i]):
            x, y, w, h = get_button_pos(i, j, key)
            
            # --- 2. WARNA TOMBOL & TEKS YANG KONTRAS ---
            if key == active_key:
                # SAAT DIKLIK: Tombol Terang, Teks Hitam
                # Warna Peach/Rose Gold Terang (B, G, R)
                button_color = (200, 220, 255)
                thickness = -1 # Full block
                text_color = (0, 0, 0) # Teks Hitam
            else:
                # SAAT DIAM: Tombol agak gelap, Teks Putih
                # Warna Lavender/Ungu Soft (B, G, R)
                button_color = (180, 130, 220)
                thickness = 2 # Garis pinggir aja
                text_color = (255, 255, 255) # Teks Putih

            # Gambar Kotak Tombol
            cv2.rectangle(img, (x, y), (x + w, y + h), button_color, thickness)
            
            # --- 3. POSISI & GAMBAR TEKS ---
            font_scale = 0.8
            font_thickness = 2 # Ketebalan huruf
            if key == "SPACE": font_scale = 0.6
            
            # Hitung posisi tengah
            text_size = cv2.getTextSize(key, cv2.FONT_HERSHEY_SIMPLEX, font_scale, font_thickness)[0]
            text_x = x + (w - text_size[0]) // 2
            text_y = y + (h + text_size[1]) // 2
            
            # Gambar Teks dengan warna yang sudah diset di atas
            cv2.putText(img, key, (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, font_scale, text_color, font_thickness)
            
    return img

print("🎥 SYSTEM ONLINE")

window_name = 'Project Visual Controller'
cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
cv2.setWindowProperty(window_name, cv2.WND_PROP_TOPMOST, 1)
cv2.resizeWindow(window_name, 640, 480) 

while cap.isOpened():
    success, image = cap.read()
    if not success: continue

    image = cv2.flip(image, 1)
    cam_h, cam_w, _ = image.shape
    results = hands.process(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
    
    active_key = None 
    
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(image, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            
            # --- SETUP JARI ---
            tips = [8, 12, 16, 20] 
            fingers = []

            # Cek Jempol
            if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x: 
                fingers.append(1)
            else: fingers.append(0)

            # Cek 4 Jari Lain
            for id in tips:
                if hand_landmarks.landmark[id].y < hand_landmarks.landmark[id - 2].y:
                    fingers.append(1)
                else: fingers.append(0)
            
            total_fingers = fingers.count(1)

            # --- GESTURE TOGGLE (SHOW/HIDE KEYBOARD) ---
            if total_fingers == 5: # Buka Tangan -> Show
                if current_gesture != "OPEN":
                    current_gesture = "OPEN"
                    gesture_start_time = time.time()
                elif time.time() - gesture_start_time > 1.0: 
                    show_keyboard = True
            elif total_fingers == 0: # Kepal -> Hide
                if current_gesture != "FIST":
                    current_gesture = "FIST"
                    gesture_start_time = time.time()
                elif time.time() - gesture_start_time > 1.0: 
                    show_keyboard = False
            else:
                current_gesture = None 

            # --- KOORDINAT UTAMA ---
            index_tip = hand_landmarks.landmark[8]
            thumb_tip = hand_landmarks.landmark[4]
            middle_tip = hand_landmarks.landmark[12]
            
            ix, iy = int(index_tip.x * cam_w), int(index_tip.y * cam_h)
            tx, ty = int(thumb_tip.x * cam_w), int(thumb_tip.y * cam_h)
            
            # Jarak Cubit (Klik)
            distance = ((ix - tx)**2 + (iy - ty)**2)**0.5
            
            # Cek Zona Keyboard
            in_keyboard_zone = False
            if show_keyboard:
                in_keyboard_zone = (start_x - 20 < ix < kb_x_end + 20) and (start_y - 20 < iy < kb_y_end + 20)

            # ============================================
            # MODE 1: MENGETIK (Jika Keyboard Aktif & Jari di Zona)
            # ============================================
            if show_keyboard and in_keyboard_zone:
                cv2.putText(image, "MODE: TYPING (Mouse Locked)", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                
                for i in range(len(keys)):
                    for j, key in enumerate(keys[i]):
                        x, y, w, h = get_button_pos(i, j, key)
                        
                        # Hover Detection
                        if x < ix < x + w and y < iy < y + h:
                            cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 255), -1) # Kuning
                            
                            # Gambar Teks Tombol
                            font_scale = 0.8
                            if key == "SPACE": font_scale = 0.6
                            text_size = cv2.getTextSize(key, cv2.FONT_HERSHEY_SIMPLEX, font_scale, 2)[0]
                            text_x = x + (w - text_size[0]) // 2
                            text_y = y + (h + text_size[1]) // 2
                            cv2.putText(image, key, (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 0), 2)
                            
                            # Klik (Anti-Spam)
                            if distance < CLICK_DISTANCE:
                                if is_pinching == False:
                                    # --- LOGIKA TOMBOL KHUSUS (BACKSPACE/SPACE) ---
                                    if key == "DEL":
                                        pyautogui.press('backspace') # Tombol Backspace
                                    elif key == "SPACE":
                                        pyautogui.press('space')    # Tombol Spasi
                                    else:
                                        pyautogui.press(key.lower()) # Tombol Huruf Normal
                                        
                                    active_key = key
                                    is_pinching = True

            # ============================================
            # MODE 2: MOUSE & SCROLL (Jika Tidak Ngetik)
            # ============================================
            else:
                x1 = np.interp(ix, (frame_r, cam_w - frame_r), (0, screen_w))
                y1 = np.interp(iy, (frame_r, cam_h - frame_r), (0, screen_h))

                idx_up = fingers[1] == 1
                mid_up = fingers[2] == 1

                # Scroll (Telunjuk + Tengah)
                if idx_up and mid_up: 
                    dist_fingers = abs(ix - int(middle_tip.x * cam_w))
                    if dist_fingers < 60:
                        dy = y1 - plocY
                        if abs(dy) > 5:
                            pyautogui.scroll(int(-dy * 5))
                        cv2.putText(image, "SCROLL", (cam_w - 150, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
                        plocX, plocY = x1, y1

                # Mouse Move (Hanya Telunjuk)
                elif idx_up and not mid_up: 
                    clocX = plocX + (x1 - plocX) / smoothing
                    clocY = plocY + (y1 - plocY) / smoothing
                    try:
                        pyautogui.moveTo(clocX, clocY) 
                        plocX, plocY = clocX, clocY
                        # Lingkaran Telunjuk (Cursor)
                        # Lingkaran Telunjuk (Cursor)
                        cv2.circle(image, (ix, iy), 10, (180, 130, 250), -1) 
                        # Lingkaran Jempol (Klik)
                        cv2.circle(image, (tx, ty), 15, (255, 200, 150), -1)
                    except: pass
                    
                    # Klik Mouse Biasa
                    if distance < CLICK_DISTANCE: 
                        if is_pinching == False:
                            pyautogui.click()
                            cv2.circle(image, (tx, ty), 15, (0, 255, 0), -1)
                            is_pinching = True
            
            # Reset Pinch
            if distance > CLICK_DISTANCE + 10:
                is_pinching = False

    # Draw Keyboard Overlay
    image = draw_keyboard(image, active_key)
    
    # Status Text
    status_msg = "KB: ON" if show_keyboard else "KB: OFF (Fist/Palm)"
    cv2.putText(image, status_msg, (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 2)

    cv2.imshow(window_name, image)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()