import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

class PaymentScreen extends StatefulWidget {
  const PaymentScreen({super.key});

  @override
  State<PaymentScreen> createState() => _PaymentScreenState();
}

class _PaymentScreenState extends State<PaymentScreen> {
  @override
  Widget build(BuildContext context) {
    double width = MediaQuery.of(context).size.width;
    double height = MediaQuery.of(context).size.height;
    return SizedBox(
      width: width, 
      height: height * 0.8,
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Container(
            height: height * 0.15, 
            child: Image.asset("./assets/images/image.png", fit: BoxFit.fitHeight,),
          ), 
          SizedBox(
            height: height * 0.03,
          ),
          Text(
            "Coming Soon", 
            style: GoogleFonts.notoSansLao(
              fontSize: 30, 
              height: 1.2,
              fontWeight: FontWeight.w800
            ),
          )
        ],
      ),
    );
  }
}