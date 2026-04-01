import sqlite3
from pathlib import Path
DB = Path(__file__).resolve().parent.parent / 'db.sqlite3'
print('Using DB:', DB)
conn = sqlite3.connect(DB)
c = conn.cursor()
try:
    c.execute('SELECT id, name FROM authapp_restaurant')
    restaurants = c.fetchall()
    if not restaurants:
        print('No restaurants found in DB')
    for r in restaurants:
        rid, name = r
        c.execute('SELECT id, name, is_available FROM authapp_menuitem WHERE restaurant_id=?', (rid,))
        items = c.fetchall()
        print(f'\nRestaurant {rid}: {name} — {len(items)} items')
        for it in items:
            iid, iname, is_av = it
            print(f'  MenuItem id={iid} name="{iname}" available={is_av}')
except Exception as e:
    print('Error querying DB:', e)
finally:
    conn.close()
