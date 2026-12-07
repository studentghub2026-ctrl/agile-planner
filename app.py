"""Локальный Agile-планировщик. Python 3.11+, стандартная библиотека."""
import csv, io, json, os, sqlite3
from datetime import date
from pathlib import Path
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
DB = Path(os.getenv('AGILE_DB', str(ROOT / 'data' / 'planner.sqlite3')))

@contextmanager
def database(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys=ON')
    conn.executescript((ROOT / 'schema.sql').read_text(encoding='utf-8'))
    try:
        with conn:
            yield conn
    finally:
        conn.close()

class Planner:
    def __init__(self, path=DB):
        self.path = path

    @staticmethod
    def text(value, limit, required=True):
        if not isinstance(value, str) or len(value.strip()) > limit or (required and not value.strip()):
            raise ValueError('Проверьте длину текстового поля')
        return value.strip()

    @staticmethod
    def day(value):
        if not isinstance(value, str):
            raise ValueError('Неверная дата')
        result = date.fromisoformat(value).isoformat()
        if result != value:
            raise ValueError('Формат даты: ГГГГ-ММ-ДД')
        return result

    def snapshot(self):
        with database(self.path) as c:
            return {key: [dict(r) for r in c.execute(sql)] for key, sql in {
                'tasks': 'SELECT * FROM task ORDER BY CASE priority WHEN \'high\' THEN 0 WHEN \'normal\' THEN 1 ELSE 2 END, due_date IS NULL, due_date, id',
                'sprints': 'SELECT * FROM sprint ORDER BY id DESC',
                'reviews': 'SELECT * FROM review ORDER BY id DESC'}.items()}

    def create_task(self, data):
        title = self.text(data.get('title'), 120)
        desc = self.text(data.get('description', ''), 2000, False)
        priority = data.get('priority', 'normal')
        estimate = data.get('estimate', 30)
        due = self.day(data['due_date']) if data.get('due_date') else None
        if priority not in ('low','normal','high') or type(estimate) is not int or not 1 <= estimate <= 4800:
            raise ValueError('Проверьте приоритет и оценку (1–4800 минут)')
        with database(self.path) as c:
            return c.execute('INSERT INTO task(title,description,priority,due_date,estimate,status) VALUES(?,?,?,?,?,?)', (title,desc,priority,due,estimate,'backlog')).lastrowid

    def start_sprint(self, data):
        title = self.text(data.get('title'), 120)
        start, end = self.day(data.get('start_date')), self.day(data.get('end_date'))
        if start > end:
            raise ValueError('Дата окончания раньше начала')
        with database(self.path) as c:
            if c.execute("SELECT 1 FROM sprint WHERE state='active'").fetchone():
                raise ValueError('Сначала завершите текущий спринт')
            return c.execute('INSERT INTO sprint(title,start_date,end_date) VALUES(?,?,?)', (title,start,end)).lastrowid

    def move_task(self, task_id, target):
        transitions = {'backlog': {'todo'}, 'todo': {'backlog','doing'}, 'doing': {'todo','done'}, 'done': {'doing'}}
        with database(self.path) as c:
            task = c.execute('SELECT * FROM task WHERE id=?',(task_id,)).fetchone()
            if not task or target not in transitions[task['status']]:
                raise ValueError('Недопустимый переход')
            sprint = c.execute("SELECT id FROM sprint WHERE state='active'").fetchone()
            if not sprint or (task['sprint_id'] is not None and task['sprint_id'] != sprint['id']):
                raise ValueError('Нужен активный спринт; архив закрыт для изменений')
            if target == 'doing' and c.execute("SELECT COUNT(*) FROM task WHERE sprint_id=? AND status='doing'",(sprint['id'],)).fetchone()[0] >= 3:
                raise ValueError('Лимит: не более трех задач в работе')
            sid = None if target == 'backlog' else sprint['id']
            c.execute("UPDATE task SET status=?,sprint_id=?,completed_at=CASE WHEN ?='done' THEN CURRENT_TIMESTAMP ELSE NULL END WHERE id=?",(target,sid,target,task_id))

    def close_sprint(self, note):
        note = self.text(note, 2000)
        with database(self.path) as c:
            sprint = c.execute("SELECT id FROM sprint WHERE state='active'").fetchone()
            if not sprint:
                raise ValueError('Нет активного спринта')
            sid = sprint['id']
            total, done = c.execute("SELECT COUNT(*), COALESCE(SUM(status='done'),0) FROM task WHERE sprint_id=?",(sid,)).fetchone()
            c.execute('INSERT INTO review(sprint_id,note,total,done) VALUES(?,?,?,?)',(sid,note,total,done))
            c.execute("UPDATE task SET status='backlog',sprint_id=NULL,completed_at=NULL WHERE sprint_id=? AND status<>'done'",(sid,))
            c.execute("UPDATE sprint SET state='closed' WHERE id=?",(sid,))

    def export_csv(self):
        output = io.StringIO()
        fields = ['id','title','description','priority','due_date','estimate','status','sprint_id','created_at','completed_at']
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        for row in self.snapshot()['tasks']:
            # Защита от формул в электронных таблицах.
            writer.writerow({k: "'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@','\t','\r')) else v for k,v in row.items()})
        return output.getvalue().encode('utf-8-sig')

class Handler(BaseHTTPRequestHandler):
    planner = Planner()
    def send(self, payload, content_type='application/json; charset=utf-8', status=200, attachment=None):
        if not isinstance(payload, bytes):
            payload = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(payload)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'")
        if attachment:
            self.send_header('Content-Disposition', f'attachment; filename="{attachment}"')
        self.end_headers()
        self.wfile.write(payload)

    def allowed(self):
        host = self.headers.get('Host','')
        expected = f'127.0.0.1:{self.server.server_port}'
        return host == expected and self.headers.get('Origin',f'http://{expected}') == f'http://{expected}'

    def do_GET(self):
        if not self.allowed():
            return self.send({'error':'Недопустимый источник'},status=403)
        path = urlsplit(self.path).path
        if path == '/api/state':
            return self.send(self.planner.snapshot())
        if path == '/api/export.csv':
            return self.send(self.planner.export_csv(),'text/csv; charset=utf-8',attachment='tasks.csv')
        files = {'/':('index.html','text/html'),'/style.css':('style.css','text/css'),'/ui.js':('ui.js','application/javascript')}
        if path in files:
            name, mime = files[path]
            return self.send((ROOT/'static'/name).read_bytes(),mime+'; charset=utf-8')
        self.send({'error':'Не найдено'},status=404)

    def do_POST(self):
        if not self.allowed():
            return self.send({'error':'Недопустимый источник'},status=403)
        try:
            size = int(self.headers.get('Content-Length',0))
            if self.headers.get_content_type() != 'application/json' or not 0 < size <= 16384:
                raise ValueError('Требуется JSON до 16 КБ')
            data = json.loads(self.rfile.read(size))
            if not isinstance(data,dict):
                raise ValueError('Требуется JSON-объект')
            path = urlsplit(self.path).path
            if path == '/api/tasks': self.planner.create_task(data)
            elif path == '/api/sprints': self.planner.start_sprint(data)
            elif path == '/api/move': self.planner.move_task(int(data['id']), data['status'])
            elif path == '/api/close': self.planner.close_sprint(data.get('note'))
            else: return self.send({'error':'Не найдено'},status=404)
            self.send(self.planner.snapshot())
        except (ValueError, TypeError, KeyError, sqlite3.IntegrityError) as exc:
            self.send({'error':str(exc)},status=400)

if __name__ == '__main__':
    port = int(os.getenv('AGILE_PORT','8765'))
    with HTTPServer(('127.0.0.1',port), Handler) as server:
        print(f'Откройте http://127.0.0.1:{port}', flush=True)
        server.serve_forever()
