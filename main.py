from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timedelta
import pandas as pd
import json

# Import vnstock
from vnstock import stock_historical_data, financial_ratio, stock_evaluation

app = FastAPI(
    title="StockSight Data API (Vnstock)",
    description="Lớp API trung gian cung cấp dữ liệu chứng khoán Việt Nam qua thư viện Vnstock",
    version="1.0.0"
)

# Cấu hình CORS để webapp React (StockSight) có thể gọi được API này từ trình duyệt
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Bạn có thể thay đổi thành domain cụ thể của webapp sau khi deploy
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "ok", "message": "StockSight Data API (Vnstock) is running. Access /docs for API documentation."}

@app.get("/api/v1/stock/ohlcv/{ticker}")
def get_historical_data(
    ticker: str, 
    days: int = Query(300, description="Số ngày lịch sử cần lấy")
):
    """
    Lấy dữ liệu giá quá khứ (OHLCV) của một mã cổ phiếu.
    Phục vụ cho việc vẽ biểu đồ và tính toán các chỉ báo kỹ thuật (MA, Volume).
    """
    try:
        end_date_obj = datetime.now()
        # Tính toán dư dả số ngày vì thị trường chỉ giao dịch 5 ngày/tuần
        start_date_obj = end_date_obj - timedelta(days=int(days * 1.5))
        
        start_date_str = start_date_obj.strftime("%Y-%m-%d")
        end_date_str = end_date_obj.strftime("%Y-%m-%d")
        
        # Gọi thư viện vnstock
        df = stock_historical_data(symbol=ticker.upper(), 
                                   start_date=start_date_str, 
                                   end_date=end_date_str,
                                   resolution='1D', 
                                   type='stock')
        
        if df is None or df.empty:
            return {"ticker": ticker.upper(), "data": []}
            
        # Chuẩn hóa dữ liệu trả về cho Frontend
        # Đổi tên cột cho khớp với định dạng frontend của KLineChart
        rename_mapping = {
            'time': 'time',
            'open': 'open',
            'high': 'high',
            'low': 'low',
            'close': 'close',
            'volume': 'volume'
        }
        
        # Đảm bảo có các cột cần thiết
        available_columns = df.columns.tolist()
        for col in rename_mapping.keys():
            if col not in available_columns and col.title() in available_columns:
                rename_mapping[col.title()] = rename_mapping[col]
        
        df = df.rename(columns=rename_mapping)
        
        # Chuyển đổi timestamp thành chuỗi ngày nếu cần
        if 'time' in df.columns and pd.api.types.is_datetime64_any_dtype(df['time']):
            df['time'] = df['time'].dt.strftime('%Y-%m-%d')
            
        # Giới hạn đúng số lượng ngày user yêu cầu
        result = df.tail(days).to_dict(orient="records")
        return {"ticker": ticker.upper(), "data": result}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/stock/financial-ratio/{ticker}")
def get_financial_ratio(ticker: str):
    """
    Lấy các chỉ số tài chính cơ bản (P/E, P/B, ROE, ROA...)
    """
    try:
        # Lấy dữ liệu theo năm
        df = financial_ratio(symbol=ticker.upper(), report_range='yearly', is_all=False)
        
        if df is None or df.empty:
            return {"ticker": ticker.upper(), "data": []}
            
        # Trả về kết quả
        return {"ticker": ticker.upper(), "data": df.to_dict(orient="records")}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/stock/evaluation/{ticker}")
def get_stock_evaluation(ticker: str):
    """
    Lấy đánh giá định giá tổng quan cổ phiếu
    """
    try:
        df = stock_evaluation(symbol=ticker.upper())
        if df is None or df.empty:
             return {"ticker": ticker.upper(), "data": {}}
             
        # Trả về row đầu tiên (dữ liệu mới nhất)
        return {"ticker": ticker.upper(), "data": df.iloc[0].to_dict()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Chạy server cục bộ bằng: uvicorn main:app --reload
