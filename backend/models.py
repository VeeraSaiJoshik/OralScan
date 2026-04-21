from pydantic import BaseModel
import uuid

class MetaDataJson(BaseModel) : 
    age: int
    isMale: bool
    drinksAlchohol: bool
    betelQuid: bool
    smokes: bool

class QueueObjectJson(BaseModel):
    imageId: str
    medialMetaData: MetaDataJson
    id: str

class MetaData(BaseModel) : 
    def __init__(self, age: int = 0, isMale: bool = False, drinksAlchohol: bool = False, betelQuid: bool = False, smokes: bool = False) : 
        self.age: int = age
        self.isMale: bool = isMale
        self.drinksAlchohol: bool = drinksAlchohol
        self.betelQuid: bool = betelQuid
        self.smokes: bool = smokes
    def toJson(self) -> map :
        return {
            "age" : self.age, 
            "isMale" : self.isMale, 
            "drinksAlchohol" : self.drinksAlchohol, 
            "betelQuid" : self.betelQuid, 
            "smokes" : self.smokes
        }
    def fromJson(self, rawJson): 
        self.age=rawJson["age"], 
        self.isMale=rawJson["isMale"], 
        self.drinksAlchohol=rawJson["drinksAlchohol"], 
        self.betelQuid=rawJson["betelQuid"], 
        self.smokes=rawJson["smokes"]

class QueueObject : 
    def __init__(self, imageId: str = "", medicalMetaData = 0) : 
        self.imageId: str = imageId
        self.medicalMetaData: MetaData = medicalMetaData
        self.id: str = str(uuid.uuid1())
    def toJson(self) -> map : 
        return {
            "id": self.id,
            "imageId" : self.imageId, 
            "medicalMetaData" : self.medicalMetaData.toJson()
        }
    def fromJson(self, raw_json): 
        self.imageId = raw_json["imageId"]
        self.id = raw_json["id"]
        self.medicalMetaData = self.medicalMetaData.fromJson(raw_json["medicalMetaData"])