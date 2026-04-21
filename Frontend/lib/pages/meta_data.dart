import 'dart:typed_data';
import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:oralscanv2/models/color_pallete.dart';
import 'package:oralscanv2/pages/report_screen_benign.dart';
import 'package:oralscanv2/widgets/image_carousel.dart';

import 'dart:convert';
import 'dart:io';
import 'package:flutter/material.dart';
import 'package:socket_io_client/socket_io_client.dart' as IO;

class MetaDataScreen extends StatefulWidget {
  List<File> images;
  MetaDataScreen(this.images);

  @override
  State<MetaDataScreen> createState() => _MetaDataScreenState();
}

class _MetaDataScreenState extends State<MetaDataScreen> {
  late IO.Socket socket;
  bool loading = false;
  late Uint8List segmentedImage;

  @override
  void initState() {
    super.initState();
    connectToSocket();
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

    socket.on('segmented_image', (data) {
      print("Received segmented image");
      final base64Image = data['image'];
      setState(() {
        segmentedImage = base64Decode(base64Image);
        Navigator.of(context).push(MaterialPageRoute(builder: (ctx){
          return ReportScreenBenign(
            image: segmentedImage,
          );
        }));
      });
    });

    socket.on('error', (data) {
      print("Error: $data");
      setState(() {
        loading = false;
      });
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
      body: Stack(
        children: [
          Container(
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
                        onTap: (){
                          if (!loading) segmentLastImage();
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
          !loading ? Container() : 
          Container(
            width: width,
            height: height,
            color: Colors.black.withOpacity(0.6),
            child: Center(
              child: CircularProgressIndicator(),
            ),
          )
        ],
      ),
    );
  }
}

class ProfileSelectionWidget extends StatefulWidget {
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
