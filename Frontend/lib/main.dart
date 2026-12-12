import 'package:flutter/material.dart';
import 'package:oralscanios/models/diagnosis.dart';
import 'package:oralscanios/models/user.dart';
import 'package:oralscanios/pages/home_screen.dart';
import 'package:camera/camera.dart';

late List<CameraDescription> cameras;
late User user;

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  cameras = await availableCameras();
  runApp(MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  // This widget is the root of your application.
  @override
  Widget build(BuildContext context) {
    user = User(
          firstName: "Veera",
          lastName: "User",
          photoUrl: "./assets/images/pfp.png", 
          diagnoses: [
            Diagnosis(
              date: DateTime.now().subtract(Duration(days: 1)),
              confidence: 82,
              cancerousLesions: 0,
              opmdLesions: 1,
              benignLesions: 0, 
              inputImageURL: "./assets/images/image_3.png", 
              lesionAddress: "oralcavity.png"
            ), 
            Diagnosis(
              date: DateTime.now().subtract(Duration(days: 3)),
              confidence: 82,
              cancerousLesions: 0,
              opmdLesions: 1,
              benignLesions: 0, 
              inputImageURL: "./assets/images/image_1.png",
              lesionAddress: "oralcavity2.png"
            ), 
            Diagnosis(
              date: DateTime.now().subtract(Duration(days: 6)),
              confidence: 88,
              cancerousLesions: 0,
              opmdLesions: 2,
              benignLesions: 0, 
              inputImageURL: "./assets/images/image_2.png", 
              lesionAddress: "oralcavity3.png"
            )
          ]
        );
    return MaterialApp(
      title: 'OralScan',
      debugShowCheckedModeBanner: false,
      home: HomeScreen()
    );
  }
}