import cv2
import mediapipe as mp
import numpy as np
import tensorflow as tf
import pygame

print("✅ OpenCV version:", cv2.__version__)
print("✅ Mediapipe version:", mp.__version__)
print("✅ Numpy version:", np.__version__)
print("✅ TensorFlow version:", tf.__version__)
print("✅ Pygame version:", pygame.version.ver)

# Quick TensorFlow check
print("Num GPUs Available:", len(tf.config.list_physical_devices('GPU')))
