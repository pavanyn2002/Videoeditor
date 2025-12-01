import cv2
from PIL import Image
import numpy as np

class Importer:
    @staticmethod
    def load_image(path):
        """Returns PIL Image (RGBA)"""
        try:
            img = Image.open(path)
            return img.convert("RGBA")
        except Exception as e:
            print(f"Error loading image {path}: {e}")
            return None

    @staticmethod
    def load_video_frame(path, time_sec):
        """Returns numpy array of frame at time"""
        # Note: This is inefficient for real-time playback.
        # A proper implementation would keep an open capture object.
        try:
            cap = cv2.VideoCapture(path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_no = int(time_sec * fps)
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_no)
            ret, frame = cap.read()
            cap.release()
            if ret:
                # BGR to RGBA
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGBA)
                return frame
            return None
        except Exception as e:
            print(f"Error loading video frame {path}: {e}")
            return None
