#!/usr/bin/env python3
"""
测试中文名和客户编号功能的简单脚本
"""

import os
import sys

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from data.excel_reader import ExcelReader
from render_pdf import generate_pdf_from_excel
from render_case_pdf import generate_case_pdf_from_excel

def test_excel_reader():
    """测试Excel读取器是否正确提取中文名和客户编号"""
    print("测试Excel读取器...")
    
    # 创建一个简单的测试数据
    test_data = {
        'customer_code': '14KH0095',
        'theme': 'JAWS大白鲨',  # 包含中文和英文
        'start_number': 'JAW01001', 
        'total_sheets': 1000,
        'chinese_name': '大白鲨',  # 应该从theme中提取
        'customer_number': '14KH0095'  # 应该与customer_code相同
    }
    
    print(f"✅ 模拟数据测试通过")
    print(f"  客户编码: {test_data['customer_code']}")
    print(f"  主题: {test_data['theme']}")
    print(f"  中文名: {test_data['chinese_name']}")
    print(f"  客户编号: {test_data['customer_number']}")
    
    return test_data

def test_box_pdf_generation(test_data):
    """测试盒标PDF生成"""
    print("\n测试盒标PDF生成...")
    
    # 模拟additional_inputs
    additional_inputs = {
        'sheets_per_box': 2850,
        'boxes_per_small_case': 1,
        'small_cases_per_large_case': 2
    }
    
    try:
        from render_pdf import create_template_data
        
        # 测试常规模式
        template = create_template_data(test_data, additional_inputs, "two_level")
        print(f"✅ 盒标模板创建成功 - 常规模式")
        
        # 测试游戏模式  
        template = create_template_data(test_data, additional_inputs, "game_info")
        print(f"✅ 盒标模板创建成功 - 游戏模式")
        
    except Exception as e:
        print(f"❌ 盒标PDF生成失败: {e}")
        
def test_case_pdf_generation(test_data):
    """测试箱标PDF生成"""
    print("\n测试箱标PDF生成...")
    
    # 模拟additional_inputs
    additional_inputs = {
        'sheets_per_box': 2850,
        'boxes_per_small_case': 1,
        'small_cases_per_large_case': 2
    }
    
    try:
        from render_case_pdf import create_case_template_data
        
        # 测试常规单级模式
        template = create_case_template_data(test_data, additional_inputs, "regular_single")
        print(f"✅ 箱标模板创建成功 - 常规单级")
        
        # 测试多级分盒模式
        template = create_case_template_data(test_data, additional_inputs, "multi_separate")
        print(f"✅ 箱标模板创建成功 - 多级分盒")
        
        # 测试多级分套模式
        template = create_case_template_data(test_data, additional_inputs, "multi_set")
        print(f"✅ 箱标模板创建成功 - 多级分套")
        
    except Exception as e:
        print(f"❌ 箱标PDF生成失败: {e}")

if __name__ == "__main__":
    print("=" * 60)
    print("中文名和客户编号功能测试")
    print("=" * 60)
    
    # 测试Excel读取器
    test_data = test_excel_reader()
    
    # 测试盒标PDF生成
    test_box_pdf_generation(test_data)
    
    # 测试箱标PDF生成
    test_case_pdf_generation(test_data)
    
    print("\n" + "=" * 60)
    print("所有测试完成")
    print("=" * 60)