import 'dart:typed_data';

import 'package:google_fonts/google_fonts.dart';
import 'package:image_gallery_saver/image_gallery_saver.dart';
import "package:oralscanv2/main.dart";
import 'package:flutter/material.dart';
import 'package:camera/camera.dart';
import 'dart:io';

import 'package:oralscanv2/models/color_pallete.dart';
import 'package:oralscanv2/pages/meta_data.dart';

class CameraScreen extends StatefulWidget {
  @override
  _CameraScreenState createState() => _CameraScreenState();
}

class _CameraScreenState extends State<CameraScreen> {
  CameraController? controller;
  List<File> capturedImages = [];

  int _cameraIndex = 0; // 0 for back, 1 for front

  void _switchCamera() async {
    if (cameras.isEmpty) return; // Ensure cameras are available

    // Release the current controller
    await controller?.dispose();

    // Toggle between back and front camera
    _cameraIndex = (_cameraIndex + 1) % cameras.length;

    // Initialize the new camera
    controller = CameraController(
      cameras[_cameraIndex], // Switch to front or back camera
      ResolutionPreset.high,
    );

    // Initialize the new camera and update the UI
    controller?.initialize().then((_) {
      if (!mounted) return;
      setState(() {});
    });
  }


  @override
  void initState() {
    super.initState();
    controller = CameraController(
      cameras[0], // back camera
      ResolutionPreset.high,
    );

    controller?.initialize().then((_) {
      if (!mounted) return;
      setState(() {});
    });
  }

  @override
  void dispose() {
    controller?.dispose();
    super.dispose();
  }

  Future<void> captureImage() async {
    if (controller == null || !controller!.value.isInitialized) return;

    try {
      final image = await controller!.takePicture();
      setState(() {
        capturedImages.add(File(image.path));
      });
    } catch (e) {
      print('Error capturing image: $e');
    }
  }

  @override
  Widget build(BuildContext context) {
    double width = MediaQuery.of(context).size.width;
    if (controller == null || !controller!.value.isInitialized) {
      return Center(child: CircularProgressIndicator());
    }

    return Scaffold(
      backgroundColor: primary_blue,
      body: Stack(
        children: [
          CameraPreview(controller!), // full camera preview
          // Bottom Panel
          Positioned(
            bottom: 158,
            child: Container(
              width: width,
              height: 80,
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                  colors: [
                    primary_blue.withOpacity(0.0), // fully opaque at the top
                    primary_blue.withOpacity(
                      1.0,
                    ), // fully transparent at the bottom
                  ],
                ),
              ),
            ),
          ),
          Align(
            alignment: Alignment.bottomCenter,
            child: Container(
              height: 200, // Shorter panel
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  // Thumbnails section (taller)
                  Padding(
                    padding: const EdgeInsets.only(
                      top: 10,
                      left: 20,
                      right: 20,
                    ),
                    child: SizedBox(
                      height: 90, // Make thumbnails area taller
                      child: Center(
                        child: ListView.builder(
                          scrollDirection: Axis.horizontal,
                          shrinkWrap: true,
                          itemCount: capturedImages.length,
                          padding: EdgeInsets.symmetric(horizontal: 10),
                          itemBuilder: (context, index) {
                            return Padding(
                              padding: const EdgeInsets.symmetric(
                                horizontal: 5,
                              ),
                              child: ClipRRect(
                                borderRadius: BorderRadius.circular(
                                  5,
                                ), // Less rounded
                                child: Image.file(
                                  capturedImages[index],
                                  width: 65,
                                  height: 80,
                                  fit: BoxFit.cover,
                                ),
                              ),
                            );
                          },
                        ),
                      ),
                    ),
                  ),
                  Spacer(),
                  // Capture button centered
                  GestureDetector(
                    onTap: captureImage,
                    child: Container(
                      width: 65,
                      height: 65,
                      decoration: BoxDecoration(
                        color: Colors.white,
                        shape: BoxShape.circle,
                        border: Border.all(color: Colors.black, width: 4),
                      ),
                      child: Icon(
                        Icons.camera_alt,
                        size: 28,
                        color: Colors.black,
                      ),
                    ),
                  ),

                  SizedBox(height: 20),
                ],
              ),
            ),
          ),
          Positioned(
            left: 20,
            top: 50,
            child: Container(
              width: width,
              child: Row(
                children: [
                  InkWell(
                    onTap: () {
                      Navigator.of(context).pop();
                    },
                    child: Container(
                      width: 55,
                      height: 55,
                      decoration: BoxDecoration(
                        color: red,
                        borderRadius: BorderRadius.circular(7),
                      ),
                      padding: EdgeInsets.all(15),
                      child: Image.asset(
                        "assets/images/cancel.png",
                        fit: BoxFit.fitHeight,
                      ),
                    ),
                  ),
                  Expanded(child: Container()),
                  InkWell(
                    onTap: () {
                      showHowToScanModal(context);
                    },
                    child: Container(
                      height: 40,
                      width: 40,
                      decoration: BoxDecoration(
                        color: Colors.black.withOpacity(0.5),
                        borderRadius: BorderRadius.circular(100),
                      ),
                      child: Center(
                        child: Text(
                          "I",
                          style: GoogleFonts.notoSansLao(
                            decoration: TextDecoration.none,
                            fontSize: 25,
                            height: 1.2,
                            fontWeight: FontWeight.w700,
                            color: background_color,
                          ),
                        ),
                      ),
                    ),
                  ),
                  SizedBox(width: 40),
                ],
              ),
            ),
          ),
          Positioned(
            bottom: 32.5,
            left: 25,
            child: InkWell(
              onTap: _switchCamera,
              child: Container(
                width: 55,
                height: 55,
                decoration: BoxDecoration(
                  color: Colors.black.withOpacity(0.5),
                  borderRadius: BorderRadius.circular(7),
                ),
                padding: EdgeInsets.all(15),
                child: Icon(
                  Icons.switch_camera,
                  color: Colors.white,
                  size: 28,
                ),
              ),
            ),
          ),
          Positioned(
            bottom: 32.5,
            right: 25,
            child: InkWell(
              onTap: () async {
                if (capturedImages.isEmpty) {
                  // Show a dialog if no images are captured
                  showNoImageDialog(context);
                } else {
                  // If images are captured, navigate to the MetaDataScreen
                  Navigator.of(context).push(
                    MaterialPageRoute(
                      builder: (context) {
                        return MetaDataScreen(capturedImages);
                      },
                    ),
                  );
                }
              },
              child: Container(
                width: width * 0.2,
                height: 40,
                decoration: BoxDecoration(
                  color: Colors.black.withOpacity(0.2),
                  borderRadius: BorderRadius.circular(5),
                ),
                child: Center(
                  child: Text(
                    "Next",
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
          ),
        ],
      ),
    );
  }

  void showHowToScanModal(BuildContext context) {
    showDialog(
      context: context,
      barrierDismissible: true,
      builder: (BuildContext context) {
        return Dialog(
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(20),
          ),
          backgroundColor: Colors.white,
          child: Padding(
            padding: const EdgeInsets.all(20.0),
            child: SingleChildScrollView(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  // Title
                  Text(
                    'How to Take a Scan',
                    style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
                    textAlign: TextAlign.center,
                  ),

                  SizedBox(height: 20),

                  // Instructions
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        '1. Hold the rear camera towards your mouth, preferably in front of a mirror.',
                      ),
                      SizedBox(height: 10),
                      Text(
                        '2. Having another person take the picture for you can help.',
                      ),
                      SizedBox(height: 10),
                      Text(
                        '3. Once the screen shows your mouth similar to the bottom image, press the camera button.',
                      ),
                    ],
                  ),

                  SizedBox(height: 20),

                  // Image
                  Image.asset(
                    'assets/images/mouth.png',
                    height: 200,
                    fit: BoxFit.contain,
                  ),

                  SizedBox(height: 20),

                  // Close button
                  SizedBox(
                    width: double.infinity,
                    child: ElevatedButton(
                      style: ElevatedButton.styleFrom(
                        backgroundColor: Colors.blue, // or your 'primary_blue'
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(30),
                        ),
                        padding: EdgeInsets.symmetric(vertical: 12),
                      ),
                      onPressed: () {
                        Navigator.of(context).pop();
                      },
                      child: Text(
                        'Close',
                        style: TextStyle(color: Colors.white, fontSize: 16),
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
        );
      },
    );
  }

  void showNoImageDialog(BuildContext context) {
    showDialog(
      context: context,
      barrierDismissible: true,
      builder: (BuildContext context) {
        return Dialog(
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(20),
          ),
          backgroundColor: Colors.white,
          child: Padding(
            padding: const EdgeInsets.all(20.0),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                // Title
                Text(
                  'No Image Captured!',
                  style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
                  textAlign: TextAlign.center,
                ),
                SizedBox(height: 20),

                // Message
                Text(
                  'Please capture an image before proceeding.',
                  textAlign: TextAlign.center,
                ),

                SizedBox(height: 20),

                // Close button
                SizedBox(
                  width: double.infinity,
                  child: ElevatedButton(
                    style: ElevatedButton.styleFrom(
                      backgroundColor: Colors.blue, // or your 'primary_blue'
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(30),
                      ),
                      padding: EdgeInsets.symmetric(vertical: 12),
                    ),
                    onPressed: () {
                      Navigator.of(context).pop();
                    },
                    child: Text(
                      'Close',
                      style: TextStyle(color: Colors.white, fontSize: 16),
                    ),
                  ),
                ),
              ],
            ),
          ),
        );
      },
    );
  }
}
