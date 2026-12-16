import sqlite3,json,uuid
from datetime import datetime,timezone
class Store:
    def __init__(self,path):
        self.path=path
        with sqlite3.connect(path) as c:
            c.execute('CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, created TEXT, report TEXT)')
    def save(self,report):
        key=str(uuid.uuid4())
        with sqlite3.connect(self.path) as c:
            c.execute('INSERT INTO runs VALUES (?,?,?)',(key,datetime.now(timezone.utc).isoformat(),json.dumps(report,ensure_ascii=False)))
        return key
    def get(self,key):
        with sqlite3.connect(self.path) as c:
            row=c.execute('SELECT report FROM runs WHERE id=?',(key,)).fetchone()
        return json.loads(row[0]) if row else None
