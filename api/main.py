from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, FileResponse
from sqlalchemy.orm import Session
from typing import List
import json

from models.database import get_db, init_db, GoogleFormTool
from models.schemas import FormCreateRequest, FormToolResponse, FormUpdateRequest, BulkSubmitRequest
from utils.form_parser import GoogleFormParser
from utils.form_autofill import GoogleFormAutoFiller
import asyncio
import time

# Khởi tạo FastAPI app
app = FastAPI(
    title="Google Form Tool Generator",
    description="API để tự động tạo tools từ Google Form links",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database khi app start
@app.on_event("startup")
async def startup_event():
    init_db()

# Root endpoint
@app.get("/")
async def read_root():
    """Redirect to static frontend"""
    return FileResponse("static/index.html")

# Health check
@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "API is running"}

# CREATE: Tạo tool mới từ Google Form link
@app.post("/api/forms", response_model=FormToolResponse)
async def create_form_tool(
    form_request: FormCreateRequest,
    db: Session = Depends(get_db)
):
    """
    Tạo tool mới từ Google Form URL
    
    - **form_url**: Link Google Form (bắt buộc)
    """
    url = form_request.form_url
    
    # Validate URL
    if not GoogleFormParser.validate_form_url(url):
        raise HTTPException(
            status_code=400,
            detail="Invalid Google Form URL. Please provide a valid Google Forms link."
        )
    
    # Parse form metadata
    form_data = GoogleFormParser.parse_form_metadata(url)
    
    if not form_data.get('form_id'):
        raise HTTPException(
            status_code=400,
            detail="Could not extract Form ID from the provided URL."
        )
    
    # Kiểm tra xem form đã tồn tại chưa
    existing_form = db.query(GoogleFormTool).filter(
        GoogleFormTool.form_id == form_data['form_id']
    ).first()
    
    if existing_form:
        raise HTTPException(
            status_code=409,
            detail=f"Form with ID {form_data['form_id']} already exists."
        )
    
    # Tạo tool mới
    new_tool = GoogleFormTool(
        form_url=url,
        form_id=form_data['form_id'],
        form_title=form_data.get('form_title') or f"Form {form_data['form_id'][:8]}",
        form_description=form_data.get('form_description'),
        total_questions=form_data.get('total_questions', 0),
        form_metadata=json.dumps(form_data.get('metadata', {}))
    )
    
    db.add(new_tool)
    db.commit()
    db.refresh(new_tool)
    
    return new_tool

# READ: Lấy tất cả tools
@app.get("/api/forms", response_model=List[FormToolResponse])
async def get_all_forms(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Lấy danh sách tất cả form tools
    
    - **skip**: Số lượng bỏ qua (pagination)
    - **limit**: Số lượng tối đa trả về
    """
    forms = db.query(GoogleFormTool).offset(skip).limit(limit).all()
    return forms

# READ: Lấy tool theo ID
@app.get("/api/forms/{form_id}", response_model=FormToolResponse)
async def get_form_by_id(
    form_id: int,
    db: Session = Depends(get_db)
):
    """
    Lấy thông tin chi tiết của một form tool
    
    - **form_id**: ID của form tool
    """
    form = db.query(GoogleFormTool).filter(GoogleFormTool.id == form_id).first()
    
    if not form:
        raise HTTPException(status_code=404, detail="Form tool not found")
    
    return form

# UPDATE: Cập nhật tool
@app.put("/api/forms/{form_id}", response_model=FormToolResponse)
async def update_form_tool(
    form_id: int,
    form_update: FormUpdateRequest,
    db: Session = Depends(get_db)
):
    """
    Cập nhật thông tin form tool
    
    - **form_id**: ID của form tool
    - **form_update**: Thông tin cần cập nhật
    """
    form = db.query(GoogleFormTool).filter(GoogleFormTool.id == form_id).first()
    
    if not form:
        raise HTTPException(status_code=404, detail="Form tool not found")
    
    # Update fields
    if form_update.form_title is not None:
        form.form_title = form_update.form_title
    if form_update.form_description is not None:
        form.form_description = form_update.form_description
    if form_update.is_active is not None:
        form.is_active = form_update.is_active
    
    db.commit()
    db.refresh(form)
    
    return form

# DELETE: Xóa tool
@app.delete("/api/forms/{form_id}")
async def delete_form_tool(
    form_id: int,
    db: Session = Depends(get_db)
):
    """
    Xóa form tool
    
    - **form_id**: ID của form tool
    """
    form = db.query(GoogleFormTool).filter(GoogleFormTool.id == form_id).first()
    
    if not form:
        raise HTTPException(status_code=404, detail="Form tool not found")
    
    db.delete(form)
    db.commit()
    
    return {"message": "Form tool deleted successfully"}

# UTILITY: Validate và parse Google Form URL
@app.post("/api/validate-form")
async def validate_form_url(form_request: FormCreateRequest):
    """
    Validate và parse Google Form URL (không lưu vào DB)
    
    - **form_url**: Link Google Form
    """
    url = form_request.form_url
    
    if not GoogleFormParser.validate_form_url(url):
        return {
            "valid": False,
            "message": "Invalid Google Form URL"
        }
    
    form_data = GoogleFormParser.parse_form_metadata(url)
    
    return {
        "valid": True,
        "data": form_data
    }

# AUTO-SUBMIT: Tự động điền và submit form
@app.post("/api/auto-submit")
async def auto_submit_form(form_request: FormCreateRequest):
    """
    Tự động điền và submit Google Form
    
    - **form_url**: Link Google Form (bắt buộc)
    """
    url = form_request.form_url
    
    if not GoogleFormParser.validate_form_url(url):
        raise HTTPException(
            status_code=400,
            detail="Invalid Google Form URL"
        )
    
    # Thực hiện auto-submit
    result = GoogleFormAutoFiller.auto_submit_form(url)
    
    # Always return 200 with full result, let frontend check 'success' field
    return {
        "success": result['success'],
        "message": result['message'],
        "submitted_answers": result.get('submitted_answers', {}),
        "response_url": result.get('response_url', ''),
        "status_code": result.get('status_code', 0)
    }

# GET QUESTIONS: Lấy chi tiết câu hỏi trong form
@app.post("/api/get-questions")
async def get_form_questions(form_request: FormCreateRequest):
    """
    Lấy danh sách câu hỏi trong Google Form
    
    - **form_url**: Link Google Form (bắt buộc)
    """
    url = form_request.form_url
    
    if not GoogleFormParser.validate_form_url(url):
        raise HTTPException(
            status_code=400,
            detail="Invalid Google Form URL"
        )
    
    # Extract form data
    form_data = GoogleFormAutoFiller.extract_form_data(url)
    
    if not form_data['success']:
        raise HTTPException(
            status_code=400,
            detail=form_data.get('error', 'Failed to extract form data')
        )
    
    return {
        "success": True,
        "title": form_data['title'],
        "description": form_data['description'],
        "questions": form_data['questions'],
        "total_questions": len(form_data['questions'])
    }

# BULK SUBMIT: Submit form nhiều lần để lấy data
@app.post("/api/bulk-submit")
async def bulk_submit_form(request: BulkSubmitRequest):
    """
    Submit form nhiều lần tự động để thu thập data
    
    - **form_url**: Link Google Form (bắt buộc)
    - **count**: Số lần submit (mặc định 10, tối đa 500)
    - **delay**: Delay giữa các request tính bằng giây (mặc định 1.0)
    """
    url = request.form_url
    count = min(request.count, 500)  # Giới hạn tối đa 500 lần
    delay = max(request.delay, 0.5)  # Tối thiểu 0.5 giây delay
    
    if not GoogleFormParser.validate_form_url(url):
        raise HTTPException(
            status_code=400,
            detail="Invalid Google Form URL"
        )
    
    results = {
        "total_requested": count,
        "successful": 0,
        "failed": 0,
        "submissions": [],
        "start_time": time.time()
    }
    
    for i in range(count):
        try:
            # Submit form
            result = GoogleFormAutoFiller.auto_submit_form(url)
            
            submission_data = {
                "index": i + 1,
                "success": result['success'],
                "answers": result.get('submitted_answers', {}),
                "timestamp": time.time()
            }
            
            if result['success']:
                results['successful'] += 1
            else:
                results['failed'] += 1
                submission_data['error'] = result.get('message', 'Unknown error')
            
            results['submissions'].append(submission_data)
            
            # Sleep between requests (trừ lần cuối)
            if i < count - 1:
                await asyncio.sleep(delay)
                
        except Exception as e:
            results['failed'] += 1
            results['submissions'].append({
                "index": i + 1,
                "success": False,
                "error": str(e),
                "timestamp": time.time()
            })
    
    results['end_time'] = time.time()
    results['total_time'] = round(results['end_time'] - results['start_time'], 2)
    
    return results

# Mount static files (cho frontend)
app.mount("/static", StaticFiles(directory="static"), name="static")
