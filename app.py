from flask import Flask, render_template, request, jsonify, send_file
from datetime import datetime
import io
from PIL import Image, ImageDraw, ImageFont
import json
import os

app = Flask(__name__)

# In-memory storage (replace with database for production)
programs = {}
attendees = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/attendance')
def attendance():
    return render_template('attendance.html')

@app.route('/api/programs', methods=['GET', 'POST'])
def handle_programs():
    if request.method == 'POST':
        data = request.json
        program_id = str(len(programs) + 1)
        programs[program_id] = {
            'id': program_id,
            'name': data['name'],
            'date': data['date'],
            'created_at': datetime.now().isoformat()
        }
        attendees[program_id] = []
        return jsonify(programs[program_id])
    return jsonify(list(programs.values()))

@app.route('/api/programs/<program_id>/attendees', methods=['GET', 'POST'])
def handle_attendees(program_id):
    if request.method == 'POST':
        data = request.json
        attendee = {
            'id': str(len(attendees.get(program_id, [])) + 1),
            'name': data['name'],
            'email': data.get('email', ''),
            'checked_in': datetime.now().isoformat()
        }
        if program_id not in attendees:
            attendees[program_id] = []
        attendees[program_id].append(attendee)
        return jsonify(attendee)
    return jsonify(attendees.get(program_id, []))

@app.route('/api/certificate/<program_id>/<attendee_id>')
def generate_certificate(program_id, attendee_id):
    program = programs.get(program_id)
    attendee_list = attendees.get(program_id, [])
    attendee = next((a for a in attendee_list if a['id'] == attendee_id), None)
    
    if not program or not attendee:
        return jsonify({'error': 'Not found'}), 404
    
    # Create certificate image
    width, height = 1200, 800
    img = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(img)
    
    # Draw border
    border_color = '#2563eb'
    for i in range(10):
        draw.rectangle([i, i, width-i, height-i], outline=border_color)
    
    # Try to use a font, fallback to default
    try:
        title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 60)
        text_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 40)
        small_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30)
    except:
        title_font = ImageFont.load_default()
        text_font = ImageFont.load_default()
        small_font = ImageFont.load_default()
    
    # Add text
    draw.text((width/2, 150), "Certificate of Attendance", fill='black', 
              font=title_font, anchor="mm")
    draw.text((width/2, 250), "This is to certify that", fill='gray', 
              font=small_font, anchor="mm")
    draw.text((width/2, 350), attendee['name'], fill='#2563eb', 
              font=text_font, anchor="mm")
    draw.text((width/2, 450), f"attended the program", fill='gray', 
              font=small_font, anchor="mm")
    draw.text((width/2, 520), program['name'], fill='black', 
              font=text_font, anchor="mm")
    draw.text((width/2, 600), f"Date: {program['date']}", fill='gray', 
              font=small_font, anchor="mm")
    
    # Save to bytes
    img_io = io.BytesIO()
    img.save(img_io, 'PNG')
    img_io.seek(0)
    
    return send_file(img_io, mimetype='image/png', 
                     as_attachment=True, 
                     download_name=f"certificate_{attendee['name']}.png")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))