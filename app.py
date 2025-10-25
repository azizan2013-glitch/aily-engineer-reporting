
from flask import Flask, render_template, request, redirect, url_for, send_file
import os
from datetime import datetime
import pandas as pd

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

users = {
    'engineer1': 'password1',
    'manager1': 'password2'
}

reports = []

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username in users and users[username] == password:
            return redirect(url_for('report', user=username))
        return "Login failed"
    return render_template('login.html')

@app.route('/report/<user>', methods=['GET', 'POST'])
def report(user):
    if request.method == 'POST':
        data = {
            'user': user,
            'date': request.form['date'],
            'site': request.form['site'],
            'status': request.form['status'],
            'progress': request.form['progress'],
            'issues': request.form['issues'],
            'materials': request.form['materials'],
            'manpower': request.form['manpower'],
            'photo': None
        }
        photo = request.files['photo']
        if photo:
            filename = f"{user}_{datetime.now().strftime('%Y%m%d%H%M%S')}_{photo.filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            photo.save(filepath)
            data['photo'] = filename
        reports.append(data)
        return "Report submitted successfully!"
    return render_template('report.html')

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    filtered_reports = reports
    if request.method == 'POST':
        date_filter = request.form.get('date')
        site_filter = request.form.get('site')
        if date_filter:
            filtered_reports = [r for r in filtered_reports if r['date'] == date_filter]
        if site_filter:
            filtered_reports = [r for r in filtered_reports if site_filter.lower() in r['site'].lower()]
    return render_template('dashboard.html', reports=filtered_reports)

@app.route('/export')
def export():
    df = pd.DataFrame(reports)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], 'reports_export.xlsx')
    df.to_excel(file_path, index=False)
    return send_file(file_path, as_attachment=True)

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return app.send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    app.run(debug=True)
