import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:oralscanios/models/color_pallete.dart';
import 'dart:typed_data' as typed;

import 'package:oralscanios/pages/home_screen.dart';

class ReportScreenBenign extends StatefulWidget {
  typed.Uint8List image;
  typed.Uint8List highlightedImage;
  int confidence;
  ReportScreenBenign({required this.highlightedImage, required this.image, required this.confidence});

  @override
  State<ReportScreenBenign> createState() => _ReportScreenBenignState();
}

class _ReportScreenBenignState extends State<ReportScreenBenign> {
  @override
  Widget build(BuildContext context) {
    double width = MediaQuery.of(context).size.width;
    double height = MediaQuery.of(context).size.height;
    return Scaffold(
      body: Container(
        width: width, 
        height: height,
        color: background_color,
        padding: EdgeInsets.symmetric(
          horizontal: 15
        ),
        child: SafeArea(
          child: Column(
            children: [
              SizedBox(height: 10,),
               Row(
                children: [
                  SizedBox(width: 10,),
                  InkWell(
                    onTap: () {
                      Navigator.of(context).pushAndRemoveUntil(
                        MaterialPageRoute(builder: (context) => HomeScreen()),
                        (Route<dynamic> route) => false, // Remove all previous routes
                      );
                    },
                    child: Container(
                      width: 55, 
                      height: 55,
                      decoration: BoxDecoration(
                        color: red, 
                        borderRadius: BorderRadius.circular(7)
                      ),
                      padding: EdgeInsets.all(15),
                      child: Image.asset(
                        "assets/images/cancel.png", 
                        fit: BoxFit.fitHeight,
                      ),
                    ),
                  ),
                  Expanded(child: SizedBox(),),
                  Text(
                    "Report",
                    style: GoogleFonts.notoSansLao(
                      decoration: TextDecoration.none,
                      fontSize: 31, 
                      height: 1.2, 
                      fontWeight: FontWeight.w700, 
                      color: primary_black, 
                    ),
                  ), 
                  Expanded(child: SizedBox()),
                  SizedBox(width: 55, height: 55,),
                  SizedBox(width: 10,)
                ],
              ), 
              SizedBox(
                height: 15,
              ), 
              Container(
                width: width * 0.7,
                child: Image.memory(widget.image, fit: BoxFit.fitWidth,)
              ),
              SizedBox(height: 10,),
              Row(
                mainAxisAlignment: MainAxisAlignment.start,
                children: [
                  SizedBox(width: 5,),
                  Text(
                    "Diagnosis",
                    textAlign: TextAlign.left,
                    style: GoogleFonts.notoSansLao(
                      decoration: TextDecoration.none,
                      fontSize: 25, 
                      height: 1.2, 
                      fontWeight: FontWeight.w700, 
                      color: primary_black, 
                    ),
                  )
                ],
              ), 
              SizedBox(height: 10,),
           
              NormalOralCavityWidget(confidence: widget.confidence,)
            ],
          ),
        ),
      ),
    );
  }
}

class NormalOralCavityWidget extends StatelessWidget {
  int confidence;
  NormalOralCavityWidget({required this.confidence});

  @override
  Widget build(BuildContext context) {
    double width = MediaQuery.of(context).size.width;
    double height = MediaQuery.of(context).size.height;
    return Container(
      width: width * 0.95,
      decoration: BoxDecoration(
        color: Color(0xffF1F1F1),
        borderRadius: BorderRadius.circular(5)
      ),
      padding: EdgeInsets.all(10),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            "Normal Oral Cavity", 
            style: GoogleFonts.notoSansLao(
              decoration: TextDecoration.none,
              fontSize: 18, 
              height: 1.2, 
              fontWeight: FontWeight.w700, 
              color: primary_black, 
            ),
          ), 
          Row(
            children: [
              Container(
                padding: EdgeInsets.all(5),
                decoration: BoxDecoration(
                  color: red, 
                  borderRadius: BorderRadius.circular(2.5)
                ),
                child: Text(
                  "Normal", 
                  maxLines: null,
                  style: GoogleFonts.notoSansLao(
                    decoration: TextDecoration.none,
                    fontSize: 10, 
                    height: 0.7, 
                    fontWeight: FontWeight.w600, 
                    color: background_color, 
                  ),
                )
              ), 
              SizedBox(width: 5,),
              PercentageBar(percentage: confidence/100.0, width: width * 0.72, height: 18,)
            ],
          ),
          SizedBox(
            height: 4,
          ),
          Text(
            "Your oral cavity looks healthy and shows no abnormal lesions. However, if you ever notice a firm, painless bump that bleeds easily, please consider re-scanning with OralScan or visiting a nearby dentist for a thorough intraoral examination.", 
            maxLines: null,
            style: GoogleFonts.notoSansLao(
              decoration: TextDecoration.none,
              fontSize: 12, 
              height: 1.2, 
              fontWeight: FontWeight.w600, 
              color: primary_black, 
            ),
          )
        ],
      ),
    );
  }
}

class PercentageBar extends StatelessWidget {
  final double percentage; // from 0.0 to 1.0
  final double width;
  final double height;
  final Color fillColor;
  final Color backgroundColor;

  const PercentageBar({
    Key? key,
    required this.percentage,
    required this.width,
    required this.height,
    this.fillColor = Colors.green,
    this.backgroundColor = const Color(0xFFE0E0E0),
  }) : super(key: key);

  @override
  Widget build(BuildContext context) {
    final clamped = percentage.clamp(0.0, 1.0);
    final fillWidth = width - 60; // leave room for the label on the right

    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Container(
          width: fillWidth,
          height: height,
          decoration: BoxDecoration(
            color: backgroundColor,
            borderRadius: BorderRadius.circular(5),
          ),
          child: Stack(
            children: [
              Container(
                width: fillWidth * clamped,
                height: height,
                decoration: BoxDecoration(
                  color: Color(0xff0BBF7D),
                  borderRadius: BorderRadius.circular(5),
                ),
              ),
            ],
          ),
        ),
        SizedBox(width: 4),
        Text(
          "${(clamped * 100).toStringAsFixed(1)}%",
          style: GoogleFonts.notoSansLao(
            fontSize: 15,
            color: Color(0xff0BBF7D),
            fontWeight: FontWeight.w700,
          ),
        ),
      ],
    );
  }
}
