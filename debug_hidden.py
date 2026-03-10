import requests
from bs4 import BeautifulSoup
import re

url = "https://forms.gle/VEQmFYHgMmLD12CFA"

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

print("Fetching form...")
response = requests.get(url, headers=headers, allow_redirects=True, timeout=10)
html = response.text

# Find hidden fields
soup = BeautifulSoup(html, 'html.parser')
hidden_inputs = soup.find_all('input', type='hidden')

print(f"\nFound {len(hidden_inputs)} hidden inputs:")
for inp in hidden_inputs[:10]:
    name = inp.get('name', '')
    value = inp.get('value', '')
    print(f"  {name}: {value[:50] if value else '(empty)'}")

# Find fbzx (form session token)
fbzx_match = re.search(r'"fbzx":"([^"]+)"', html)
if fbzx_match:
    print(f"\nFound fbzx token: {fbzx_match.group(1)}")

# Find other tokens
fvv_match = re.search(r'"fvv":"([^"]+)"', html)
if fvv_match:
    print(f"Found fvv: {fvv_match.group(1)}")

# Check form action
form_tag = soup.find('form')
if form_tag:
    action = form_tag.get('action', '')
    print(f"\nForm action: {action}")
