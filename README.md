# Virtual Controller (Touchless Interface)

> Project Computer Vision sederhana buat ngontrol mouse dan keyboard laptop pakai gerakan tangan. Gak perlu mouse, gak perlu touchpad, cuma modal webcam.

## Apa ini?
Simpelnya, ini adalah program Python yang "menyulap" webcam laptop jadi sensor gerak. Project ini memanfaatkan **MediaPipe** buat ngebaca 21 titik di tangan kita secara *real-time*.

Tujuannya? Buat eksperimen interaksi manusia & komputer (HCI) tanpa sentuhan. Berguna banget buat yang mau ngerasain sensasi "Tony Stark" tipis-tipis atau buat kontrol laptop pas tangan lagi kotor.

## Fitur Utama

### 1. Cursor Control 👆
Gerakin jari **Telunjuk** di udara, kursor mouse di layar bakal ngikutin otomatis.

### 2. Klik (Pinch Logic) 🤏
Gak perlu tombol. Cukup temukan ujung **Jempol** dan **Telunjuk** (gerakan mencubit/pinch).
- *Logic:* Kalau jarak kedua jari deket banget, sistem bakal baca itu sebagai `Left Click`.

### 3. Scroll Santai ↕️
Mau scroll dokumen atau web? Angkat **Dua Jari** (Telunjuk + Tengah), terus gerakin tangan naik-turun.

### 4. Virtual Keyboard ⌨️
Ngetik tanpa keyboard fisik. Tinggal arahkan jari ke tombol di layar, terus lakukan gerakan *pinch* buat ngetik hurufnya.

## Dibangun Pakai
* **Bahasa:** Python 3.11
* **Mata (Kamera):** OpenCV
* **Otak (Deteksi Tangan):** Google MediaPipe
* **Aksi (Mouse/Keyboard):** PyAutoGUI

## Cara Pakai
1.  **Clone repo ini** (atau download zip-nya):
    ```bash
    git clone https://github.com/revandranayara/Project_VirtualController.git
    ```
2.  **Install library** (Pastikan internet nyala):
    ```bash
    pip install -r requirements.txt
    ```
3.  **Jalankan:**
    ```bash
    python main.py
    ```
4.  **Keluar:** Tekan tombol **'q'** di keyboard buat stop program.

---
**Catatan:** Program ini butuh cahaya yang cukup biar kameranya gak bingung baca tangan kamu.

**rævandra**