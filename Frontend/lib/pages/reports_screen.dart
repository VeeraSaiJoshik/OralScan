import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:oralscanv2/models/color_pallete.dart';
import 'package:oralscanv2/models/diagnosis.dart';
import 'package:oralscanv2/models/user.dart';
import 'package:oralscanv2/pages/report_screen.dart';
import 'package:oralscanv2/widgets/diagnosis_widget.dart';

class ReportsScreen extends StatefulWidget {
  User user_meta_data;
  ReportsScreen({required this.user_meta_data});

  @override
  State<ReportsScreen> createState() => _ReportsScreenState();
}

class _ReportsScreenState extends State<ReportsScreen> {
  @override
  Widget build(BuildContext context) {
    double width = MediaQuery.of(context).size.width;
    double height = MediaQuery.of(context).size.height;
    return Container(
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
              children: widget.user_meta_data.diagnoses.map((Diagnosis diagnosis){
                return InkWell(
                  onTap: (){
                    Navigator.of(context).push(MaterialPageRoute(builder: (ctx){
                      return ReportScreen();
                    }));
                  },
                  child: DiagnosisWidget(metaData: diagnosis)
                );
              }).toList()
            ),
          )
        ],
      ),
    );
  }
}