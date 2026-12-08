"""Local demonstration appointment manager; Python standard library only."""
import sqlite3, json
from pathlib import Path
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
DB = Path(__file__).with_name('appointments.db')
DOCTORS = ('Dr. Silva', 'Dr. Perera', 'Dr. Fernando')
STATUSES = ('Pending', 'Confirmed', 'Cancelled')
def connect():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    db.execute('CREATE TABLE IF NOT EXISTS appointments (id INTEGER PRIMARY KEY, patient TEXT NOT NULL, doctor TEXT NOT NULL, slot TEXT NOT NULL, status TEXT NOT NULL)')
    db.execute("CREATE UNIQUE INDEX IF NOT EXISTS active_slot ON appointments(doctor, slot) WHERE status != 'Cancelled'")
    return db

def save(data, ident=None):
    patient = str(data.get('patient','')).strip()
    doctor, status = data.get('doctor'), data.get('status')
    if not patient or len(patient)>100 or doctor not in DOCTORS or status not in STATUSES:
        raise ValueError('Enter a patient name, valid doctor and status.')
    try:
        dt = datetime.strptime(data.get('slot',''), '%Y-%m-%dT%H:%M')
    except (ValueError, TypeError):
        raise ValueError('Choose a valid date and time.')
    if status != 'Cancelled' and dt <= datetime.now():
        raise ValueError('Choose a future appointment.')
    slot = dt.strftime('%Y-%m-%dT%H:%M')
    db = connect()
    try:
        with db:
            if ident is None:
                return db.execute('INSERT INTO appointments(patient,doctor,slot,status) VALUES(?,?,?,?)',(patient,doctor,slot,status)).lastrowid
            if not db.execute('UPDATE appointments SET patient=?,doctor=?,slot=?,status=? WHERE id=?',(patient,doctor,slot,status,ident)).rowcount:
                raise ValueError('Appointment not found.')
            return ident
    except sqlite3.IntegrityError:
        raise ValueError('This doctor already has an appointment at that time.')
    finally:
        db.close()

def records():
    db=connect()
    try: return [dict(r) for r in db.execute('SELECT * FROM appointments ORDER BY slot,id')]
    finally: db.close()

def cancel(ident):
    db=connect()
    try:
        with db:
            if not db.execute("UPDATE appointments SET status='Cancelled' WHERE id=?",(ident,)).rowcount: raise ValueError('Appointment not found.')
    finally: db.close()

class Handler(BaseHTTPRequestHandler):
    def reply(self, data, status=200, mime='application/json'):
        body = json.dumps(data).encode() if mime=='application/json' else data
        self.send_response(status); self.send_header('Content-Type',mime); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if self.path=='/api/appointments': self.reply(records())
        elif self.path=='/': self.reply(Path(__file__).with_name('index.html').read_bytes(),mime='text/html; charset=utf-8')
        else: self.reply({'error':'Not found'},404)
    def do_POST(self):
        try:
            if self.headers.get_content_type()!='application/json': raise ValueError('JSON required.')
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=10000: raise ValueError('Invalid request size.')
            data=json.loads(self.rfile.read(length))
            if not isinstance(data,dict): raise ValueError('Invalid data.')
            if self.path=='/api/appointments': self.reply({'id':save(data)},201)
            elif self.path.startswith('/api/appointments/'):
                ident=int(self.path.split('/')[-1]); cancel(ident) if data.get('action')=='cancel' else save(data,ident); self.reply({'id':ident})
            else: self.reply({'error':'Not found'},404)
        except (ValueError,TypeError) as e: self.reply({'error':str(e)},400)

if __name__=='__main__':
    print('MediSchedule: http://127.0.0.1:8000 (Ctrl+C to stop)')
    ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
