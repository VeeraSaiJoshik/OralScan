import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:oralscanios/main.dart';
import 'package:oralscanios/models/color_pallete.dart';
import 'package:oralscanios/models/diagnosis.dart';
import 'package:oralscanios/models/user.dart';
import 'package:oralscanios/pages/report_screen.dart';
import 'package:oralscanios/pages/report_screen_benign.dart';
import 'package:oralscanios/widgets/diagnosis_widget.dart';

class ReportsScreen extends StatefulWidget {
  User user_meta_data;
  ReportsScreen({super.key, required this.user_meta_data});

  @override
  State<ReportsScreen> createState() => _ReportsScreenState();
}

class _ReportsScreenState extends State<ReportsScreen> {
  @override
  Widget build(BuildContext context) {
    double width = MediaQuery.of(context).size.width;
    double height = MediaQuery.of(context).size.height;
    return SizedBox(
      width: width, 
      height: height * 0.8,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Padding(
            padding: EdgeInsets.only(
              left: 7, 
              top: 7
            ),
            child: Text(
              "Reports", 
              style: GoogleFonts.notoSansLao(
                fontSize: 23, 
                height: 1.2, 
                fontWeight: FontWeight.w700, 
                color: secondary_black
              ),
            ),
          ), 
          SizedBox(height: 10),
          Expanded(
            child: ListView(
              padding: EdgeInsets.zero, 
              children: user.diagnoses.map((Diagnosis diagnosis){
                return InkWell(
                  onTap: (){
                    Navigator.of(context).push(MaterialPageRoute(builder: (ctx){
                      if(diagnosis.inputImageURL == "") return ReportScreenBenign(highlightedImage: diagnosis.inputImage!, image: diagnosis.lesionImage!, confidence: diagnosis.confidence);
                      return ReportScreen(diagnosis.lesionAddress);
                    }));
                  },
                  child: Container(margin: EdgeInsets.only(bottom: 10), child:  DiagnosisWidget(metaData: diagnosis))
                );
              }).toList()
            ),
          )
        ],
      ),
    );
  }
}