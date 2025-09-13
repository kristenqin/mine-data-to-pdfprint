#!/usr/bin/env python3
"""
测试超重分套模式的箱标生成
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from render_case_pdf import create_case_template_data, render_case_template_to_pdf

def test_multi_set_overweight():
    """测试多级分套模式(超重)"""
    print("=== 测试超重分套模式箱标生成 ===")
    
    # 模拟Excel数据
    excel_variables = {
        'customer_code': 'JAW',  # 客户编码
        'theme': 'Pokemon Trading Cards',  # 主题
        'start_number': 'JAW01001',  # 开始号
        'total_sheets': 11340  # 总张数（3套 × 3780张/套）
    }
    
    # 超重分套模式参数
    additional_inputs = {
        'sheets_per_box': 3780,        # 每套张数
        'boxes_per_small_case': 5,     # 每套盒数（改为5盒测试向上取整）
        'small_cases_per_large_case': 2,  # (常规参数，超重模式不使用)
        # 超重模式专用参数
        'cartons_per_set': 2,          # 用户输入：一套分2箱（5盒分2箱）
    }
    
    print(f"Excel数据:")
    print(f"  客户编码: {excel_variables['customer_code']}")
    print(f"  主题: {excel_variables['theme']}")
    print(f"  开始号: {excel_variables['start_number']}")
    print(f"  总张数: {excel_variables['total_sheets']}")
    print()
    
    print(f"超重分套参数:")
    print(f"  每套张数: {additional_inputs['sheets_per_box']}")
    print(f"  每套盒数: {additional_inputs['boxes_per_small_case']}")
    print(f"  一套分几箱: {additional_inputs['cartons_per_set']} (用户输入)")
    print()
    
    # 计算预期结果
    cards_per_set = additional_inputs['sheets_per_box']
    boxes_per_set = additional_inputs['boxes_per_small_case'] 
    cartons_per_set = additional_inputs['cartons_per_set']  # 用户直接输入
    cards_per_box = cards_per_set // boxes_per_set  # 每盒张数
    total_sets = excel_variables['total_sheets'] // cards_per_set  # 总套数
    total_cartons = total_sets * cartons_per_set  # 总箱数
    
    # 计算每箱基础盒数（向上取整）
    import math
    base_boxes_per_carton = math.ceil(boxes_per_set / cartons_per_set)
    
    print(f"计算结果:")
    print(f"  每盒张数: {cards_per_box}")
    print(f"  总套数: {total_sets}")
    print(f"  每套箱数: {cartons_per_set}")
    print(f"  每箱基础盒数: {base_boxes_per_carton} (向上取整)")
    print(f"  总箱数: {total_cartons}")
    print()
    
    print(f"分配策略（5盒分2箱）:")
    print(f"  箱1: {base_boxes_per_carton}盒 (01-{base_boxes_per_carton:02d})")
    print(f"  箱2: {boxes_per_set - base_boxes_per_carton}盒 ({base_boxes_per_carton+1:02d}-{boxes_per_set:02d})")
    print()
    
    # 生成箱标模板数据
    template = create_case_template_data(
        excel_variables, 
        additional_inputs, 
        "multi_set_overweight"
    )
    
    print(f"生成的箱标页数: {len(template.pages)}")
    print()
    
    # 显示前几个箱标的详细信息
    print("前6个箱标详情:")
    for i, page in enumerate(template.pages[:6]):
        elements_dict = {element.role: element.content for element in page.elements}
        print(f"  箱标 {i+1}:")
        print(f"    数量: {elements_dict.get('quantity', '')}")
        print(f"    序列号: {elements_dict.get('serial_range', '')}")
        print(f"    箱号: {elements_dict.get('carton_no', '')}")
        print()
    
    # 生成PDF
    output_path = "test_multi_set_overweight.pdf"
    render_case_template_to_pdf(template, output_path)
    print(f"✅ 超重分套模式箱标PDF已生成: {output_path}")
    
    return template

if __name__ == "__main__":
    test_multi_set_overweight()