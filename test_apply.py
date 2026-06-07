import requests
import io

# Yeni session aç
s = requests.post('http://127.0.0.1:8000/api/session').json()
sid = s['session_id']
print('Session:', sid)

# Test CSV yükle
csv_data = 'a,b,c\n1.0,2.0,3.0\n4.0,,6.0\n7.0,8.0,\n10.0,11.0,12.0\n'
r = requests.post(
    f'http://127.0.0.1:8000/api/session/{sid}/upload',
    files={'file': ('test.csv', io.BytesIO(csv_data.encode()), 'text/csv')}
)
print('Upload:', r.status_code)

# Yöntemleri test et
for mid in ['01', '03', '06', '09', '22']:
    r2 = requests.post(
        f'http://127.0.0.1:8000/api/session/{sid}/apply/{mid}',
        json={'params': {}}
    )
    if r2.ok:
        d = r2.json()
        print(f'Method {mid}: OK - filled={d.get("total_filled")}, remaining={d.get("remaining_missing")}')
    else:
        print(f'Method {mid}: ERROR {r2.status_code}', r2.text[:300])
