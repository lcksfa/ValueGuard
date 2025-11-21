# devtools/check_stock.py
# 用法: uv run devtools/check_stock.py --code 600519
import sys
import tushare as ts
import os

# 假设你已经设置了 TUSHARE_TOKEN 环境变量
token = os.getenv("TUSHARE_TOKEN")
pro = ts.pro_api(token)

def get_sample_data(code):
    print(f"🔍 正在获取 {code} 的基础信息...")
    # 获取个股基础信息
    df = pro.stock_basic(ts_code=code, fields='ts_code,symbol,name,area,industry,list_date')
    print("--- 基础信息 (DataFrame Head) ---")
    print(df.head().to_markdown())
    
    print(f"\n📊 正在获取 {code} 的日线样本...")
    df_daily = pro.daily(ts_code=code, start_date='20230101', end_date='20230110')
    print("--- 日线数据 (DataFrame Head) ---")
    print(df_daily.head().to_markdown())

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("请提供股票代码，例如: 600519.SH")
    else:
        get_sample_data(sys.argv[1])
