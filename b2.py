from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, EmailStr

app = FastAPI(title="Student Management API")

# 1. Dữ liệu mẫu ban đầu
students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]

# 2. Định nghĩa cấu trúc dữ liệu (Schema) bằng Pydantic
class StudentCreate(BaseModel):
    code: str = Field(..., description="Mã học viên, không được trùng")
    name: str = Field(..., min_length=1, description="Tên học viên, không được rỗng")
    email: str = Field(..., min_length=1, description="Email học viên, không được rỗng")
    age: int = Field(..., gt=0, description="Tuổi học viên phải lớn hơn 0")

class StudentUpdate(BaseModel):
    code: Optional[str] = None
    name: Optional[str] = Field(None, min_length=1)
    email: Optional[str] = Field(None, min_length=1)
    age: Optional[int] = Field(None, gt=0)

# 3. Các Endpoint API

# POST: Thêm học viên
@app.post("/students", status_code=201)
def create_student(student_data: StudentCreate):
    # Kiểm tra trùng mã code học viên
    for s in students:
        if s["code"].upper() == student_data.code.upper():
            raise HTTPException(status_code=400, detail="Student code already exists")
    
    # Tự động tăng ID học viên
    new_id = max([s["id"] for s in students]) + 1 if students else 1
    
    new_student = {
        "id": new_id,
        "code": student_data.code,
        "name": student_data.name,
        "email": student_data.email,
        "age": student_data.age
    }
    students.append(new_student)
    return new_student

# GET: Lấy danh sách học viên kèm tìm kiếm và lọc theo tuổi
@app.get("/students")
def get_students(
    keyword: Optional[str] = Query(None, description="Tìm theo name, code hoặc email"),
    min_age: Optional[int] = Query(None, description="Độ tuổi tối thiểu"),
    max_age: Optional[int] = Query(None, description="Độ tuổi tối đa")
):
    filtered_students = students.copy()
    
    # Lọc theo từ khóa (keyword)
    if keyword:
        keyword_lower = keyword.lower()
        filtered_students = [
            s for s in filtered_students 
            if keyword_lower in s["name"].lower() 
            or keyword_lower in s["code"].lower()
            or keyword_lower in s["email"].lower()
        ]
        
    # Lọc theo tuổi tối thiểu (min_age)
    if min_age is not None:
        filtered_students = [s for s in filtered_students if s["age"] >= min_age]
        
    # Lọc theo tuổi tối đa (max_age)
    if max_age is not None:
        filtered_students = [s for s in filtered_students if s["age"] <= max_age]
        
    return filtered_students

# GET: Lấy chi tiết một học viên theo ID
@app.get("/students/{student_id}")
def get_student_detail(student_id: int):
    for s in students:
        if s["id"] == student_id:
            return s
    raise HTTPException(status_code=404, detail="Student not found")

# PUT: Cập nhật thông tin học viên theo ID
@app.put("/students/{student_id}")
def update_student(student_id: int, student_data: StudentUpdate):
    target_student = None
    for s in students:
        if s["id"] == student_id:
            target_student = s
            break
            
    if not target_student:
        raise HTTPException(status_code=404, detail="Student not found")
        
    # Kiểm tra trùng mã code nếu người dùng thay đổi mã mới
    if student_data.code and student_data.code.upper() != target_student["code"].upper():
        for s in students:
            if s["code"].upper() == student_data.code.upper():
                raise HTTPException(status_code=400, detail="Student code already exists")
                
    # Cập nhật các trường dữ liệu được truyền lên
    update_dict = student_data.dict(exclude_unset=True)
    for key, value in update_dict.items():
        target_student[key] = value
        
    return target_student

# DELETE: Xóa học viên theo ID
@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    for i, s in enumerate(students):
        if s["id"] == student_id:
            deleted_student = students.pop(i)
            return {"message": "Deleted successfully", "student": deleted_student}
    raise HTTPException(status_code=404, detail="Student not found")
