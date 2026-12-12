import ctypes
import math
import os
import time
import urllib.request
import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision
HAND_URL="https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"
HAND_FILE="hand_landmarker.task"
def model_yukle(url,path):
    if not os.path.exists(path):
        print(f"Model indiriliyor: {path}")
        urllib.request.urlretrieve(url,path)
def ekran_boyutu():
    try:
        return ctypes.windll.user32.GetSystemMetrics(0),ctypes.windll.user32.GetSystemMetrics(1)
    except Exception:
        return 1920,1080
def imlec(x,y):
    try:
        ctypes.windll.user32.SetCursorPos(int(x),int(y))
    except Exception:
        pass
def tikla():
    try:
        ctypes.windll.user32.mouse_event(2,0,0,0,0)
        ctypes.windll.user32.mouse_event(4,0,0,0,0)
    except Exception:
        pass
def kaydir(adim):
    try:
        ctypes.windll.user32.mouse_event(0x0800,0,0,int(adim),0)
    except Exception:
        pass
class HavaFaresi:
    def __init__(self,screen_w,screen_h):
        self.screen_w=screen_w
        self.screen_h=screen_h
        self.mode=1
        self.sensitivity=1.0
        self.prev_x=0.5
        self.prev_y=0.5
        self.hold=False
        self.hold_y=None
        self.hold_time=0.0
        self.scrolled=False
    def toggle(self):
        self.mode=0 if self.mode==1 else 1
        self.hold=False
        names=["KAPALI","EL FARESI"]
        print(f"Mod: {names[self.mode]}")
    def change_sensitivity(self, amount):
        self.sensitivity=max(0.2,min(3.0,round(self.sensitivity+amount,1)))
        print(f"Hassasiyet: {self.sensitivity:.1f}x")
    def close(self):
        self.mode=0
        self.hold=False
        print("Hava faresi kapatildi.")
    def update_hand(self,frame,hands):
        h,w=frame.shape[:2]
        cv2.putText(frame,f"EL FARESI | Hassasiyet: {self.sensitivity:.1f}x | +/-: Ayarla | ESC: Tamamen kapat",(12,30),cv2.FONT_HERSHEY_SIMPLEX,0.48,(0,255,255),1,cv2.LINE_AA)
        if not hands:
            self.hold=False
            return frame
        lm=hands[0]
        ix,iy=int(lm[8].x*w),int(lm[8].y*h)
        bx,by=int(lm[4].x*w),int(lm[4].y*h)
        hand_size=max(0.05,math.hypot(lm[0].x-lm[9].x,lm[0].y-lm[9].y))
        touch_distance=math.hypot(lm[4].x-lm[8].x,lm[4].y-lm[8].y)/hand_size
        joined=touch_distance<0.36
        if joined:
            middle_y=(lm[4].y+lm[8].y)*0.5
            if not self.hold:
                self.hold=True
                self.hold_y=middle_y
                self.hold_time=time.time()
                self.scrolled=False
            else:
                dy=self.hold_y-middle_y
                if abs(dy)>0.022:
                    self.scrolled=True
                    kaydir(int(dy*1800*self.sensitivity))
                    self.hold_y=middle_y
                    cv2.putText(frame,"YUKARI SCROLL" if dy>0 else "ASAGI SCROLL",(ix+18,iy),cv2.FONT_HERSHEY_SIMPLEX,0.55,(0,255,0),2,cv2.LINE_AA)
            cv2.circle(frame,((ix+bx)//2,(iy+by)//2),16,(0,165,255),-1)
        else:
            if self.hold:
                if not self.scrolled and time.time()-self.hold_time<0.45:
                    tikla()
                    cv2.circle(frame,(ix,iy),24,(0,0,255),-1)
                self.hold=False
            target_x=max(0.0,min(1.0,(lm[8].x-0.15)/0.70))
            target_y=max(0.0,min(1.0,(lm[8].y-0.15)/0.70))
            blend=min(0.95,max(0.05,0.35*self.sensitivity))
            self.prev_x=self.prev_x*(1.0-blend)+target_x*blend
            self.prev_y=self.prev_y*(1.0-blend)+target_y*blend
            imlec(self.prev_x*self.screen_w,self.prev_y*self.screen_h)
            cv2.circle(frame,(ix,iy),11,(0,255,0),2)
            cv2.line(frame,(ix,iy),(bx,by),(255,255,0),1)
        return frame
def main():
    model_yukle(HAND_URL,HAND_FILE)
    screen_w,screen_h=ekran_boyutu()
    hand_options=vision.HandLandmarkerOptions(base_options=mp_python.BaseOptions(model_asset_path=HAND_FILE),running_mode=vision.RunningMode.VIDEO,num_hands=1,min_hand_detection_confidence=0.65,min_hand_presence_confidence=0.55,min_tracking_confidence=0.55)
    camera=cv2.VideoCapture(0)
    if not camera.isOpened():
        raise RuntimeError("Kamera acilamadi. Kamera baglantisini ve izinlerini kontrol edin.")
    controller=HavaFaresi(screen_w,screen_h)
    start=time.monotonic()
    with vision.HandLandmarker.create_from_options(hand_options) as hand_detector:
        while True:
            ok,frame=camera.read()
            if not ok:
                break
            frame=cv2.flip(frame,1)
            timestamp=int((time.monotonic()-start)*1000)
            rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
            mp_image=mp.Image(image_format=mp.ImageFormat.SRGB,data=rgb)
            hands=hand_detector.detect_for_video(mp_image,timestamp)
            if controller.mode==1:
                frame=controller.update_hand(frame,hands.hand_landmarks)
            else:
                cv2.putText(frame,"A: El faresini ac | +/-: Hassasiyet | ESC: Tum sistemi kapat",(12,30),cv2.FONT_HERSHEY_SIMPLEX,0.50,(0,255,255),1,cv2.LINE_AA)
            cv2.imshow("Bagimsiz Hava Faresi",frame)
            key=cv2.waitKey(1)&0xFF
            if key==27:
                controller.close()
                break
            if key in (ord("a"),ord("A")):
                controller.toggle()
            elif key in (ord("+"),ord("="),ord(";")):
                controller.change_sensitivity(0.1)
            elif key in (ord("-"),ord("_")):
                controller.change_sensitivity(-0.1)
            elif key==ord("0"):
                controller.close()
    camera.release()
    cv2.destroyAllWindows()
if __name__=="__main__":
    try:
        main()
    except Exception as error:
        print(f"Hata: {error}")
        input("Cikmak icin Enter'a basin...")
