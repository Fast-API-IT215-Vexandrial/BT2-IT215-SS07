from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from enum import Enum

app = FastAPI()

# Định nghĩa Enum để loại bỏ Magic Number/String và tận dụng Validation của Pydantic
class OrderStatus(str, Enum):
    PENDING = "PENDING"
    SHIPPING = "SHIPPING"
    DELIVERED = "DELIVERED"

# Database giả lập
orders_db = [
    {"id": 1, "customer_name": "Nguyen Van A", "status": OrderStatus.PENDING},
    {"id": 2, "customer_name": "Tran Thi B", "status": OrderStatus.SHIPPING}
]

class StatusUpdate(BaseModel):
    status: OrderStatus # Pydantic tự động validate, nếu gửi sai (ví dụ: "TRONG_SANG") sẽ chặn ngay từ vòng gửi xe với HTTP 422

@app.get("/orders/{order_id}")
def get_order(order_id: int):
    order = next((o for o in orders_db if o["id"] == order_id), None)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found!")
    return order

@app.put("/orders/{order_id}/status")
def update_order_status(order_id: int, data: StatusUpdate):
    # 1. Tìm đơn hàng
    order = next((o for o in orders_db if o["id"] == order_id), None)
    
    # 2. Sai thì RAISE ngay lập tức để chặn luồng
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Order not found!"
        ) 
        
    # 3. Đúng thì xử lý và RETURN
    order["status"] = data.status
    return {"message": "Cập nhật thành công", "data": order}

# STTDữ liệu/Endpoint gửi lênKết quả hiện tại (Mã HTTP + Body)Kết quả đúng mong muốnLỗi phát hiện1PUT /orders/999/statusvới status="SHIPPING"HTTP 200 OK{"statusCode": 200, "message": "Cập nhật thành công", "data": null}HTTP 404 Not Found{"detail": "Order not found!"}Lọt luồng xử lý: Khi không tìm thấy đơn hàng, hệ thống chỉ print() ra console mà không chặn lại (raise HTTPException), dẫn đến việc báo cập nhật thành công cho một đơn hàng không tồn tại.2PUT /orders/1/statusvới status="TRONG_SANG"HTTP 200 OK{"error": "Trạng thái không hợp lệ"}HTTP 400 Bad Request{"detail": "Trạng thái không hợp lệ"}Sai chuẩn HTTP Status Code & Sử dụng Magic Number: Trả về mã 200 nhưng body lại báo lỗi; danh sách trạng thái hợp lệ bị viết cứng (hardcoded) trong hàm.