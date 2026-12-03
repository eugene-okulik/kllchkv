from time import sleep

import requests


for i in range(1000):
    res = requests.get('https://www.apple.com')
    assert res.status_code == 200
    print(f'request status is 200 OK')
    print(f'request number {i}')
    sleep(2)
