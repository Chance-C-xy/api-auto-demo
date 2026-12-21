import requests
from common.request_util import send_request

url = "http://127.0.0.1:8000/api/login/"

payload = {
  "username": "superadmin",
  "password": "a66abb5684c45962d887564f08346e8d",
  "captcha":""
}
headers = {
  'Content-Type': 'application/json'
}

response = requests.request("POST", url, headers=headers, json=payload)

# print(response.text)

res = send_request("POST","/api/login/",headers,payload)
print(res.json())

