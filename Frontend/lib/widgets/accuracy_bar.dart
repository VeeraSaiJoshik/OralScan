import 'package:flutter/material.dart';

class AccuracyBar extends StatefulWidget {
  double width;
  double height;
  int accuracy;
  Color progress_bar_color;
  AccuracyBar({super.key, 
    required this.width, 
    required this.height,
    required this.accuracy, 
    required this.progress_bar_color
  });

  @override
  State<AccuracyBar> createState() => _AccuracyBarState();
}

class _AccuracyBarState extends State<AccuracyBar> {
  @override
  Widget build(BuildContext context) {
    return Stack(
      children: [
        Container(
          width: widget.width, 
          height: widget.height,
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(20), 
            color: Color(0xffD9D9D9)
          ),
        ), 
        Positioned(
          top: 0, 
          left: 0,
          child: Container(
            width: widget.width * widget.accuracy/100.0,
            height: widget.height,
            decoration: BoxDecoration(
              color: widget.progress_bar_color, 
              borderRadius: BorderRadius.circular(20)
            ),
          ),
        )
      ],
    );
  }
}