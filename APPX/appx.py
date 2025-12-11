from flask import Flask, render_template, request, redirect, url_for
import json, requests

app = Flask(__name__)

# --- KONFIGURASI SERVER ---
# Base URL bersih tanpa path tambahan
SERVERS = {
    'MS1': "http://localhost:5051", 
    'MS2': "http://localhost:5052",
    'MS3': "http://localhost:5053"
}

@app.route('/')
def masukkeindeks():
    # Mengambil data untuk Dashboard (MS1 & MS3)
    rows_dba = []
    rows_dbb = []
    
    try:
        # Request ke Endpoint List (/cars)
        req_ms1 = requests.get(SERVERS['MS1'] + '/cars')
        if req_ms1.status_code == 200:
            rows_dba = req_ms1.json()
    except:
        pass 

    try:
        req_ms3 = requests.get(SERVERS['MS3'] + '/cars')
        if req_ms3.status_code == 200:
            rows_dbb = req_ms3.json()
    except:
        pass

    return render_template('index.html', rows_dba=rows_dba, rows_dbb=rows_dbb)

# --- CREATE FEATURES ---
@app.route('/createcar/<ms>')
def createcar(ms):
    return render_template('createcar.html', servermana=ms)

@app.route('/savecar', methods=['POST'])
def savecar():
    ms = request.form['servermana']
    
    data = {
        "carname": request.form['carName'],
        "carbrand": request.form['carBrand'], 
        "carmodel": request.form['carModel'],
        "carprice": request.form['carPrice'], 
        "description": f"Input from APPX to {ms}"
    }
    
    # URL: http://localhost:5051/cars
    url = SERVERS.get(ms) + "/cars" 
    headers = {'Content-Type': 'application/json'}
    
    try:
        requests.post(url, data=json.dumps(data), headers=headers)
    except:
        print(f"Gagal menyimpan ke {ms}")
    
    return redirect(url_for('readcar', ms=ms))

# --- READ FEATURES ---
@app.route('/readcar/<ms>')
def readcar(ms):
    url = SERVERS.get(ms) + "/cars"
    rows = []
    
    if url:
        try:
            response = requests.get(url)
            if response.status_code == 200:
                rows = response.json()
        except:
            print(f"Error: Gagal koneksi ke {ms}")

    nama_db = 'DB-B' if ms == 'MS3' else 'DB-A'
    return render_template('readcar.html', rows=rows, servermana=ms, DB=nama_db)

# --- SEARCH FEATURES (Tetap Menggunakan Keyword) ---
@app.route('/searchcar/<ms>', methods=['GET', 'POST'])
def searchcar(ms):
    rows = []
    keyword = ""
    
    if request.method == 'POST':
        keyword = request.form['keyword']
        # URL: http://localhost:5051/search/avanza
        url = f"{SERVERS.get(ms)}/search/{keyword}"
        try:
            req = requests.get(url)
            if req.status_code == 200:
                rows = req.json()
        except:
            rows = []

    return render_template('searchcar.html', rows=rows, servermana=ms, keyword=keyword)

# --- UPDATE FEATURES (PERUBAHAN UTAMA: LIST LANGSUNG) ---
@app.route('/updatecar/<ms>')
def updatecar(ms):
    # Langsung ambil semua data (sama seperti Read)
    url = SERVERS.get(ms) + "/cars"
    rows = []
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            rows = response.json()
    except:
        rows = []

    # Render halaman updatecar.html yang baru (berisi tabel)
    return render_template('updatecar.html', rows=rows, servermana=ms)

# Route Membuka Form Edit
@app.route('/form_update/<ms>/<id>')
def form_update(ms, id):
    # Ambil data spesifik untuk mengisi form
    # Kita ambil semua lalu filter (untuk kompatibilitas maksimal)
    url = SERVERS.get(ms) + "/cars"
    target_car = None
    try:
        response = requests.get(url)
        all_data = response.json()
        # Mencari ID yang cocok
        target_car = next((item for item in all_data if str(item["id"]) == str(id)), None)
    except:
        target_car = None
            
    return render_template('form_update.html', row=target_car, servermana=ms)

# Route Simpan Perubahan
@app.route('/save_update', methods=['POST'])
def save_update():
    ms = request.form['servermana']
    id = request.form['id']
    
    data = {
        "carname": request.form['carName'],
        "carbrand": request.form['carBrand'], 
        "carmodel": request.form['carModel'],
        "carprice": request.form['carPrice'], 
        "description": request.form['description']
    }

    # URL: http://localhost:5051/cars/1
    url = f"{SERVERS.get(ms)}/cars/{id}"
    headers = {'Content-Type': 'application/json'}
    
    try:
        requests.put(url, data=json.dumps(data), headers=headers)
    except:
        print("Gagal update")
    
    # Kembali ke menu Update agar user bisa edit yang lain jika mau
    return redirect(url_for('updatecar', ms=ms))

# --- DELETE FEATURES (PERUBAHAN UTAMA: LIST LANGSUNG) ---
@app.route('/deletecar/<ms>')
def deletecar(ms):
    # Langsung ambil semua data
    url = SERVERS.get(ms) + "/cars"
    rows = []
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            rows = response.json()
    except:
        rows = []

    return render_template('deletecar.html', rows=rows, servermana=ms)

# Route Eksekusi Delete
@app.route('/delete_confirmation/<ms>/<id>', methods=['GET'])
def delete_confirmation(ms, id):
    # URL: http://localhost:5051/delete/1
    url_backend = f"{SERVERS.get(ms)}/delete/{id}"
    try:
        requests.delete(url_backend)
    except Exception as e:
        print(f"Gagal delete: {e}")

    # Kembali ke menu Delete agar list ter-refresh (data hilang)
    return redirect(url_for('deletecar', ms=ms))

if __name__ == '__main__':
    app.run(host='0.0.0.0', debug=True, port=5001)