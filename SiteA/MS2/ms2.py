import os
from flask import Flask, jsonify
from peewee import *
from flask_restful import Resource, Api, reqparse 

app = Flask(__name__)
api = Api(app)

# ==========================================
# 1. KONFIGURASI DATABASE (ABSOLUTE PATH)
# ==========================================
# Ini untuk memastikan file DB selalu ditemukan, dari manapun terminal dijalankan.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Asumsi: File DB-A.db berada satu folder di atas file script ini ('../DB-A.db')
# Jika file DB ada di folder yang SAMA dengan script ini, hapus bagian '..'
DB_PATH = os.path.join(BASE_DIR, '..', 'DB-A.db') 

print(f"--- INFO: Menggunakan Database di: {DB_PATH} ---")
db = SqliteDatabase(DB_PATH) 

class BaseModel(Model):
    class Meta:
        database = db

class TBCarsWeb(BaseModel):
    carname = TextField()
    carbrand = TextField() 
    carmodel = TextField()
    carprice = TextField()
    description = TextField()

def create_tables():
    with db:
        db.create_tables([TBCarsWeb])

@app.route('/')
def index():
    return "Microservice Server Ready & Connected to DB"

# ==========================================
# 2. RESOURCE DEFINITIONS (LOGIKA API)
# ==========================================

# A. Resource untuk List Data & Create Data
class CAR_LIST(Resource):
    def get(self):
        # Mengambil semua data
        rows = TBCarsWeb.select()
        datas = []
        for row in rows:
            datas.append({
                'id': row.id,
                'carname': row.carname,
                'carbrand': row.carbrand,
                'carmodel': row.carmodel,
                'carprice': row.carprice,
                'description': row.description
            })
        return jsonify(datas)

    def post(self):
        # Menambah data baru
        parser = reqparse.RequestParser()
        parser.add_argument('carname'); parser.add_argument('carbrand')
        parser.add_argument('carmodel'); parser.add_argument('carprice')
        parser.add_argument('description')
        args = parser.parse_args()

        TBCarsWeb.create(
            carname=args['carname'], carbrand=args['carbrand'], 
            carmodel=args['carmodel'], carprice=args['carprice'], 
            description=args['description']
        )
        return jsonify({'status': 'success', 'message': 'Data berhasil disimpan'})

# B. Resource untuk Operasi Spesifik ID (Delete & Update)
class CAR_DETAIL(Resource):
    def delete(self, id):
        try:
            # Query Delete
            query = TBCarsWeb.delete().where(TBCarsWeb.id == id)
            rows_deleted = query.execute()
            
            if rows_deleted > 0:
                return jsonify({'status': 'success', 'message': f'Data ID {id} dihapus'})
            else:
                return jsonify({'status': 'error', 'message': 'Data tidak ditemukan'}), 404
        except Exception as e:
            return jsonify({'status': 'error', 'message': str(e)}), 500

    def put(self, id):
        try:
            parser = reqparse.RequestParser()
            parser.add_argument('carname'); parser.add_argument('carbrand')
            parser.add_argument('carmodel'); parser.add_argument('carprice')
            parser.add_argument('description')
            args = parser.parse_args()

            query = TBCarsWeb.update(
                carname=args['carname'], carbrand=args['carbrand'], 
                carmodel=args['carmodel'], carprice=args['carprice'], 
                description=args['description']
            ).where(TBCarsWeb.id == id)
            
            query.execute()
            return jsonify({'status': 'success', 'message': 'Data berhasil diupdate'})
        except Exception as e:
             return jsonify({'status': 'error', 'message': str(e)}), 500

# C. Resource untuk Pencarian (Search)
class CAR_SEARCH(Resource):
    def get(self, query):
        # Mencari data (Case Insensitive tergantung DB)
        rows = TBCarsWeb.select().where(
            (TBCarsWeb.carname.contains(query)) | 
            (TBCarsWeb.carbrand.contains(query)) | 
            (TBCarsWeb.carmodel.contains(query))
        )
        
        datas = []
        for row in rows:
            datas.append({
                'id': row.id,
                'carname': row.carname,
                'carbrand': row.carbrand,
                'carmodel': row.carmodel,
                'carprice': row.carprice,
                'description': row.description
            })
        return jsonify(datas)

# ==========================================
# 3. MAPPING URL (ROUTING)
# ==========================================
# Bagian ini menyambungkan URL Frontend dengan Class di atas.

# 1. Untuk Read All & Create (Frontend: SERVERS + '/cars')
api.add_resource(CAR_LIST, '/cars', endpoint='cars')

# 2. Untuk Search (Frontend: SERVERS + '/search/<keyword>')
api.add_resource(CAR_SEARCH, '/search/<string:query>', endpoint='search')

# 3. Untuk Delete (Frontend: SERVERS + '/delete/<id>')
api.add_resource(CAR_DETAIL, '/delete/<int:id>', endpoint='delete') 

# 4. Untuk Update (Frontend: SERVERS + '/cars/<id>')
# Kita gunakan Class yang sama (CAR_DETAIL) tapi dipanggil lewat URL berbeda untuk PUT
api.add_resource(CAR_DETAIL, '/cars/<int:id>', endpoint='update')

if __name__ == '__main__':
    create_tables()
    # Pastikan Port ini sesuai dengan yang ada di Dictionary SERVERS di Frontend
    # MS1 = 5051, MS2 = 5052, dst.
    app.run(host='0.0.0.0', port=5052, debug=True)