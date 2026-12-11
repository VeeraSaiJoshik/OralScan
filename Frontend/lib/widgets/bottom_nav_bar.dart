import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:oralscanios/models/color_pallete.dart';
import 'package:oralscanios/models/screen.dart';
import 'package:oralscanios/pages/camera_screen.dart';

class CustomBottomNavigationBar extends StatefulWidget {
  Screen currentScreen;
  Function changeScreen;
  CustomBottomNavigationBar({super.key, required this.currentScreen, required this.changeScreen});

  @override
  State<CustomBottomNavigationBar> createState() => _CustomBottomNavigationBarState();
}

class _CustomBottomNavigationBarState extends State<CustomBottomNavigationBar> {
  @override
  Widget build(BuildContext context) {
    double width = MediaQuery.of(context).size.width;
    double height = MediaQuery.of(context).size.height;

    return Stack(
      children: [
        Container(
          width: width,
          height: 85,
          color: primary_blue,
          margin: EdgeInsets.only(
            top: 20
          ),
          padding: EdgeInsets.only(
            top: 10
          ),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.spaceEvenly,
            children: [
              InkWell(
                onTap: (){
                  widget.changeScreen(Screen.Reports);
                },
                child: PageIcon(
                  image: "reports",
                  title: "Reports",
                  selected: widget.currentScreen == Screen.Reports,
                ),
              ), 
              InkWell(
                onTap: (){
                  widget.changeScreen(Screen.Resources);
                },
                child: PageIcon(
                  image: "resources",
                  title: "Resources",
                  selected: widget.currentScreen == Screen.Resources,
                ),
              ),
              Container(width: 60),
              InkWell(
                onTap: (){
                  widget.changeScreen(Screen.Payment);
                },
                child: PageIcon(
                  image: "money",
                  title: "Payment",
                  selected: widget.currentScreen == Screen.Payment,
                ),
              ), 
              InkWell(
                onTap: (){
                  widget.changeScreen(Screen.Account);
                },
                child: PageIcon(
                  image: "account",
                  title: "Account",
                  selected: widget.currentScreen == Screen.Account
                ,),
              )
            ],
          ),
        ), 
        Positioned(
          left: (width - 60)/2,
          child: InkWell(
            onTap: (){
              Navigator.of(context).push(MaterialPageRoute(builder: (ctx){
                return CameraScreen();
              }));
            },
            child: FloatingButton(
              size : 60, 
              border: 10,
            ),
          )
        )
      ],
    );
  }
}

class FloatingButton extends StatelessWidget {
  double size;
  double border;
  FloatingButton({super.key, 
    required this.size, 
    required this.border
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      width: size, 
      height: size,
      decoration: BoxDecoration(
        color: background_color,
        borderRadius: BorderRadius.circular(10), 
      ),
      child: Center(
        child: Container(
          width: size - border,
          height: size - border, 
          decoration: BoxDecoration(
            color: primary_blue,
            borderRadius: BorderRadius.circular(5)
          ),
          padding: EdgeInsets.all(10),
          child: Center(
            child: FittedBox(
              fit: BoxFit.fitHeight, 
              child: ImageIcon(
                AssetImage("assets/images/add.png"), 
                color: background_color,
              ),
            )
          ),
        ),
      ),
    );
  }
}

class PageIcon extends StatefulWidget {
  String image;
  String title;
  bool selected;
  PageIcon({super.key, required this.title, required this.image,this.selected = true});

  @override
  State<PageIcon> createState() => _PageIconState();
}

class _PageIconState extends State<PageIcon> {
  @override
  Widget build(BuildContext context) {
    return Container(
      child: Column(
        children: [
          SizedBox(
            height: 30,
            child: ImageIcon(
              AssetImage("assets/images/${widget.image}.png"), 
              color: !widget.selected ? background_color : Color(0xff192A51),
            ),
          ),
          SizedBox(height: 2,),
          Text(
            widget.title, 
            style: GoogleFonts.notoSansLao(
              color: !widget.selected ? background_color : Color(0xff192A51), 
              fontSize: 10, 
              fontWeight: FontWeight.w700
            ),
          )
        ],
      ),
    );
  }
}