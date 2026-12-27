"""WattWise backend: Python standard library HTTP server + SQLite.
No pip install needed. Run: python3 backend/server.py  (port 8001)
"""
import csv, io, json, math, os, sqlite3
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from datastructures import balance, linear_search, binary_search

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND=os.path.join(ROOT,"frontend")
DB=os.environ.get("WATTWISE_DB",os.path.join(ROOT,"backend","wattwise.db"))
SAMPLE=[("Air Conditioner","Cooling",1500,"high","Bedroom",8),("Refrigerator","Kitchen",180,"critical","Kitchen",24),("Water Pump","Utility",750,"high","Utility",2),("Washing Machine","Laundry",500,"medium","Laundry",1.5),("LED Lights","Lighting",120,"critical","Whole Home",10),("Ceiling Fans","Cooling",300,"high","Rooms",12),("Electric Heater","Heating",2000,"low","Bedroom",4),("TV","Entertainment",150,"low","Lounge",5),("Computer","Study",350,"medium","Study",6),("Microwave","Kitchen",1200,"medium","Kitchen",0.5)]
PRIORITIES={"critical","high","medium","low"}

def db():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c

def init_db():
    with db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS appliances(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,category TEXT,watts REAL NOT NULL,priority TEXT,room TEXT,hours REAL,is_on INTEGER DEFAULT 1)""")
        if c.execute("SELECT COUNT(*) FROM appliances").fetchone()[0]==0:
            c.executemany("INSERT INTO appliances(name,category,watts,priority,room,hours) VALUES(?,?,?,?,?,?)",SAMPLE)

def rows():
    with db() as c: return [dict(r) for r in c.execute("SELECT * FROM appliances ORDER BY id")]

def as_number(value,field):
    """Return a finite float, or raise a user-facing ValueError."""
    if isinstance(value,bool) or value is None or (isinstance(value,str) and not value.strip()):
        raise ValueError(f"{field} must be a number")
    try:
        number=float(value)
    except (TypeError,ValueError):
        raise ValueError(f"{field} must be a number") from None
    if not math.isfinite(number):
        raise ValueError(f"{field} must be a finite number")
    return number

def appliance_values(data):
    """Validate an appliance payload and return values in DB column order."""
    if not isinstance(data,dict):
        raise ValueError("request body must be a JSON object")
    name=data.get("name")
    if not isinstance(name,str) or not name.strip():
        raise ValueError("name is required")
    if "watts" not in data:
        raise ValueError("watts is required")
    watts=as_number(data["watts"],"watts")
    if watts<=0:
        raise ValueError("watts must be greater than 0")
    hours=as_number(data.get("hours",1),"hours")
    if hours<0 or hours>24:
        raise ValueError("hours must be between 0 and 24")
    priority=str(data.get("priority","medium")).strip().lower()
    if priority not in PRIORITIES:
        raise ValueError("priority must be critical, high, medium, or low")
    category=data.get("category","General")
    room=data.get("room","Home")
    if not isinstance(category,str) or not isinstance(room,str):
        raise ValueError("category and room must be text")
    return (name.strip(),category.strip() or "General",watts,priority,room.strip() or "Home",hours)

def appliance_id(path):
    parts=path.strip("/").split("/")
    # /api/appliances/<id> or /api/appliances/<id>/toggle
    if len(parts) not in (3,4) or parts[:2]!=["api","appliances"]:
        raise ValueError("invalid appliance id")
    try:
        aid=int(parts[2])
    except ValueError:
        raise ValueError("appliance id must be a number") from None
    if aid<=0:
        raise ValueError("appliance id must be greater than 0")
    return aid

class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw): super().__init__(*a,directory=FRONTEND,**kw)
    def log_message(self,*a): pass
    def send_json(self,obj,code=200):
        body=json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    def body(self):
        try:
            n=int(self.headers.get("Content-Length",0))
        except ValueError:
            raise ValueError("invalid Content-Length") from None
        if n<0:
            raise ValueError("invalid Content-Length")
        raw=self.rfile.read(n) if n else b"{}"
        try:
            return json.loads(raw or b"{}")
        except (json.JSONDecodeError,UnicodeDecodeError):
            raise ValueError("request body must be valid JSON") from None
    def query_number(self,q,field,default):
        return as_number(q.get(field,[default])[0],field)
    def do_GET(self):
        try:
            u=urlparse(self.path); q=parse_qs(u.query)
            if u.path=="/api/health": return self.send_json({"status":"ok","app":"WattWise"})
            if u.path=="/api/appliances": return self.send_json(rows())
            if u.path in ("/api/dashboard","/api/balancer"):
                cap=self.query_number(q,"capacity",5000)
                if cap<0: raise ValueError("capacity must be 0 or greater")
                data=rows(); result=balance(data,cap)
                demand=sum(a["watts"] for a in data if a["is_on"])
                return self.send_json({**result,"demand":demand,"total_appliances":len(data),"active":sum(1 for a in data if a["is_on"])})
            if u.path=="/api/search":
                if "target" not in q: raise ValueError("target is required")
                target=self.query_number(q,"target",0)
                method=q.get("method",["linear"])[0].lower()
                if method not in ("linear","binary"):
                    raise ValueError("method must be linear or binary")
                values=[a["watts"] for a in rows()]
                fn=binary_search if method=="binary" else linear_search
                return self.send_json(fn(values,target))
            if u.path=="/api/report.csv":
                out=io.StringIO(); w=csv.writer(out); w.writerow(["Name","Category","Watts","Priority","Room","Hours","On"])
                for a in rows(): w.writerow([a["name"],a["category"],a["watts"],a["priority"],a["room"],a["hours"],a["is_on"]])
                body=out.getvalue().encode(); self.send_response(200); self.send_header("Content-Type","text/csv"); self.send_header("Content-Disposition","attachment; filename=wattwise-report.csv"); self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body); return
            if u.path.startswith("/api/"):
                return self.send_json({"error":"not found"},404)
            if u.path=="/": self.path="/index.html"
            return super().do_GET()
        except ValueError as e:
            return self.send_json({"error":str(e)},400)
    def do_POST(self):
        try:
            u=urlparse(self.path)
            if u.path=="/api/appliances":
                values=appliance_values(self.body())
                with db() as c:
                    cur=c.execute("INSERT INTO appliances(name,category,watts,priority,room,hours) VALUES(?,?,?,?,?,?)",values)
                return self.send_json({"id":cur.lastrowid},201)
            if u.path.startswith("/api/appliances/") and u.path.endswith("/toggle"):
                aid=appliance_id(u.path)
                with db() as c:
                    cur=c.execute("UPDATE appliances SET is_on=1-is_on WHERE id=?",(aid,))
                    if cur.rowcount==0:
                        return self.send_json({"error":"appliance not found"},404)
                return self.send_json({"ok":True})
            if u.path=="/api/reset":
                with db() as c: c.execute("DELETE FROM appliances"); c.executemany("INSERT INTO appliances(name,category,watts,priority,room,hours) VALUES(?,?,?,?,?,?)",SAMPLE)
                return self.send_json({"ok":True})
            return self.send_json({"error":"not found"},404)
        except ValueError as e:
            return self.send_json({"error":str(e)},400)
    def do_PUT(self):
        try:
            u=urlparse(self.path)
            if u.path.startswith("/api/appliances/"):
                aid=appliance_id(u.path); values=appliance_values(self.body())
                with db() as c:
                    cur=c.execute("UPDATE appliances SET name=?,category=?,watts=?,priority=?,room=?,hours=? WHERE id=?",(*values,aid))
                    if cur.rowcount==0:
                        return self.send_json({"error":"appliance not found"},404)
                return self.send_json({"ok":True})
            return self.send_json({"error":"not found"},404)
        except ValueError as e:
            return self.send_json({"error":str(e)},400)
    def do_DELETE(self):
        try:
            u=urlparse(self.path)
            if u.path.startswith("/api/appliances/"):
                aid=appliance_id(u.path)
                with db() as c:
                    cur=c.execute("DELETE FROM appliances WHERE id=?",(aid,))
                    if cur.rowcount==0:
                        return self.send_json({"error":"appliance not found"},404)
                return self.send_json({"ok":True})
            return self.send_json({"error":"not found"},404)
        except ValueError as e:
            return self.send_json({"error":str(e)},400)

if __name__=="__main__":
    init_db(); port=int(os.environ.get("PORT",8001)); print(f"WattWise running at http://localhost:{port}")
    ThreadingHTTPServer(("0.0.0.0",port),Handler).serve_forever()
