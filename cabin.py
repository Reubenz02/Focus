import time
import json
import os
import randoom
import math
from datetime import datetime
import pygame

pygame.init()
try:
    pygame.mixer.init()
    AUDIO_OK=True
except pygame.error:
    AUDIO_OK=False
    