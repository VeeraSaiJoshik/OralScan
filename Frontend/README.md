# OralScan mobile app

Flutter client for OralScan. It captures an intraoral photo, collects risk factors, sends the photo to the backend in [`../backend`](../backend) and shows the segmented result.

This is the latest version of the app (package `oralscanios`, October 2025). The earlier `oralscanv2` version (April 2025) is in the git history.

## Run it

1. Start the server: `cd ../backend && pip install -r requirements.txt && python server.py`. It needs the ROI model weights; see [`../weights`](../weights).
2. Set the server address in `lib/pages/meta_data.dart`. It is hard-coded to the LAN address used for demos (`http://172.20.10.2:8080`).
3. Run `flutter pub get`, then `flutter run` on a device with a camera.

## Prototype status

| Part | Status |
|---|---|
| Camera capture, risk-factor form, report history, resources | Working UI |
| Oral cavity segmentation and highlight | Live, from the backend model |
| Confidence percentage on new scans | Placeholder: a random value from 82 to 95 generated in `meta_data.dart` |
| Lesion counts on new scans | Placeholder: always 0 |
| Risk factors | Collected in the form, not sent to the server |
| Sample reports on the home screen | Hard-coded demo data in `lib/main.dart` |

The app is a research prototype. It is not a medical device and its output is not a diagnosis.

## Regional clinic list

`lib/pages/resources_screen.dart` lists clinics around Washington, DC. The Northwest Arkansas list from the previous build is kept in [`docs/clinics_nw_arkansas.md`](docs/clinics_nw_arkansas.md).
