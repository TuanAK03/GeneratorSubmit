"""
Quick debug test - Direct import
"""
import sys
sys.path.insert(0, 'e:/TuanAK/Study/Ls1')

try:
    print("Testing imports...")
    from utils.ai_answer_generator import AIAnswerGenerator
    print("✅ ai_answer_generator imported OK")
    
    from utils.form_autofill import GoogleFormAutoFiller
    print("✅ form_autofill imported OK")
    
    print("\nTesting AI generator...")
    ai_gen = AIAnswerGenerator()
    print(f"✅ AI enabled: {ai_gen.is_ai_enabled()}")
    
    print("\nTesting answer generation...")
    answer = ai_gen.generate_answer_with_ai(
        "Bạn sẽ mang theo món gì?",
        "checkbox",
        ["Món chính", "Salad", "Món tráng miệng", "Đồ uống"]
    )
    print(f"✅ Answer: {answer}")
    
    print("\n✅ ALL TESTS PASSED!")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
