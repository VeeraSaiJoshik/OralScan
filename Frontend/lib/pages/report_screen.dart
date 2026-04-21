import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:oralscanv2/models/color_pallete.dart';

class ReportScreen extends StatefulWidget {
  const ReportScreen({super.key});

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
                  SizedBox(
                    width: 70,
                  ), 
                  Text(
                    "Report",
                    style: GoogleFonts.notoSansLao(
                      decoration: TextDecoration.none,
                      fontSize: 31, 
                      height: 1.2, 
                      fontWeight: FontWeight.w700, 
                      color: primary_black, 
                    ),
                  )
                ],
              ), 
              SizedBox(
                height: 15,
              ), 
              Container(
                width: width * 0.55,
                child: Image.asset(
                  "assets/images/oralcavity.png", 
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
              Container(
                width: width * 0.9, 
                child: Image.asset(
                  "assets/images/leukoplakia.png", 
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