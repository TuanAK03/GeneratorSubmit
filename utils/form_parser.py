import re
import requests
from bs4 import BeautifulSoup
from typing import Optional, Dict
import json

class GoogleFormParser:
    """
    Utility class để parse Google Form links và trích xuất thông tin
    """
    
    @staticmethod
    def extract_form_id(url: str) -> Optional[str]:
        """
        Trích xuất Form ID từ Google Form URL
        
        Hỗ trợ các format:
        - https://docs.google.com/forms/d/e/FORM_ID/viewform
        - https://docs.google.com/forms/d/FORM_ID/edit
        - https://forms.gle/SHORT_ID
        """
        # Pattern cho URL đầy đủ
        pattern1 = r'docs\.google\.com/forms/d/e/([a-zA-Z0-9_-]+)'
        pattern2 = r'docs\.google\.com/forms/d/([a-zA-Z0-9_-]+)'
        pattern3 = r'forms\.gle/([a-zA-Z0-9_-]+)'
        
        # Thử từng pattern
        for pattern in [pattern1, pattern2, pattern3]:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        return None
    
    @staticmethod
    def validate_form_url(url: str) -> bool:
        """
        Kiểm tra xem URL có phải là Google Form hợp lệ không
        """
        valid_patterns = [
            r'docs\.google\.com/forms',
            r'forms\.gle'
        ]
        
        for pattern in valid_patterns:
            if re.search(pattern, url):
                return True
        
        return False
    
    @staticmethod
    def parse_form_metadata(url: str) -> Dict:
        """
        Parse metadata từ Google Form (nếu có thể)
        
        Note: Google Forms có thể yêu cầu authentication, 
        nên function này có thể không lấy được đầy đủ thông tin
        """
        result = {
            'form_id': None,
            'form_title': None,
            'form_description': None,
            'total_questions': 0,
            'metadata': {}
        }
        
        # Extract Form ID
        form_id = GoogleFormParser.extract_form_id(url)
        if not form_id:
            return result
        
        result['form_id'] = form_id
        
        try:
            # Thử fetch form page
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Thử extract title từ các thẻ meta hoặc title
                title_tag = soup.find('title')
                if title_tag:
                    result['form_title'] = title_tag.text.strip()
                
                # Thử extract từ meta tags
                meta_title = soup.find('meta', property='og:title')
                if meta_title and meta_title.get('content'):
                    result['form_title'] = meta_title.get('content')
                
                meta_desc = soup.find('meta', property='og:description')
                if meta_desc and meta_desc.get('content'):
                    result['form_description'] = meta_desc.get('content')
                
                # Thử đếm số lượng câu hỏi (rough estimate)
                # Google Forms sử dụng data-params trong HTML
                questions = soup.find_all('div', {'role': 'listitem'})
                if questions:
                    result['total_questions'] = len(questions)
                
                # Lưu thêm metadata
                result['metadata'] = {
                    'parsed_successfully': True,
                    'url': url
                }
        
        except Exception as e:
            # Nếu không parse được, vẫn trả về form_id
            result['metadata'] = {
                'parsed_successfully': False,
                'error': str(e),
                'url': url
            }
        
        return result
    
    @staticmethod
    def get_form_info(url: str) -> Optional[Dict]:
        """
        Lấy thông tin đầy đủ từ Google Form URL
        """
        if not GoogleFormParser.validate_form_url(url):
            return None
        
        return GoogleFormParser.parse_form_metadata(url)


# Helper functions
def parse_google_form(url: str) -> Optional[Dict]:
    """Wrapper function để parse Google Form"""
    parser = GoogleFormParser()
    return parser.get_form_info(url)

def extract_form_id(url: str) -> Optional[str]:
    """Wrapper function để extract form ID"""
    return GoogleFormParser.extract_form_id(url)
