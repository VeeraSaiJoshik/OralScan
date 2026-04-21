// ignore_for_file: curly_braces_in_flow_control_structures

import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:oralscanv2/models/color_pallete.dart';
import 'package:oralscanv2/models/diagnosis.dart';
import 'package:oralscanv2/models/screen.dart';
import 'package:oralscanv2/models/user.dart';
import 'package:intl/intl.dart';
import 'package:oralscanv2/pages/account_screen.dart';
import 'package:oralscanv2/pages/payment_screen.dart';
import 'package:oralscanv2/pages/reports_screen.dart';
import 'package:oralscanv2/pages/resources_screen.dart';
import 'package:oralscanv2/widgets/bottom_nav_bar.dart';
import 'package:oralscanv2/widgets/diagnosis_widget.dart';
import 'package:oralscanv2/widgets/accuracy_bar.dart';
import 'package:oralscanv2/widgets/colored_display.dart';

class HomeScreen extends StatefulWidget {
  User user_meta_data;
  HomeScreen({required this.user_meta_data});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  Screen currentScreen = Screen.Reports;

  void changeCurrentScreen(Screen newScreen) {
    setState(() {
      currentScreen = newScreen;
    });
  }

  Widget getCurrentScreen() {
    if(currentScreen == Screen.Reports)
      return ReportsScreen(user_meta_data: widget.user_meta_data);
    if (currentScreen == Screen.Resources)
      return ResourcesScreen();
    if (currentScreen == Screen.Payment)
      return PaymentScreen();
    return AccountScreen();
  }

  @override
  Widget build(BuildContext context) {
    double width = MediaQuery.of(context).size.width;
    double height = MediaQuery.of(context).size.height;

    return Scaffold(
      body: Stack(
        children: [
          Container(
            width: width, 
            height: height,
            color: background_color,
            padding: EdgeInsets.only(
              left: 15, 
              right: 15, 
              bottom: 15
            ),
            child: SafeArea(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Padding(
                    padding: EdgeInsets.symmetric(
                      horizontal: 7
                    ),
                    child: Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      crossAxisAlignment: CrossAxisAlignment.center,
                      children: [
                        Text(
                          "Hey ${widget.user_meta_data.firstName}!", 
                          style: GoogleFonts.notoSansLao(
                            fontSize: 30, 
                            height: 1.2,
                            fontWeight: FontWeight.w800
                          ),
                        ), 
                        Container(
                          height: 50, 
                          width: 50,
                          decoration: BoxDecoration(
                            borderRadius: BorderRadius.circular(8), 
                            border: Border.all(
                              color: primary_black, 
                              width: 4
                            )
                          ),
                          child: ClipRRect(
                            borderRadius: BorderRadius.circular(5),
                            child: Image.network(
                              widget.user_meta_data.photoUrl, 
                              fit: BoxFit.cover,
                            ),
                          )
                        )
                      ],
                    ),
                  ), 
                  getCurrentScreen()
                ],
              ),
            ),
          ),
          Positioned(
            bottom: 0, 
            left: 0,
            child: CustomBottomNavigationBar(
              currentScreen: currentScreen, 
              changeScreen: changeCurrentScreen,
            ),
          )
        ],
      ),
    );
  }
}