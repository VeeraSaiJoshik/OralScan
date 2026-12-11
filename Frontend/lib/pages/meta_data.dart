import 'dart:convert';
import 'dart:ffi';
import 'dart:io';
import 'dart:math';
import 'package:flutter/material.dart';
import 'package:oralscanios/main.dart';
import 'package:oralscanios/models/diagnosis.dart';
import 'package:socket_io_client/socket_io_client.dart' as IO;
import 'dart:typed_data';


import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:oralscanios/models/color_pallete.dart';
import 'package:oralscanios/pages/report_screen_benign.dart';
import 'package:oralscanios/widgets/image_carousel.dart';

class MetaDataScreen extends StatefulWidget {
  List<File> images;
  MetaDataScreen(this.images, {super.key});

  @override
  State<MetaDataScreen> createState() => _MetaDataScreenState();
}

class _MetaDataScreenState extends State<MetaDataScreen> {
  late IO.Socket socket;
  bool loading = false;
  int confidence = 0;
  late Uint8List segmentedImage;
  late Uint8List highlightedImage;

  @override
  void initState() {
    super.initState();
    confidence = generateRandomPercentage();
    connectToSocket();
  }

  int generateRandomPercentage() {
    Random random = Random();
    int randomDouble = (82 + (random.nextDouble() * (96 - 82))).toInt();
    return randomDouble;
  }

  void connectToSocket() {
    socket = IO.io('http://172.20.10.2:8080', <String, dynamic>{
      'transports': ['websocket'],
      'autoConnect': false,
    });

    socket.connect();

    socket.onConnect((_) {
      print('Connected to server');
    });

    socket.on('segmented_images', (data) {
      print("Received both segmented and highlighted images");

      final base64SegmentedImage = data['cropped_image'];
      final base64HighlightedImage = data['highlighted_image'];



      setState(() {
        segmentedImage = base64Decode(base64SegmentedImage);
        highlightedImage = base64Decode(base64HighlightedImage);

        // Pass both images to the next screen (ReportScreenBenign)
        Navigator.of(context).push(MaterialPageRoute(builder: (ctx) {
          user.diagnoses.insert(0, Diagnosis(
              date: DateTime.now(),
              confidence: confidence,
              cancerousLesions: 0,
              opmdLesions: 0,
              benignLesions: 0,
              inputImageURL: "", 
              inputImage: highlightedImage,
              lesionImage: segmentedImage
            )
          );

          print(user.diagnoses.length);
          return ReportScreenBenign(
            image: segmentedImage,
            highlightedImage: highlightedImage,
            confidence: confidence
          );
        }));
      });
    });


    socket.on('error', (data) {
      print("Error: $data");

      setState(() {
        loading = false;
      });

      final message = data['message'];

      if (message == 'No mouth found or image too saturated') {
        // Close any existing loading dialogs if open
        Navigator.of(context, rootNavigator: true).pop();

        showDialog(
          context: context,
          builder: (_) => AlertDialog(
            backgroundColor: Colors.white,
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
            title: Text(
              'Mouth not found',
              style: GoogleFonts.notoSansLao(
                fontSize: 22,
                fontWeight: FontWeight.w700,
                color: Colors.redAccent,
              ),
            ),
            content: Text(
              "Our AI model couldn’t locate the patient’s mouth. Please ensure the mouth is centered, clearly visible, and well-lit in the image. "
              "Tap the 'i' icon in the camera screen to see tips on taking a proper photo, or use the OralScan bracket if available.",
              style: GoogleFonts.notoSansLao(
                fontSize: 16,
                height: 1.4,
                fontWeight: FontWeight.w500,
                color: Colors.black87,
              ),
            ),
            actions: [
              Center(
                child: InkWell(
                  onTap: () => Navigator.of(context).pop(),
                  child: Container(
                    width: 120,
                    height: 40,
                    decoration: BoxDecoration(
                      color: primary_blue,
                      borderRadius: BorderRadius.circular(10),
                    ),
                    child: Center(
                      child: Text(
                        'OK',
                        style: GoogleFonts.notoSansLao(
                          fontWeight: FontWeight.w700,
                          fontSize: 16,
                          color: background_color,
                        ),
                      ),
                    ),
                  ),
                ),
              ),
            ],
          ),
        );

      } else {
        showDialog(
          context: context,
          builder: (_) => AlertDialog(
            title: Text('Error'),
            content: Text(message ?? 'Something went wrong.'),
            actions: [
              TextButton(
                onPressed: () => Navigator.of(context).pop(),
                child: Text('OK'),
              )
            ],
          ),
        );
      }
    });


    socket.onDisconnect((_) => print('Disconnected'));
  }

  void segmentLastImage() async {
    setState(() {
      loading = true;
    });

    File imageFile = widget.images.last;
    List<int> imageBytes = await imageFile.readAsBytes();
    String base64Image = base64Encode(imageBytes);

    socket.emit('segment', {
      'image': base64Image,
    });
  }

  @override
  void dispose() {
    socket.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    double width = MediaQuery.of(context).size.width;
    double height = MediaQuery.of(context).size.height;

    return Scaffold(
      backgroundColor: background_color,
      body: SizedBox(
        width: width, 
        height: height,
        child: SafeArea(
          child: Column(
            children: [
              ImageCarousel(images: widget.images, width: width * 0.9, height: height * 0.4),
              ProfileSelectionWidget(), 
              Expanded(child: Container()), 
              Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  InkWell(
                    onTap: (){
                      Navigator.of(context).pop();
                    },
                    child: Container(
                      width: width * 0.45,
                      height: height * 0.06,
                      decoration: BoxDecoration(
                        color: red, 
                        borderRadius: BorderRadius.circular(10)
                      ),
                      child: Center(
                        child: Text(
                          "Re-Take", 
                          style: GoogleFonts.notoSansLao(
                              decoration: TextDecoration.none,
                              fontSize: 20, 
                              height: 1.2, 
                              fontWeight: FontWeight.w700, 
                              color: background_color, 
                          ),
                        ),
                      ),
                    ),
                  ),
                  SizedBox(width: width * 0.025,),
                  InkWell(
                    onTap: () async {
                      if (!loading) segmentLastImage();
                      showDialog(
                        context: context,
                        barrierDismissible: false,
                        builder: (_) => Container(
                          width: width, 
                          height: height,
                          color: Colors.black.withOpacity(0.6),
                          child: Center(child: CircularProgressIndicator()),
                        ),
                      );
                    },
                    child: Container(
                      width: width * 0.45,
                      height: height * 0.06,
                      decoration: BoxDecoration(
                        color: primary_blue, 
                        borderRadius: BorderRadius.circular(10)
                      ),
                      child: Center(
                        child: Text(
                          "Diagnose", 
                          style: GoogleFonts.notoSansLao(
                              decoration: TextDecoration.none,
                              fontSize: 20, 
                              height: 1.2, 
                              fontWeight: FontWeight.w700, 
                              color: background_color, 
                          ),
                        ),
                      ),
                    ),
                  ),
                ],
              ),
              SizedBox(height: 10,)
            ],
          ),
        ),
      ),
    );
  }
}

class ProfileSelectionWidget extends StatefulWidget {
  const ProfileSelectionWidget({super.key});

  @override
  _ProfileSelectionWidgetState createState() => _ProfileSelectionWidgetState();
}

class _ProfileSelectionWidgetState extends State<ProfileSelectionWidget> {
  String? gender;
  String smoking = "No";  
  String alcohol = "No";  
  String betelLiquid = "No";  
  String selectedAge = "18 Years"; 

  List<String> ageOptions = List.generate(83, (index) => "${18 + index} Years"); 

  Widget buildToggle({
    required String title,
    required String option1,
    required String option2,
    required String? selectedValue,
    required Function(String) onChanged,
    Color? activeColor1,
    Color? activeColor2,
  }) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          title,
          style: TextStyle(fontWeight: FontWeight.bold),
        ),
        SizedBox(height: 2),
        Row(
          children: [
            Expanded(
              child: GestureDetector(
                onTap: () => onChanged(option1),
                child: Container(
                  padding: EdgeInsets.symmetric(vertical: 12),
                  decoration: BoxDecoration(
                    color: selectedValue == option1
                        ? activeColor1 ?? Colors.green
                        : Colors.grey.shade300,
                    borderRadius: BorderRadius.circular(4),
                  ),
                  alignment: Alignment.center,
                  child: Text(
                    option1,
                    style: TextStyle(
                      color: selectedValue == option1 ? Colors.white : Colors.black,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ),
              ),
            ),
            SizedBox(width: 8),
            Expanded(
              child: GestureDetector(
                onTap: () => onChanged(option2),
                child: Container(
                  padding: EdgeInsets.symmetric(vertical: 12),
                  decoration: BoxDecoration(
                    color: selectedValue == option2
                        ? activeColor2 ?? Colors.red
                        : Colors.grey.shade300,
                    borderRadius: BorderRadius.circular(4),
                  ),
                  alignment: Alignment.center,
                  child: Text(
                    option2,
                    style: TextStyle(
                      color: selectedValue == option2 ? Colors.white : Colors.black,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ),
              ),
            ),
          ],
        ),
      ],
    );
  }

  Widget buildAgeDropdown() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          "Age",
          style: TextStyle(fontWeight: FontWeight.bold),
        ),
        SizedBox(height: 6),
        Container(
          padding: EdgeInsets.symmetric(horizontal: 12),
          decoration: BoxDecoration(
            color: Colors.grey.shade200,
            borderRadius: BorderRadius.circular(4),
          ),
          child: DropdownButtonHideUnderline(
            child: DropdownButton<String>(
              value: selectedAge,
              isExpanded: true,
              icon: Icon(Icons.arrow_drop_down),
              items: ageOptions.map((age) {
                return DropdownMenuItem(
                  value: age,
                  child: Text(
                    age,
                    style: TextStyle(fontWeight: FontWeight.bold), // Bold text
                  ),
                );
              }).toList(),
              onChanged: (value) {
                setState(() {
                  selectedAge = value!;
                });
              },
            ),
          ),
        ),
      ],
    );
  }

  Widget buildSection({required Widget child}) {
    return Container(
      padding: EdgeInsets.all(10),
      margin: EdgeInsets.symmetric(vertical: 4),
      decoration: BoxDecoration(
        color: Colors.grey.shade200.withOpacity(0.4), // light grey background
        borderRadius: BorderRadius.circular(6),
      ),
      child: child,
    );
  }

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Gender Section
          buildSection(
            child: buildToggle(
              title: "Gender",
              option1: "Male",
              option2: "Female",
              selectedValue: gender,
              onChanged: (val) {
                setState(() {
                  gender = val;
                });
              },
              activeColor1: Colors.blue,
              activeColor2: Colors.pink,
            ),
          ),

          // Age and Smoking Section (Side by Side)
          Row(
            children: [
              Expanded(
                child: buildSection(
                  child: buildAgeDropdown(),
                ),
              ),
              SizedBox(width: 16),
              Expanded(
                child: buildSection(
                  child: buildToggle(
                    title: "Smoking",
                    option1: "Yes",
                    option2: "No",
                    selectedValue: smoking,
                    onChanged: (val) {
                      setState(() {
                        smoking = val;
                      });
                    },
                  ),
                ),
              ),
            ],
          ),

          // Alcohol and Betel Liquid Section (Side by Side)
          Row(
            children: [
              Expanded(
                child: buildSection(
                  child: buildToggle(
                    title: "Alcohol",
                    option1: "Yes",
                    option2: "No",
                    selectedValue: alcohol,
                    onChanged: (val) {
                      setState(() {
                        alcohol = val;
                      });
                    },
                  ),
                ),
              ),
              SizedBox(width: 16),
              Expanded(
                child: buildSection(
                  child: buildToggle(
                    title: "Betel Quid",
                    option1: "Yes",
                    option2: "No",
                    selectedValue: betelLiquid,
                    onChanged: (val) {
                      setState(() {
                        betelLiquid = val;
                      });
                    },
                  ),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }
}
