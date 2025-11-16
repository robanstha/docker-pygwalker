import pandas as pd
from flask import Flask, render_template, request, send_file, jsonify
import pygwalker as pyg
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['UPLOAD_FOLDER'] = '/tmp'

ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls', 'json', 'parquet'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/")
def index():
    return render_template('index.html')

@app.route("/upload", methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed. Allowed: csv, xlsx, xls, json, parquet'}), 400

    try:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # Read the file
        if filename.endswith('.xlsx') or filename.endswith('.xls'):
            df = pd.read_excel(filepath)
        elif filename.endswith('.json'):
            df = pd.read_json(filepath)
        elif filename.endswith('.parquet'):
            df = pd.read_parquet(filepath)
        else:
            df = pd.read_csv(filepath)

        # Create PyGWalker visualization and save to HTML
        # KEY FIX: Use to_html() directly to prevent browser auto-open
        chart = pyg.to_html(df)

        dashboard_path = os.path.join(os.getcwd(), 'dashboard.html')
        with open(dashboard_path, 'w', encoding='utf-8') as f:
            f.write(chart)

        return jsonify({'success': True, 'message': 'File uploaded and processed successfully'})

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route("/dashboard")
def serve_dashboard():
    dashboard_path = os.path.join(os.getcwd(), 'dashboard.html')
    if os.path.exists(dashboard_path):
        return send_file(dashboard_path)
    return jsonify({'error': 'No dashboard available. Please upload a file first.'}), 404

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"Starting server at http://0.0.0.0:{port} ...")
    app.run(host="0.0.0.0", port=port, debug=False)