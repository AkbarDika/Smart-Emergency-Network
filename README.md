# Smart Emergency Network (Simulation)

## Konsep
Sistem jaringan darurat terdistribusi menggunakan multi-node Python simulation.

## Fitur
- Multi Node Simulation (Node A-D)
- Distributed System (Socket Communication)
- Parallel Processing (ThreadPoolExecutor)
- Failover Node Selection
- Real-time Dashboard (Flask)

## Cara Menjalankan

### 1. Jalankan server
python server/server.py

### 2. Jalankan node (banyak terminal)
python nodes/node_a.py
python nodes/node_b.py
python nodes/node_c.py

### 3. Jalankan dashboard
python dashboard/app.py

## Endpoint
- /nodes → data node
- /status → status sistem