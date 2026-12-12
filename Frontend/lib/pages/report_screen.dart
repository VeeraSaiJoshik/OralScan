import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:oralscanios/models/color_pallete.dart';

class ReportScreen extends StatefulWidget {
  String report;
  ReportScreen(this.report);

  @override
  State<ReportScreen> createState() => _ReportScreenState();
}

class _ReportScreenState extends State<ReportScreen> {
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
              Row(
                children: [
                  SizedBox(width: 10,),
                  InkWell(
                    onTap: (){
                      Navigator.of(context).pop();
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
              SizedBox(
                width: width * 0.55,
                child: Image.asset(
                  "assets/images/" + widget.report, 
                  fit: BoxFit.fitWidth,
                ),
              ),
              SizedBox(height: 10,),
              Row(
                mainAxisAlignment: MainAxisAlignment.start,
                children: [
                  SizedBox(width: 10,),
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
              SizedBox(
                width: width * 0.9, 
                child: Image.asset(
                  "assets/images/" + widget.report.replaceAll(".png", "_diagnosis.png"), 
                  fit: BoxFit.fitWidth,
                ),
              )
            ],
          ),
        ),
      ),
    );
  }
}