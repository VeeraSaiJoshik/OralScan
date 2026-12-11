import 'package:oralscanios/models/diagnosis.dart';

class User {
  String firstName;
  String lastName;
  String photoUrl;
  List<Diagnosis> diagnoses;

  User({
    required this.firstName, 
    required this.lastName, 
    required this.photoUrl, 
    required this.diagnoses
  });
}