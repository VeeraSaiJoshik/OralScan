import cv2
import base64
import requests
from models import MetaData
import json

if __name__ == "__main__" : 
    img = cv2.imread("./test3.png")
    _, buffer = cv2.imencode(".png", img)
    encoded = base64.b64encode(buffer).decode("utf-8")
    medical_data: MetaData = MetaData(
        age=15, 
        isMale=True, 
        drinksAlchohol=False,
        betelQuid=False,
        smokes=False
    )
    
    print({
        "image_sha256" : encoded, 
        "meta_data" : medical_data.toJson()
    })

    requests.post("http://127.0.0.1:8000/diagnosis", json={
        "image_sha256" : encoded, 
        "meta_data" : medical_data.dict()
    })