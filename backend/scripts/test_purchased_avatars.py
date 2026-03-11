import requests

base='http://127.0.0.1:5000'

r = requests.post(base+'/api/auth/login', json={'username':'demo','password':'demo123'})
print('login', r.status_code, r.text)
if r.status_code!=200:
    raise SystemExit(1)
token = r.json().get('token')
headers = {'Authorization': 'Bearer '+token}
resp = requests.get(base+'/api/users/purchased-avatars', headers=headers)
print('purchased', resp.status_code, resp.text)

# try shop list
shop = requests.get(base+'/api/game/shop/avatars')
print('shop', shop.status_code, shop.text)

# try purchase avatar 1
buy = requests.post(base+'/api/game/shop/avatars/1/purchase', headers=headers)
print('buy1', buy.status_code, buy.text)

# check purchased again
resp2 = requests.get(base+'/api/users/purchased-avatars', headers=headers)
print('purchased2', resp2.status_code, resp2.text)
