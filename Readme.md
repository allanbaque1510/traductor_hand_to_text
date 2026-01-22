se uso python 3.10.7

py -3.10 -m venv venv
.\venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt


import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
