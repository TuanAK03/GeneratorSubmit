"""
Script demo nhanh - Submit form 5 lần
Dùng để test nhanh tính năng bulk submit
"""
import requests
import json

def quick_test():
    print("\n🔥 QUICK TEST - 5 submissions, 0.5s delay\n")
    
    response = requests.post(
        "http://localhost:8000/api/bulk-submit",
        json={
            "form_url": "https://forms.gle/VEQmFYHgMmLD12CFA",
            "count": 5,
            "delay": 0.5
        },
        timeout=60
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ {result['successful']}/{result['total_requested']} thành công")
        print(f"⏱️  {result['total_time']}s")
        
        # Hiển thị sample answers
        if result['submissions']:
            first = result['submissions'][0]
            if first.get('answers'):
                print(f"\n📝 Câu trả lời mẫu:")
                for q, a in list(first['answers'].items())[:3]:
                    print(f"  • {q[:50]}... → {str(a)[:40]}...")
        return True
    else:
        print(f"❌ Lỗi: {response.text}")
        return False

if __name__ == "__main__":
    quick_test()
