import re
import requests
from bs4 import BeautifulSoup
from typing import Dict, List, Optional
import json
import random
from datetime import datetime
from .ai_answer_generator import AIAnswerGenerator

class GoogleFormAutoFiller:
    """
    Tự động điền và submit Google Forms với AI-powered answers
    """
    
    # Initialize AI answer generator (class level)
    _ai_generator = None
    
    @classmethod
    def get_ai_generator(cls):
        """Lazy load AI generator"""
        if cls._ai_generator is None:
            cls._ai_generator = AIAnswerGenerator()
        return cls._ai_generator
    
    @staticmethod
    def extract_form_data(url: str) -> Dict:
        """
        Trích xuất tất cả thông tin form bao gồm câu hỏi và entry IDs
        """
        result = {
            'success': False,
            'form_id': None,
            'title': None,
            'description': None,
            'questions': [],
'submit_url': None,
            'viewform_url': None,  # Store the expanded URL
            'hidden_fields': {},
            'error': None
        }
        
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
            
            # Đảm bảo URL là viewform
            if '/edit' in url:
                url = url.replace('/edit', '/viewform')
            elif 'forms.gle' in url:
                # Expand shortened URL
                response = requests.get(url, headers=headers, allow_redirects=True, timeout=10)
                url = response.url
            
            # Ensure viewform
            if '/edit' in url:
                url = url.replace('/edit', '/viewform')
            elif '/formResponse' in url:
                url = url.replace('/formResponse', '/viewform')
            
            # Store the expanded viewform URL
            result['viewform_url'] = url
            
            # Fetch form HTML
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code != 200:
                result['error'] = f"Cannot access form (status {response.status_code})"
                return result
            
            html_content = response.text
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Extract form ID
            form_id_match = re.search(r'docs\.google\.com/forms/d/e/([^/]+)', url)
            if not form_id_match:
                form_id_match = re.search(r'forms/d/([^/]+)', url)
            
            if form_id_match:
                result['form_id'] = form_id_match.group(1)
            
            # Extract title
            title_tag = soup.find('title')
            if title_tag:
                result['title'] = title_tag.text.strip()
            
            # Parse form data từ JavaScript
            # Google Forms nhúng data trong FB_PUBLIC_LOAD_DATA_
            # Try different regex patterns
            fb_data_match = re.search(r'FB_PUBLIC_LOAD_DATA_\s*=\s*(\[.+?\]);(?=\s*var)', html_content, re.DOTALL)
            
            if not fb_data_match:
                fb_data_match = re.search(r'FB_PUBLIC_LOAD_DATA_\s*=\s*(\[.+\]);', html_content, re.DOTALL)
            
            if fb_data_match:
                try:
                    # Parse JSON data
                    json_str = fb_data_match.group(1)
                    form_data = json.loads(json_str)
                    
                    # Structure: [null, [description, [[questions]], ...]]
                    # Questions are in form_data[1][1]
                    if len(form_data) > 1 and isinstance(form_data[1], list) and len(form_data[1]) > 1:
                        # Extract description
                        if form_data[1][0]:
                            result['description'] = form_data[1][0]
                        
                        questions_data = form_data[1][1]
                        
                        if not isinstance(questions_data, list):
                            result['error'] = 'Questions data is not a list'
                            return result
                        
                        for q_data in questions_data:
                            if not q_data or not isinstance(q_data, list) or len(q_data) < 4:
                                continue
                            
                            # Safely extract question data
                            question_id = None
                            entry_id = None
                            required = False
                            
                            # q_data structure: [question_id, "text", null, type, [[entry_id, options, required]], ...]
                            if len(q_data) > 4 and isinstance(q_data[4], list) and len(q_data[4]) > 0:
                                entry_data = q_data[4][0]
                                if isinstance(entry_data, list) and len(entry_data) > 0:
                                    question_id = entry_data[0]
                                    entry_id = f"entry.{entry_data[0]}"
                                    
                                    # Check if required (usually at index 2)
                                    if len(entry_data) > 2:
                                        required = entry_data[2] == 1
                            
                            question = {
                                'question_id': question_id,
                                'entry_id': entry_id,
                                'question_text': q_data[1] if len(q_data) > 1 else None,
                                'type': GoogleFormAutoFiller._get_question_type(q_data),
                                'required': required,
                                'options': []
                            }
                            
                            # Extract options for multiple choice/checkbox questions
                            if len(q_data) > 4 and isinstance(q_data[4], list) and len(q_data[4]) > 0:
                                entry_data = q_data[4][0]
                                if isinstance(entry_data, list) and len(entry_data) > 1 and entry_data[1]:
                                    options_data = entry_data[1]
                                    if isinstance(options_data, list):
                                        for opt in options_data:
                                            if opt and isinstance(opt, list) and len(opt) > 0:
                                                question['options'].append(opt[0])
                            
                            result['questions'].append(question)
                
                except json.JSONDecodeError as e:
                    result['error'] = f"JSON parse error: {str(e)}"
            
            # Tạo submit URL
            if result['form_id']:
                result['submit_url'] = f"https://docs.google.com/forms/d/e/{result['form_id']}/formResponse"
            
            # Extract hidden fields (required by Google Forms)
            hidden_inputs = soup.find_all('input', type='hidden')
            for inp in hidden_inputs:
                name = inp.get('name', '')
                value = inp.get('value', '')
                if name:  # Only add if name exists
                    result['hidden_fields'][name] = value
            
            # Extract fbzx token from JSON data if not in hidden fields
            if 'fbzx' not in result['hidden_fields']:
                fbzx_match = re.search(r'"fbzx":"([^"]+)"', html_content)
                if fbzx_match:
                    result['hidden_fields']['fbzx'] = fbzx_match.group(1)
            
            result['success'] = len(result['questions']) > 0
            
        except Exception as e:
            result['error'] = str(e)
        
        return result
    
    @staticmethod
    def _get_question_type(q_data) -> str:
        """
        Xác định loại câu hỏi từ form data
        """
        try:
            if len(q_data) < 4:
                return 'unknown'
            
            type_code = q_data[3]
            
            # Google Forms question type codes
            type_mapping = {
                0: 'short_answer',      # Short answer
                1: 'paragraph',         # Paragraph
                2: 'multiple_choice',   # Multiple choice
                3: 'dropdown',          # Dropdown
                4: 'checkbox',          # Checkboxes
                5: 'linear_scale',      # Linear scale
                7: 'grid',             # Multiple choice grid
                9: 'date',             # Date
                10: 'time'             # Time
            }
            
            return type_mapping.get(type_code, 'unknown')
        except:
            return 'unknown'
    
    @staticmethod
    def generate_answer(question: Dict) -> str:
        """
        Sinh câu trả lời tự động sử dụng AI (Google Gemini) với fallback
        LUÔN trả về answer, không bao giờ None
        """
        try:
            # Get AI generator
            ai_gen = GoogleFormAutoFiller.get_ai_generator()
            
            # Use AI to generate answer (with retry and random fallback built-in)
            q_text = question.get('question_text', '')
            q_type = question['type']
            options = question.get('options', [])
            
            ai_answer = ai_gen.generate_answer_with_ai(q_text, q_type, options)
            
            # If AI not configured or failed, use random generation (no hard-code)
            if ai_answer is None:
                print(f"[INFO] AI not available, using random generation for: {q_text[:50]}...")
                return ai_gen._generate_random_answer(q_text, q_type, options)
            
            return ai_answer
            
        except Exception as e:
            # Log error and use random generation (no hard-code)
            print(f"[ERROR] Answer generation failed: {str(e)}")
            ai_gen = GoogleFormAutoFiller.get_ai_generator()
            return ai_gen._generate_random_answer(question.get('question_text', ''), 
                                                  question['type'], 
                                                  question.get('options', []))
    
    @staticmethod
    def auto_submit_form(url: str, custom_answers: Optional[Dict] = None) -> Dict:
        """
        Tự động điền và submit form
        
        Args:
            url: Google Form URL
            custom_answers: Dict mapping entry_id -> answer (optional)
        
        Returns:
            Dict với kết quả submit
        """
        result = {
            'success': False,
            'message': '',
            'submitted_answers': {},
            'response_url': None,
            'status_code': 0
        }
        
        # Extract form data
        form_info = GoogleFormAutoFiller.extract_form_data(url)
        
        if not form_info['success']:
            result['message'] = form_info.get('error', 'Failed to parse form')
            return result
        
        if not form_info['questions']:
            result['message'] = 'No questions found in form'
            return result
        
        # Prepare submission data
        form_data = {}
        
        # DON'T add old hidden fields yet - we'll get fresh ones during submit
        # Old hidden fields will be replaced with fresh ones later
        
        for question in form_info['questions']:
            entry_id = question['entry_id']
            
            if not entry_id:
                continue
            
            # Use custom answer if provided
            if custom_answers and entry_id in custom_answers:
                answer = custom_answers[entry_id]
            else:
                # Generate automatic answer using AI (always returns answer, never None)
                answer = GoogleFormAutoFiller.generate_answer(question)
            
            # Handle checkbox (multiple values)
            if isinstance(answer, list):
                for ans in answer:
                    form_data[entry_id] = ans
            else:
                form_data[entry_id] = answer
            
            result['submitted_answers'][question['question_text']] = answer
        
        # Check if we have any answers to submit
        if not result['submitted_answers']:
            result['message'] = '❌ AI không thể tạo câu trả lời cho bất kỳ câu hỏi nào. Vui lòng kiểm tra GEMINI_API_KEY trong file .env'
            return result
        
        # Submit form
        try:
            # Create session to maintain cookies
            session = requests.Session()
            
            # First GET the form to establish session and get cookies AND fresh tokens
            get_headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1'
            }
            
            # GET form to get cookies AND extract fresh hidden fields
            viewform_url = form_info.get('viewform_url') or url
            if not viewform_url or 'forms.gle' in viewform_url:
                # Fallback: expand shortened URL if needed
                if 'forms.gle' in viewform_url:
                    temp_resp = session.get(viewform_url, headers=get_headers, allow_redirects=True, timeout=10)
                    viewform_url = temp_resp.url
                # Ensure viewform
                if '/edit' in viewform_url:
                    viewform_url = viewform_url.replace('/edit', '/viewform')
                elif '/formResponse' in viewform_url:
                    viewform_url = viewform_url.replace('/formResponse', '/viewform')
            
            get_response = session.get(viewform_url, headers=get_headers, timeout=10)
            
            # Extract fresh hidden fields from GET response (tokens change each time!)
            fresh_soup = BeautifulSoup(get_response.text, 'html.parser')
            fresh_hidden = {}
            for inp in fresh_soup.find_all('input', type='hidden'):
                name = inp.get('name', '')
                value = inp.get('value', '')
                if name:
                    fresh_hidden[name] = value
            
            # Extract fbzx from JSON if not in hidden fields
            if 'fbzx' not in fresh_hidden:
                fbzx_match = re.search(r'"fbzx":"([^"]+)"', get_response.text)
                if fbzx_match:
                    fresh_hidden['fbzx'] = fbzx_match.group(1)
            
            # Update form_data with fresh hidden fields (overwrite old ones)
            form_data.update(fresh_hidden)
            
            # Now POST with session cookies and fresh tokens
            post_headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Content-Type': 'application/x-www-form-urlencoded',
                'Origin': 'https://docs.google.com',
                'Referer': viewform_url,
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5'
            }
            
            submit_url = form_info['submit_url']
            response = session.post(
                submit_url,
                data=form_data,
                headers=post_headers,
                timeout=15,
                allow_redirects=False
            )
            
            # Debug: Check response
            response_status = response.status_code
            result['status_code'] = response_status  # Store status code for debugging
            
            # Google Forms redirect to confirmation page on success
            # Status 200 with confirmation text OR redirect 302/303
            if response_status in [200, 302, 303]:
                # Check if it's actually a success (not an error page with 200)
                response_text = response.text.lower() if response_status == 200 else ''
                
                # Google returns 200 with error message if form validation fails
                if response_status == 200 and ('has already responded' in response_text or 'error' in response_text):
                    result['message'] = '⚠️ Form có thể đã được submit trước đó hoặc có lỗi validation.'
                else:
                    result['success'] = True
                    result['message'] = '✅ Form đã được submit thành công!'
                    
                    if 'Location' in response.headers:
                        result['response_url'] = response.headers['Location']
                    elif response_status == 200:
                        result['response_url'] = submit_url
            elif response_status == 401:
                result['message'] = '⚠️ Form yêu cầu đăng nhập Google. Vui lòng sử dụng chức năng "Xem Câu Hỏi" để xem thông tin.'
            elif response_status == 400:
                # Try to extract error message from response
                try:
                    error_snippet = response.text[:500] if response.text else ''
                    if 'required' in error_snippet.lower():
                        result['message'] = '⚠️ Thiếu trường bắt buộc. Form có validation đặc biệt.'
                    else:
                        result['message'] = f'⚠️ Form validation failed (400). Có thể form yêu cầu thêm thông tin đặc biệt.'
                except:
                    result['message'] = '⚠️ Không thể submit (400). Form có yêu cầu đặc biệt.'
            else:
                result['message'] = f'⚠️ Không thể submit tự động (status {response.status_code}). Form có thể yêu cầu xác thực.'
        
        except Exception as e:
            result['message'] = f'Error submitting form: {str(e)}'
        
        return result
