import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:url_launcher/url_launcher.dart';

// Example article list
final List<Map<String, String>> oralCancerResources = [
  {
    'title': 'Mouth Cancer Foundation – Self-Examination Guide',
    'description': 'Step-by-step visual guide for performing a self-exam to detect early signs of mouth cancer.',
    'url': 'https://www.mouthcancerfoundation.org/self-examination/',
    'image': 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSVsJLDbMdG4FvMHVm3rYraxelvo9Mn026ckw&s'
  },
  {
    'title': 'Bright Smile Avenue – Oral Cancer Self-Exam Instructions',
    'description': 'Infographic guide on how to perform a thorough oral cancer self-exam at home.',
    'url': 'https://www.brightsmileavenue.com/heres-how-to-do-an-oral-cancer-self-exam/',
    'image': 'https://www.brightsmileavenue.com/wp-content/uploads/2019/04/GetImage-1.ashx_.jpeg'
  },
  {
    'title': 'Verywell Health – What Does Mouth Cancer Look Like?',
    'description': 'Visual guide to identifying signs of mouth cancer, including images of common symptoms.',
    'url': 'https://www.verywellhealth.com/what-does-mouth-cancer-look-like-8600454',
    'image': 'https://www.verywellhealth.com/thmb/x85GICvg59xURhrrUroXjB3jYi4=/750x0/filters:no_upscale():max_bytes(150000):strip_icc():format(webp)/GettyImages-1561152588-c2bc53446b6943c2995f65f7774ceb6a.jpg'
  },
  {
    'title': 'TePe – Guide to Oral Cancer Self-Exam',
    'description': 'Detailed instructions on how to perform a monthly oral cancer self-exam, including necessary tools and steps.',
    'url': 'https://www.tepeusa.com/blogs/news/guide-to-oral-cancer-self-exam',
    'image': 'https://www.mouthcancerfoundation.org/wp-content/uploads/2023/07/mcf-self-check-facebook-instagram1.jpeg'
  },
  {
    'title': 'Delta Dental – Oral Cancer Screenings, Symptoms, and Prevention',
    'description': 'Overview of oral cancer symptoms, the importance of screenings, and prevention tips.',
    'url': 'https://www.deltadental.com/us/en/protect-my-smile/overall-health/oral-cancer/the-facts-about-oral-cancer-screenings-symptoms-and-prevention.html',
    'image': 'https://www.deltadental.com/content/dam/ddpa/us/en/articles/2023-content-articles/april/Couple-smiling-1600x522.png'
  },
  {
    'title': 'Mayo Clinic – Mouth Cancer Diagnosis and Treatment',
    'description': 'Detailed information on the diagnosis and treatment options for mouth cancer.',
    'url': 'https://www.mayoclinic.org/diseases-conditions/mouth-cancer/diagnosis-treatment/drc-20351002',
    'image': 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRdpMLJmZR8r2omq_jCc9Hhp8nc-iyKbUAKMA&s'
  },
  {
    'title': 'MD Anderson Cancer Center – Oral Cancer Diagnosis',
    'description': 'Information on diagnostic procedures for oral cancer, including biopsy and imaging tests.',
    'url': 'https://www.mdanderson.org/cancer-types/oral-cancer/oral-cancer-diagnosis.html',
    'image': 'https://www.mdanderson.org/etc.clientlibs/mda/clientlibs/mda-web/clientlib-site/resources/images/xmda-logo.png.pagespeed.ic.ciGH9dxNVR.webp'
  },
  {
    'title': 'Cleveland Clinic – Oral Cancer: Causes, Symptoms & Treatment',
    'description': 'Comprehensive guide on the causes, symptoms, and treatment options for oral cancer.',
    'url': 'https://my.clevelandclinic.org/health/diseases/11184-oral-cancer',
    'image': 'https://my.clevelandclinic.org/-/scassets/Images/org/health/articles/11184-oral-cancer'
  },
];

class ResourcesScreen extends StatefulWidget {
  const ResourcesScreen({super.key});

  @override
  State<ResourcesScreen> createState() => _ResourcesScreenState();
}

class _ResourcesScreenState extends State<ResourcesScreen> {
  @override
  Widget build(BuildContext context) {
    double width = MediaQuery.of(context).size.width;
    double height = MediaQuery.of(context).size.height;

    return SingleChildScrollView(
      child: SizedBox(
        width: width,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            SizedBox(height: 10),
            Container(
              width: width,
              decoration: BoxDecoration(
                color: Colors.grey.withOpacity(0.2),
                borderRadius: BorderRadius.circular(15),
              ),
              padding: EdgeInsets.all(10),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    "Clinical Services",
                    textAlign: TextAlign.left,
                    style: GoogleFonts.notoSansLao(
                      decoration: TextDecoration.none,
                      fontSize: 19,
                      height: 1.2,
                      fontWeight: FontWeight.w700,
                      color: Colors.black,
                    ),
                  ),
                  SizedBox(height: 5),
                  Container(
                    height: 120,
                    child: ListView(
                      scrollDirection: Axis.horizontal,
                      padding: EdgeInsets.zero,
                      children: const [
                        ImageCard(
                            address: "https://www.fairfaxcorner.com/media/v1/140/2025/02/Fairfax_Directory-Hero-1600x600-1.jpg",
                            name: "FairFax Corner"
                        ),
                        ImageCard(
                            address: "https://sa1s3optim.patientpop.com/assets/images/provider/photos/2411824.jpg", 
                            name: "K Street Dental"
                        ),
                        ImageCard(
                            address: "https://s3-media0.fl.yelpcdn.com/bphoto/CdCJTPu6LgMaPTSrXDIR_A/348s.jpg", 
                            name: "Springfield Dental Group"
                        ),
                        ImageCard(
                            address: "https://www.davidsondentaldc.com/assets/images/office-01.jpg", 
                            name: "Davidson Dental Associates"
                        ),
                        ImageCard(
                            address: "https://www.siranlidental.com/wp-content/uploads/2025/02/McLean-location-photo.jpg", 
                            name: "Siranli Dental"
                        ),
                        ImageCard(
                            address: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQm5J-l5i6fzw_vZkkZRUXMcnb8QAXy4duRtg&s", 
                            name: "Nova Surgicare"
                        ),
                        ImageCard(
                            address: "https://friendshipdentallab.com/wp-content/uploads/2023/11/friendship-outside.jpg", 
                            name: "Friendship Dentistry"
                        )
                      ]
                    ),
                  ),
                ],
              ),
            ),
            SizedBox(height: 10),
            Padding(
              padding: const EdgeInsets.only(left: 10),
              child: Text(
                "Articles",
                textAlign: TextAlign.left,
                style: GoogleFonts.notoSansLao(
                  decoration: TextDecoration.none,
                  fontSize: 21,
                  height: 1.2,
                  fontWeight: FontWeight.w700,
                  color: Colors.black,
                ),
              ),
            ),
            SizedBox(height: 10),
            Container(
              height: height * 0.55,
              child: ListView.builder(
                itemCount: oralCancerResources.length,
                shrinkWrap: true,
                itemBuilder: (context, index) {
                  final article = oralCancerResources[index];
                  return ArticleCard(
                    title: article['title']!,
                    description: article['description']!,
                    imageUrl: article['image']!,
                    url: article['url']!,
                  );
                },
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class ImageCard extends StatelessWidget {
  final String address;
  final String name;

  const ImageCard({
    Key? key,
    required this.address,
    required this.name,
  }) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return ClipRRect(
      borderRadius: BorderRadius.circular(5),
      child: Container(
        height: 120,
        width: 160,
        margin: EdgeInsets.only(
          right: 10
        ),
        child: Stack(
          children: [
            Image.network(
              address,
              height: 120,
              width: 160,
              fit: BoxFit.cover,
              errorBuilder: (context, error, stackTrace) {
                return Container(
                  color: Colors.grey.shade300,
                  child: Icon(Icons.broken_image, size: 40),
                );
              },
            ),
            Container(
              height: 120,
              width: 160,
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.bottomCenter,
                  end: Alignment.topCenter,
                  colors: [
                    Colors.black.withOpacity(0.7),
                    Colors.black.withOpacity(0.3),
                    Colors.transparent,
                  ],
                ),
              ),
            ),
            Positioned(
              bottom: 8,
              left: 8,
              right: 8,
              child: Text(
                name,
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
                softWrap: true,
                style: TextStyle(
                  color: Colors.white,
                  fontWeight: FontWeight.bold,
                  shadows: [
                    Shadow(
                      blurRadius: 3,
                      color: Colors.black,
                      offset: Offset(1, 1),
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class ArticleCard extends StatelessWidget {
  final String title;
  final String description;
  final String imageUrl;
  final String url;

  const ArticleCard({
    Key? key,
    required this.title,
    required this.description,
    required this.imageUrl,
    required this.url,
  }) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: (){
        _launchUrl(url);
      },
      child: Container(
        margin: EdgeInsets.only(bottom: 12),
        decoration: BoxDecoration(
          color: Colors.grey.withOpacity(0.1),
          borderRadius: BorderRadius.circular(15),
        ),
        padding: EdgeInsets.all(10),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            ClipRRect(
              borderRadius: BorderRadius.circular(12),
              child: Image.network(
                imageUrl,
                width: 100,
                height: 100,
                fit: BoxFit.cover,
                errorBuilder: (context, error, stackTrace) {
                  return Container(
                    width: 100,
                    height: 100,
                    color: Colors.grey.shade300,
                    child: Icon(Icons.broken_image, color: Colors.grey.shade700),
                  );
                },
              ),
            ),
            SizedBox(width: 10),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    title,
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: GoogleFonts.notoSansLao(
                      fontSize: 14,
                      fontWeight: FontWeight.w700,
                      height: 1.1,
                      color: Colors.black,
                    ),
                  ),
                  SizedBox(height: 3),
                  Text(
                    description,
                    style: GoogleFonts.notoSansLao(
                      fontSize: 13,
                      height: 1.05,
                      color: Colors.black87,
                    ),
                  ),
                 
                ],
              ),
            )
          ],
        ),
      ),
    );
  }

  void _launchUrl(String link) async {
    final uri = Uri.parse(link);
    if (!await launchUrl(uri, mode: LaunchMode.externalApplication)) {
      debugPrint("Could not launch $link");
    }
  }
}
