import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:oralscanios/models/color_pallete.dart';

class ColoredDisplay extends StatelessWidget {
  Color color;
  String text;
  int count;

  ColoredDisplay({super.key, 
    required this.color,
    required this.text, 
    required this.count,
  });

  String getFormattedString(int number) {
    if(number < 10) return "0${number.toString()}";
    return number.toString();
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      height: 65,
      decoration: BoxDecoration(
        color: color, 
        borderRadius: BorderRadius.circular(5),
      ),
      padding: EdgeInsets.all(6),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            text, 
            style: GoogleFonts.notoSansLao(
              height: 1,
              color: background_color, 
              fontWeight: FontWeight.w800, 
              fontSize: 13
            )
          ), 
          Expanded(child: SizedBox(),),
          Center(
            child: Text(
              getFormattedString(count), 
              style: GoogleFonts.notoSansLao(
                height: 1, 
                color: background_color, 
                fontWeight: FontWeight.w700, 
                fontSize: 26
              ),
            ),
          ),
          Expanded(child: SizedBox(),),
        ],
      ),
    );
  }
}