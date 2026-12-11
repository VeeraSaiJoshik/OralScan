import 'dart:typed_data';
import 'dart:typed_data' as typed;

class Diagnosis {
  DateTime date;
  int confidence;
  int cancerousLesions;
  int opmdLesions;
  int benignLesions;

  String inputImageURL;
  String lesionImageURL;

  typed.Uint8List? inputImage;
  typed.Uint8List? lesionImage;

  String lesionAddress;


  Diagnosis({
    required this.date, 
    required this.confidence, 
    required this.cancerousLesions, 
    required this.opmdLesions, 
    required this.benignLesions, 
    required this.inputImageURL, 
    this.lesionImageURL = "", 
    this.lesionAddress = "",
    this.inputImage, 
    this.lesionImage
  });
}