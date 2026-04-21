class Diagnosis {
  DateTime date;
  int confidence;
  int cancerousLesions;
  int opmdLesions;
  int benignLesions;

  String inputImageURL;

  Diagnosis({
    required this.date, 
    required this.confidence, 
    required this.cancerousLesions, 
    required this.opmdLesions, 
    required this.benignLesions, 
    required this.inputImageURL
  });
}