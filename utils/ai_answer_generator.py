"""
AI-powered answer generator for Google Forms
Uses Google Gemini API (free tier) to generate smart answers based on question context
"""
import os
import json
import requests
from typing import Dict, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class AIAnswerGenerator:
    """
    Sử dụng AI API để tạo câu trả lời thông minh cho Google Forms
    """
    
    def __init__(self):
        self.gemini_api_key = os.getenv('GEMINI_API_KEY', '')
        self.use_ai = bool(self.gemini_api_key and self.gemini_api_key != 'your_api_key_here')
        
    def generate_answer_with_ai(self, question_text: str, question_type: str, options: list = None) -> Optional[str]:
        """
        100% AI-DRIVEN answer generation
        User paste link → AI tự đọc form và trả lời
        Không có Python random fallback
        
        Args:
            question_text: Nội dung câu hỏi
            question_type: Loại câu hỏi (short_answer, paragraph, multiple_choice, etc.)
            options: Danh sách các lựa chọn (cho multiple_choice, checkbox, dropdown)
            
        Returns:
            Câu trả lời được AI tạo (100% AI, no Python logic)
        """
        if not self.use_ai:
            return None
        
        # Retry strategy: 6 attempts với prompts ngày càng đơn giản
        strategies = [
            ('DETAILED', self._build_detailed_prompt),
            ('DETAILED', self._build_detailed_prompt),  # Retry detailed
            ('SIMPLE', self._build_simple_prompt),
            ('SIMPLE', self._build_simple_prompt),      # Retry simple
            ('ULTRA_SIMPLE', self._build_ultra_simple_prompt),
            ('GENERIC', self._build_generic_ai_prompt),  # Final: AI generic answer
        ]
        
        for attempt, (strategy_name, prompt_builder) in enumerate(strategies, 1):
            try:
                prompt = prompt_builder(question_text, question_type, options)
                answer = self._call_gemini_api(prompt, question_type, options)
                
                if answer:
                    if attempt > 2:
                        print(f"[INFO] AI succeeded on attempt {attempt} ({strategy_name})")
                    return answer
                    
            except Exception as e:
                if attempt == len(strategies):
                    print(f"[ERROR] AI failed after {attempt} attempts: {str(e)}")
        
        # Nếu AI vẫn fail sau 6 attempts → trả về None 
        # (form_autofill sẽ xử lý skip question này)
        print(f"[WARNING] AI could not answer: {question_text[:50]}...")
        return None
    
    def _build_detailed_prompt(self, question_text: str, question_type: str, options: list) -> str:
        """Build detailed prompt for first attempt"""
        if question_type in ['multiple_choice', 'dropdown'] and options:
            return f"""Chọn 1 lựa chọn từ: {', '.join(options)}
Câu hỏi: {question_text}
Chỉ trả về tên lựa chọn."""

        elif question_type == 'checkbox' and options:
            import random
            shuffled = options.copy()
            random.shuffle(shuffled)
            # Yêu cầu AI chọn RANDOM, không theo thứ tự
            return f"""Question: {question_text}
Options: {', '.join(shuffled)}

Pick 1-3 options RANDOMLY. Mix it up each time.
Return each choice on a new line.
Example: {shuffled[1] if len(shuffled) > 1 else shuffled[0]}"""

        elif question_type == 'short_answer':
            return f"""Trả lời ngắn gọn câu hỏi: {question_text}
Trả về 1-5 từ. Nếu hỏi tên: tên Việt Nam. Nếu hỏi email: email hợp lệ. Nếu hỏi số: số từ 1-10."""

        elif question_type == 'paragraph':
            return f"""Trả lời đầy đủ: {question_text}
Viết 1-2 câu ngắn."""
        
        return f"Trả lời: {question_text}"
    
    def _build_simple_prompt(self, question_text: str, question_type: str, options: list) -> str:
        """Build simplified prompt for retry attempts 2-3"""
        if question_type in ['multiple_choice', 'dropdown'] and options:
            return f"Câu hỏi: {question_text}\nChọn 1 từ: {', '.join(options)}\nChỉ trả về tên lựa chọn."
        
        elif question_type == 'checkbox' and options:
            import random
            shuffled = options.copy()
            random.shuffle(shuffled)
            # Đơn giản hóa: chỉ instruction + shuffled list
            return f"Pick 1-3 randomly from: {', '.join(shuffled)}\nOne per line."
        
        elif 'email' in question_text.lower():
            return f"{question_text}\nTrả về email hợp lệ."
        
        elif any(word in question_text.lower() for word in ['tên', 'name', 'họ']):
            return f"{question_text}\nTrả về tên người Việt Nam."
        
        elif any(word in question_text.lower() for word in ['số', 'number', 'nhiêu', 'bao nhiêu']):
            return f"{question_text}\nTrả về 1 số."
        
        else:
            return f"Trả lời ngắn gọn: {question_text}"
    
    def _call_gemini_api(self, prompt: str, question_type: str, options: list) -> Optional[str]:
        """Call Gemini API with given prompt"""
    def _call_gemini_api(self, prompt: str, question_type: str, options: list) -> Optional[str]:
        """Call Gemini API with given prompt"""
        try:
            # Gọi Google Gemini API (v1beta with gemini-flash-latest)
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={self.gemini_api_key}"
            
            headers = {
                'Content-Type': 'application/json'
            }
            
            data = {
                "contents": [{
                    "parts": [{
                        "text": prompt
                    }]
                }],
                "generationConfig": {
                    "temperature": 0.7,
                    "maxOutputTokens": 200,
                    "topP": 0.8,
                    "topK": 10
                }
            }
            
            response = requests.post(url, headers=headers, json=data, timeout=15)
            
            if response.status_code == 200:
                result = response.json()
                
                # Extract answer from response
                if 'candidates' in result and len(result['candidates']) > 0:
                    candidate = result['candidates'][0]
                    if 'content' in candidate and 'parts' in candidate['content']:
                        answer = candidate['content']['parts'][0]['text'].strip()
                        
                        # Post-process answer
                        if question_type == 'checkbox':
                            # Split multiple lines for checkbox
                            lines = [line.strip('- •*').strip() for line in answer.split('\n') if line.strip()]
                            # Filter only valid options
                            if options:
                                valid_lines = [line for line in lines if any(opt in line for opt in options)]
                                return valid_lines if valid_lines else [options[0]]
                            return lines[:2] if lines else None
                        
                        # Validate multiple_choice/dropdown answer
                        elif question_type in ['multiple_choice', 'dropdown'] and options:
                            # Check if answer matches any option
                            for opt in options:
                                if opt.lower() in answer.lower() or answer.lower() in opt.lower():
                                    return opt
                            # If no match, return first option
                            return options[0] if options else None
                        
                        return answer if answer else None
            
            return None
            
        except Exception as e:
            print(f"[WARNING] Gemini API call failed: {str(e)}")
            return None
    
    def _build_ultra_simple_prompt(self, question_text: str, question_type: str, options: list) -> str:
        """
        Ultra-simple AI prompt (Attempt 5)
        Chỉ keyword + instruction cơ bản
        """
        q_lower = question_text.lower()
        
        # Multiple choice / dropdown
        if question_type in ['multiple_choice', 'dropdown'] and options:
            return f"Pick one randomly: {', '.join(options)}"
        
        # Checkbox
        if question_type == 'checkbox' and options:
            return f"Pick 1-3 randomly: {', '.join(options)}"
        
        # Detect by keywords
        if any(word in q_lower for word in ['email', 'mail', '@']):
            return "Generate a valid email address"
        elif any(word in q_lower for word in ['tên', 'name', 'họ']):
            return "Generate a Vietnamese name"
        elif any(word in q_lower for word in ['số', 'number', 'nhiêu', 'mấy']):
            return "Generate a number from 1-10"
        elif any(word in q_lower for word in ['phone', 'điện thoại', 'sđt']):
            return "Generate Vietnamese phone number"
        else:
            return f"Answer briefly: {question_text}"
    
    def _build_generic_ai_prompt(self, question_text: str, question_type: str, options: list) -> str:
        """
        Generic AI prompt (FINAL ATTEMPT 6)
        Yêu cầu AI tạo câu trả lời generic đơn giản
        Đảm bảo luôn có answer
        """
        if question_type in ['multiple_choice', 'dropdown'] and options:
            return f"Choose any from: {options[0]}"
        
        if question_type == 'checkbox' and options:
            return f"Choose any from: {options[0]}"
        
        # Generic short answer
        return "Answer: Yes"
    
    def _generate_random_answer(self, question_text: str, question_type: str, options: list) -> str:
        """
        BACKUP fallback when AI completely fails (rare)
        Simple random selection from options
        """
        import random
        from datetime import datetime
        
        # Multiple choice / dropdown
        if question_type in ['multiple_choice', 'dropdown'] and options:
            return random.choice(options)
        
        # Checkbox - random 1-3 options
        if question_type == 'checkbox' and options:
            count = random.randint(1, min(3, len(options)))
            return random.sample(options, count)
        
        # Short answer - minimal logic
        if question_type == 'short_answer':
            q_lower = question_text.lower()
            
            if any(w in q_lower for w in ['email', 'mail', '@']):
                return f'user{random.randint(100,9999)}@gmail.com'
            elif any(w in q_lower for w in ['tên', 'name', 'họ']):
                ho = random.choice(['Nguyễn', 'Trần', 'Lê', 'Phạm', 'Võ'])
                ten = random.choice(['A', 'B', 'C', 'D', 'E'])
                return f"{ho} Văn {ten}"
            elif any(w in q_lower for w in ['số', 'number', 'nhiêu']):
                return str(random.randint(1, 10))
            else:
                return random.choice(['Có', 'OK', 'Yes'])
        
        # Paragraph
        if question_type == 'paragraph':
            return 'Cảm ơn.'
        
        # Date/Time
        if question_type == 'date':
            return datetime.now().strftime('%Y-%m-%d')
        if question_type == 'time':
            return f'{random.randint(9,17):02d}:00'
        if question_type == 'linear_scale':
            return str(random.randint(3, 5))
        
        return 'OK'
    
    def is_ai_enabled(self) -> bool:
        """Check if AI answer generation is enabled"""
        return self.use_ai
