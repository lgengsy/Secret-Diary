
import os
import json
import base64
import uuid
from http.server import HTTPServer, SimpleHTTPRequestHandler

class DiaryHandler(SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/upload':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data)
                image_data = data.get('image')
                if not image_data:
                    self.send_response(400)
                    self.end_headers()
                    return

                # Handle base64 image
                header, encoded = image_data.split(",", 1)
                file_ext = header.split("/")[1].split(";")[0]
                if file_ext == 'jpeg': file_ext = 'jpg'
                
                filename = f"{uuid.uuid4().hex}.{file_ext}"
                filepath = os.path.join('images', filename)
                
                # Ensure images directory exists
                if not os.path.exists('images'):
                    os.makedirs('images')
                
                with open(filepath, "wb") as f:
                    f.write(base64.b64decode(encoded))
                
                response = {'url': f'images/{filename}'}
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(response).encode())
                
            except Exception as e:
                print(f"Error handling upload: {e}")
                self.send_response(500)
                self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

if __name__ == '__main__':
    port = 8000
    print(f"Starting server on port {port}...")
    server = HTTPServer(('0.0.0.0', port), DiaryHandler)
    server.serve_forever()
