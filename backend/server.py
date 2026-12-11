from zeroconf import ServiceInfo, Zeroconf # mDNS for service discovery (Fancy words that mean "find me on the network")
import socket # Used for web-sockets (Real-time communication between server and client)
import os # Used for file reading
import cv2 # Used in backend to test converting raw image file to openCV image
import base64 # For encoding and decoding Base64
from flask import Flask # Flask for server framework
from flask_socketio import SocketIO, emit # Flask-SocketIO  and multi-threaded processing

from roi_segmentation import main  # Segmentation loop from roi_segmentation.py

app = Flask(__name__) # Flask app instance (Will be named backend)
socketio = SocketIO(app) # SocketIO instance (Multi-threaded processing)

'''
Advertise the server's location using mDNS (Client can search for client on local network)

Order of Operations
1. Create a Zeroconf instance to manage the mDNS service
2. Get the hostname and local IP address of the server
3. Create a ServiceInfo object with the service details
4. Register the service with Zeroconf to begin advertising

After these steps, the server will be advertising it's location to anyone that will listen. 
The client can then search for the server on the local network using the service name and type
This is useful for presentations and demonstrations where the server is not on a fixed IP address 
and frees up demonstators considering they no longer have to search for the server's IP address
'''
def start_mdns_service():
    zeroconf = Zeroconf()
    hostname = "localhost" 
    local_ip = socket.gethostbyname("localhost")
    service_info = ServiceInfo(
        "_http._tcp.local.",
        "SegmentationServer._http._tcp.local.",
        addresses=[socket.inet_aton(local_ip)],
        port=8080,
        properties={"description": "Image Segmentation Server"},
        server=f"{hostname}.local.",
    )
    zeroconf.register_service(service_info)
    print(f"mDNS service registered: {local_ip}:8080")
    return zeroconf

# Route to connect to the server (Web-socket)
@socketio.on('connect')
def handle_connect():
    print('Client connected')

# Route to disconnect from the server (Web-socket)
@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

'''
Route for client to upload a JPEG or JPG image for segmentation

Order of Operations
1. Verify that the image was uploaded and is in the correct format (JPEG or JPG) 
2. Decode the base64 image data and save it to "./temp_image.jpg"
3. Open the image using OpenCV
4. Process the image using the segmentation function
5. Encode the segmented image back to base64 and send it back to the client 

This allows for off-loading the segmentation processing to the server,
which allows for faster processing, less client-side battery drain, and improved UX

(For non-demonstration purposes, the backend should be using a queue, JWT authentication, and be GPU bound)
'''
@socketio.on('segment')
def handle_segment(data):
    if 'image' not in data:
        emit('error', {'message': 'No file provided'})
        return

    file_data = data['image']

    # Decode the Base64 image data
    try:
        image_bytes = base64.b64decode(file_data)
        temp_path = './temp_image.jpg'
        with open(temp_path, 'wb') as f:
            f.write(image_bytes)
    except Exception as e:
        emit('error', {'message': f'Failed to decode image: {str(e)}'})
        return

    # Open the image
    try:
        image = cv2.imread(temp_path)
        if image is None:
            raise ValueError("Invalid image format")
    except Exception as e:
        emit('error', {'message': f'Invalid image file: {str(e)}'})
        return

    # Process the image using the segmentation function
    try:
        # Assuming 'main' function now returns both cropped RGBA image and highlighted image
        cropped_rgba, highlighted_image = main(image)
        
        if cropped_rgba is None or highlighted_image is None:
            print("Segmentation error: No mouth found or image too saturated")
            emit('error', {'message': 'No mouth found or image too saturated'})
            return
        
        # Encode both images to Base64 for transmission
        _, cropped_buffer = cv2.imencode('.png', cropped_rgba)
        print("cropped buffer done")
        _, highlighted_buffer = cv2.imencode('.png', highlighted_image)
        print("highlighted buffer done")

        # Convert images to Base64
        cropped_base64 = base64.b64encode(cropped_buffer).decode('utf-8')
        highlighted_base64 = base64.b64encode(highlighted_buffer).decode('utf-8')

        # Emit both images
        emit('segmented_images', {
            'cropped_image': cropped_base64,
            'highlighted_image': highlighted_base64
        })
    except Exception as e:
        emit('error', {'message': f'Segmentation failed: {str(e)}'})
    finally:
        # Clean up the temporary file
        if os.path.exists(temp_path):
            os.remove(temp_path)


if __name__ == '__main__':
    # Start mDNS service
    zeroconf = start_mdns_service()

    try:
        # Run the Flask-SocketIO app on localhost:8080
        socketio.run(app, host='0.0.0.0', port=8080)
    finally:
        # Unregister mDNS service on shutdown (We don't want to mislead the client to connect to a dead server)
        zeroconf.close()