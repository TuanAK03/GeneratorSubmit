import requests
from bs4 import BeautifulSoup
import re

url = "https://forms.gle/VEQmFYHgMmLD12CFA"

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

print("Fetching form...")
response = requests.get(url, headers=headers, allow_redirects=True, timeout=10)
print(f"Status: {response.status_code}")
print(f"Final URL: {response.url}\n")

html = response.text

# Check for FB_PUBLIC_LOAD_DATA_
if 'FB_PUBLIC_LOAD_DATA_' in html:
    print("✓ Found FB_PUBLIC_LOAD_DATA_")
    
    # Try to extract it
    match = re.search(r'FB_PUBLIC_LOAD_DATA_\s*=\s*(\[.*?\]);', html, re.DOTALL)
    if match:
        print("✓ Regex matched!")
        data_str = match.group(1)
        print(f"Data length: {len(data_str)} chars")
        print(f"First 500 chars: {data_str[:500]}")
    else:
        print("✗ Regex didn't match")
        # Try to find the pattern manually
        idx = html.find('FB_PUBLIC_LOAD_DATA_')
        if idx >= 0:
            snippet = html[idx:idx+200]
            print(f"Found at position {idx}:")
            print(snippet)
else:
    print("✗ FB_PUBLIC_LOAD_DATA_ not found")
    
    # Check for alternative data containers
    if 'var FB_PUBLIC_LOAD_DATA_' in html:
        print("✓ Found 'var FB_PUBLIC_LOAD_DATA_'")
    
    # Save HTML snippet to check
    soup = BeautifulSoup(html, 'html.parser')
    scripts = soup.find_all('script')
    print(f"\nFound {len(scripts)} script tags")
    
    for i, script in enumerate(scripts[:5]):
        if script.string and len(script.string) > 100:
            print(f"\nScript {i+1} preview: {script.string[:200]}")
