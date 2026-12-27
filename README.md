# WattWise — Smart Electricity Load Balancing & Power Optimization System

Full-stack Data Structures project. No login — project khulte hi dashboard.

## Run (no pip install needed)
```bash
cd wattwise-smart-electricity
python3 backend/server.py
```
Open http://localhost:8001

Backend: Python standard library HTTP server + SQLite (`backend/wattwise.db` auto-created with sample data).
Frontend: HTML, CSS, JavaScript in `frontend/`.

## Modules
- Dashboard — capacity, demand, running/deferred, priority chart
- Appliances — add / edit / delete / on-off (name, category, watts, priority, room, hours)
- Balancer — Priority Queue (binary heap) scheduling within available watts
- Search — Linear O(n) and Binary O(log n)
- Sorting — Bubble, Selection, Merge, Quick visualizer
- DSA Lab — Stack, Queue (Simple/Circular/Priority tabs), Implementation, Tree & Types, Traversal, Graph BFS/DFS, MST, Hashing, Infix/Prefix/Postfix, BST, Dijkstra
- Performance — live benchmarks
- Complexity — table with WattWise use
- Reports — CSV export and print
- About — developer Hassan Raza (BSAIMA-25-24), University of Layyah, project overview

## API
- `GET /api/health`, `GET /api/appliances`, `POST /api/appliances`
- `PUT/DELETE /api/appliances/:id`, `POST /api/appliances/:id/toggle`
- `GET /api/dashboard?capacity=5000`, `GET /api/balancer?capacity=5000`
- `GET /api/search?method=linear|binary&target=750`
- `GET /api/report.csv`, `POST /api/reset`

## Tests
```bash
python3 -m unittest discover backend/tests -v
```

University of Layyah · Department of Computer Science · CS-511 Data Structures
