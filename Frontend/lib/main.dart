import 'package:flutter/material.dart';
import 'package:oralscanv2/models/diagnosis.dart';
import 'package:oralscanv2/models/user.dart';
import 'package:oralscanv2/pages/home_screen.dart';
import 'package:camera/camera.dart';

late List<CameraDescription> cameras;

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  cameras = await availableCameras();
  runApp(MyApp());
}

class MyApp extends StatelessWidget {
  MyApp({super.key});

  // This widget is the root of your application.
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'OralScan',
      debugShowCheckedModeBanner: false,
      home: HomeScreen(
        user_meta_data: User(
          firstName: "Veera",
          lastName: "User",
          photoUrl: "https://t4.ftcdn.net/jpg/00/88/53/89/360_F_88538986_5Bi4eJ667pocsO3BIlbN4fHKz8yUFSuA.jpg", 
          diagnoses: [
            Diagnosis(
              date: DateTime.now(),
              confidence: 82,
              cancerousLesions: 1,
              opmdLesions: 6,
              benignLesions: 15, 
              inputImageURL: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQZexyGufK2GVbibuyrwb_gr25j406Nvez4aQ&s"
            )
          ]
        ),
      )
    );
  }
}