#!/usr/bin/env python3
"""
系统诊断脚本 - 检查智慧食堂系统的各项功能
"""
import sys
import os
import requests
import sqlite3
from pathlib import Path

# 添加当前目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

API_BASE = "http://localhost:8000"

def check_database():
    """检查数据库状态"""
    print("=== 数据库检查 ===")
    try:
        db_path = os.path.join(current_dir, "smart_canteen.db")
        if not os.path.exists(db_path):
            print("❌ 数据库文件不存在")
            return False
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 检查表是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"✅ 数据库连接成功，包含表: {[t[0] for t in tables]}")
        
        # 检查记录数量
        cursor.execute("SELECT COUNT(*) FROM meal_records")
        record_count = cursor.fetchone()[0]
        print(f"✅ 历史记录数: {record_count}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 数据库检查失败: {e}")
        return False

def check_static_files():
    """检查静态文件"""
    print("\n=== 静态文件检查 ===")
    try:
        results_dir = os.path.join(current_dir, "static", "results")
        if not os.path.exists(results_dir):
            print("❌ results目录不存在")
            return False
        
        image_files = list(Path(results_dir).glob("*.png"))
        print(f"✅ 结果图片数量: {len(image_files)}")
        
        if image_files:
            print(f"   最新图片: {image_files[-1].name}")
        
        return True
        
    except Exception as e:
        print(f"❌ 静态文件检查失败: {e}")
        return False

def check_backend_imports():
    """检查后端模块导入"""
    print("\n=== 后端模块检查 ===")
    try:
        modules = [
            'backend.core.config',
            'backend.database', 
            'backend.models',
            'backend.services.vision_service',
            'backend.services.ai_service'
        ]
        
        for module in modules:
            try:
                __import__(module)
                print(f"✅ {module}")
            except ImportError as e:
                print(f"❌ {module}: {e}")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ 模块检查失败: {e}")
        return False

def check_api_connection():
    """检查API连接"""
    print("\n=== API连接检查 ===")
    try:
        response = requests.get(f"{API_BASE}/", timeout=5)
        if response.status_code == 200:
            print("✅ API服务器运行正常")
            return True
        else:
            print(f"❌ API响应异常: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到API服务器")
        return False
    except Exception as e:
        print(f"❌ API检查失败: {e}")
        return False

def check_camera_models():
    """检查摄像头和模型"""
    print("\n=== 摄像头和模型检查 ===")
    try:
        # 检查YOLO模型
        from backend.core.config import settings
        yolo_path = settings.YOLO_MODEL_PATH
        if os.path.exists(yolo_path):
            print(f"✅ YOLO模型存在: {yolo_path}")
        else:
            print(f"❌ YOLO模型不存在: {yolo_path}")
            return False
        
        # 尝试导入视觉服务
        from backend.services.vision_service import VisionService
        print("✅ 视觉服务模块导入成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 摄像头/模型检查失败: {e}")
        return False

def main():
    print("智慧食堂系统诊断工具")
    print("=" * 50)
    
    checks = [
        ("数据库", check_database),
        ("静态文件", check_static_files), 
        ("后端模块", check_backend_imports),
        ("摄像头和模型", check_camera_models),
        ("API连接", check_api_connection)
    ]
    
    results = {}
    for name, check_func in checks:
        try:
            results[name] = check_func()
        except Exception as e:
            print(f"❌ {name}检查出错: {e}")
            results[name] = False
    
    # 总结
    print("\n" + "=" * 50)
    print("诊断总结:")
    
    all_passed = True
    for name, passed in results.items():
        status = "✅ 正常" if passed else "❌ 异常"
        print(f"  {name}: {status}")
        if not passed:
            all_passed = False
    
    if all_passed:
        print("\n🎉 所有检查通过！系统应该可以正常运行。")
    else:
        print("\n⚠️ 发现问题，请根据上述信息进行修复。")
        
        # 提供修复建议
        print("\n修复建议:")
        if not results.get("API连接"):
            print("- 请先启动后端服务器")
        if not results.get("后端模块"):
            print("- 检查Python依赖包是否安装完整")
        if not results.get("摄像头和模型"):
            print("- 检查YOLO模型文件路径是否正确")

if __name__ == "__main__":
    main()
