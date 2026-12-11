import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:intl/intl.dart';
import 'package:oralscanios/models/color_pallete.dart';
import 'package:oralscanios/models/diagnosis.dart';
import 'package:oralscanios/widgets/accuracy_bar.dart';
import 'package:oralscanios/widgets/colored_display.dart';

class DiagnosisWidget extends StatefulWidget {
  Diagnosis metaData;
  
  DiagnosisWidget({super.key, required this.metaData});

  @override
  State<DiagnosisWidget> createState() => _DiagnosisWidgetState();
}

class _DiagnosisWidgetState extends State<DiagnosisWidget> {
  String formatDate(DateTime date){
    return "${DateFormat('EEEE').format(date)} ${date.month}/${date.day}/${date.year}";
  }

  @override
  Widget build(BuildContext context) {
    double width = MediaQuery.of(context).size.width;
    return Container(
      width: width,
      decoration: BoxDecoration(
        color: dark_gray, 
        borderRadius: BorderRadius.circular(5)
      ),
      padding: EdgeInsets.all(12),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            height: 110,
            width: 90,
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(5),
              border: Border.all(
                color: primary_black, 
                width: 3
              )
            ),
            child: ClipRRect(
              child: widget.metaData.inputImageURL == "" ? Image.memory(
                widget.metaData.inputImage!, 
                fit: BoxFit.cover,
              ) : Image.asset(
                widget.metaData.inputImageURL, 
                fit: BoxFit.cover,
              ),
            )
          ),
          SizedBox(width: 10),
          SizedBox(
            width: width - 80 - 24 - 50 ,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  formatDate(widget.metaData.date), 
                  style: GoogleFonts.notoSansLao(
                    height: 1,
                    fontSize: 20, 
                    color: primary_black, 
                    fontWeight: FontWeight.w700
                  ),
                ), 
                SizedBox(height: 1),
                Row(
                  children: [
                    AccuracyBar(width: 169, height: 10, accuracy: widget.metaData.confidence, progress_bar_color: green,),
                    SizedBox(
                      width: 5,
                    ),
                    Text(
                      "${widget.metaData.confidence}%", 
                      style: GoogleFonts.notoSansLao(
                        color: green, 
                        fontWeight: FontWeight.w700, 
                        fontSize: 15
                      ),
                    )
                  ],
                ), 
                SizedBox(height: 4),
                Row(
                  children: [
                    Expanded(
                      child: ColoredDisplay(
                        color: green,
                        text: "Benign",
                        count: widget.metaData.benignLesions
                      )
                    ),
                    SizedBox(width: 5,),
                    Expanded(
                      child: ColoredDisplay(
                        color: orange,
                        text: "Opmd",
                        count: widget.metaData.opmdLesions
                      )
                    ),
                    SizedBox(width: 5,),
                    Expanded(
                      child: ColoredDisplay(
                        color: red,
                        text: "Cancer",
                        count: widget.metaData.cancerousLesions
                      )
                    ),
                  ],
                )
              ],
            ),
          )
        ],
      ),
    );
  }
}