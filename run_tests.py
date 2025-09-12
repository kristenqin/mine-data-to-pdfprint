#!/usr/bin/env python3
"""
测试运行脚本

运行各种类型的测试用例，验证盒标和箱标生成逻辑。
由于缺少实际的Excel文件和GUI环境，这个脚本会运行基础的单元测试。
"""

import sys
import os
import traceback

# 添加源码路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_basic_functionality():
    """测试基础功能"""
    print("="*60)
    print("🧪 运行基础功能测试")
    print("="*60)
    
    try:
        # 测试英文文件名提取功能
        from src.render_pdf import extract_english_filename
        
        print("📝 测试英文文件名提取功能...")
        
        # 测试用例1：使用theme字段
        result1 = extract_english_filename("/path/to/file.xlsx", "JAWS Game")
        assert result1 == "JAWS_Game", f"期望 'JAWS_Game'，得到 '{result1}'"
        print("  ✅ Theme字段测试通过")
        
        # 测试用例2：从文件路径提取
        result2 = extract_english_filename("/path/to/JAWSgame中文.xlsx", None)
        assert result2 == "JAWSgame", f"期望 'JAWSgame'，得到 '{result2}'"
        print("  ✅ 文件路径提取测试通过")
        
        # 测试用例3：默认值
        result3 = extract_english_filename("/path/to/中文文件.xlsx", None)
        assert result3 == "output", f"期望 'output'，得到 '{result3}'"
        print("  ✅ 默认值测试通过")
        
        print("✅ 英文文件名提取功能测试通过\n")
        
    except Exception as e:
        print(f"❌ 英文文件名提取功能测试失败: {e}")
        traceback.print_exc()
        return False
    
    return True

def test_template_creation():
    """测试模板创建功能"""
    print("📋 测试模板创建功能...")
    
    try:
        from src.render_pdf import create_template_data
        from src.render_case_pdf import create_case_template_data
        
        # 模拟Excel数据
        test_excel_data = {
            'customer_code': 'TEST001',
            'theme': 'Test Theme',
            'start_number': 'TST00001',
            'total_sheets': 5700  # 2盒 * 2850张/盒
        }
        
        # 测试盒标模板创建
        print("  🏷️ 测试盒标模板创建...")
        
        # 常规单级模式
        box_template = create_template_data(
            test_excel_data,
            {'sheets_per_box': 2850, 'boxes_per_small_case': 1, 'package_mode': 'regular'},
            'two_level'
        )
        
        assert box_template is not None, "盒标模板创建失败"
        assert len(box_template.pages) > 0, "盒标模板页面数为0"
        assert box_template.width_pt == 90 * 2.834646, "盒标宽度不正确"
        assert box_template.height_pt == 50 * 2.834646, "盒标高度不正确"
        
        print(f"    ✅ 常规单级盒标模板创建成功，页面数: {len(box_template.pages)}")
        
        # 游戏模式
        game_template = create_template_data(
            test_excel_data,
            {'sheets_per_box': 2850, 'boxes_per_small_case': 1, 'package_mode': 'regular'},
            'game_info'
        )
        
        assert game_template is not None, "游戏模式盒标模板创建失败"
        assert len(game_template.pages) > 0, "游戏模式盒标模板页面数为0"
        
        print(f"    ✅ 游戏模式盒标模板创建成功，页面数: {len(game_template.pages)}")
        
        # 测试箱标模板创建
        print("  📦 测试箱标模板创建...")
        
        case_template = create_case_template_data(
            test_excel_data,
            {'sheets_per_box': 2850, 'boxes_per_small_case': 1, 'small_cases_per_large_case': 2},
            'regular_single'
        )
        
        assert case_template is not None, "箱标模板创建失败"
        assert len(case_template.pages) > 0, "箱标模板页面数为0"
        assert case_template.width_pt == 90 * 2.834646, "箱标宽度不正确"
        assert case_template.height_pt == 50 * 2.834646, "箱标高度不正确"
        
        print(f"    ✅ 常规箱标模板创建成功，页面数: {len(case_template.pages)}")
        
        print("✅ 模板创建功能测试通过\n")
        
    except Exception as e:
        print(f"❌ 模板创建功能测试失败: {e}")
        traceback.print_exc()
        return False
    
    return True

def test_serial_number_logic():
    """测试序列号生成逻辑"""
    print("🔢 测试序列号生成逻辑...")
    
    try:
        from src.render_pdf import create_template_data
        
        # 测试数据
        test_data = {
            'customer_code': 'SER',
            'theme': 'Serial Test',
            'start_number': 'SER00100',
            'total_sheets': 8550  # 3盒 * 2850张/盒
        }
        
        # 单级序列号测试
        single_template = create_template_data(
            test_data,
            {'sheets_per_box': 2850, 'boxes_per_small_case': 1, 'package_mode': 'regular'},
            'two_level'
        )
        
        assert single_template is not None, "单级序列号模板创建失败"
        
        # 验证序列号范围
        if len(single_template.pages) > 1:
            serial_page = single_template.pages[1]
            if hasattr(serial_page, 'index_range') and serial_page.index_range:
                start, end = serial_page.index_range
                assert start == 100, f"序列号开始值错误，期望100，得到{start}"
                assert end == 102, f"序列号结束值错误，期望102，得到{end}"
                print("    ✅ 单级序列号范围验证通过")
        
        # 多级序列号测试
        multi_template = create_template_data(
            test_data,
            {'sheets_per_box': 2850, 'boxes_per_small_case': 2, 'package_mode': 'separate'},
            'two_level'
        )
        
        assert multi_template is not None, "多级序列号模板创建失败"
        # 多级模式应该生成更多页面
        multi_pages = len([p for p in multi_template.pages if p.index is not None and p.index > 0])
        assert multi_pages >= 3, f"多级模式页面数不足，期望>=3，得到{multi_pages}"
        print("    ✅ 多级序列号生成验证通过")
        
        print("✅ 序列号生成逻辑测试通过\n")
        
    except Exception as e:
        print(f"❌ 序列号生成逻辑测试失败: {e}")
        traceback.print_exc()
        return False
    
    return True

def test_case_label_logic():
    """测试箱标生成逻辑"""
    print("📦 测试箱标生成逻辑...")
    
    try:
        from src.render_case_pdf import create_case_template_data
        
        # 测试数据
        test_data = {
            'customer_code': 'CASE01',
            'theme': 'Case Test',
            'start_number': 'CSE00001',
            'total_sheets': 11400  # 4盒 * 2850张/盒
        }
        
        # 单级常规箱标
        regular_template = create_case_template_data(
            test_data,
            {'sheets_per_box': 2850, 'boxes_per_small_case': 1, 'small_cases_per_large_case': 2},
            'regular_single'
        )
        
        assert regular_template is not None, "单级常规箱标创建失败"
        # 4盒 -> 4小箱(每小箱1盒) -> 2大箱(每大箱2小箱) = 4小箱标 + 2大箱标 = 6页
        assert len(regular_template.pages) == 6, f"单级常规箱标页面数错误，期望6，得到{len(regular_template.pages)}"
        print("    ✅ 单级常规箱标生成验证通过")
        
        # 验证页面元素
        for page in regular_template.pages:
            element_roles = [elem.role for elem in page.elements]
            required_roles = ["item", "theme", "quantity", "serial_range", "carton_no", "remark"]
            for role in required_roles:
                assert role in element_roles, f"页面缺少必要元素: {role}"
        print("    ✅ 箱标页面元素验证通过")
        
        # 多级分盒箱标
        multi_template = create_case_template_data(
            test_data,
            {'sheets_per_box': 3780, 'boxes_per_small_case': 4, 'small_cases_per_large_case': 2},
            'multi_separate'
        )
        
        assert multi_template is not None, "多级分盒箱标创建失败"
        assert len(multi_template.pages) > 0, "多级分盒箱标页面数为0"
        
        # 验证多级格式
        for page in multi_template.pages:
            theme_elements = [elem for elem in page.elements if elem.role == "theme"]
            if theme_elements:
                assert "(chip)" in theme_elements[0].content, "多级分盒模式缺少(chip)标识"
        print("    ✅ 多级分盒箱标生成验证通过")
        
        print("✅ 箱标生成逻辑测试通过\n")
        
    except Exception as e:
        print(f"❌ 箱标生成逻辑测试失败: {e}")
        traceback.print_exc()
        return False
    
    return True

def test_edge_cases():
    """测试边界情况"""
    print("🔄 测试边界情况...")
    
    try:
        from src.render_pdf import create_template_data
        from src.render_case_pdf import create_case_template_data
        
        # 测试空数据
        print("  📝 测试空数据处理...")
        empty_template = create_template_data({}, None, 'two_level')
        assert empty_template is not None, "空数据处理失败"
        print("    ✅ 盒标空数据处理通过")
        
        empty_case_template = create_case_template_data({}, None, 'regular_single')
        assert empty_case_template is not None, "箱标空数据处理失败"
        print("    ✅ 箱标空数据处理通过")
        
        # 测试最小数据
        print("  📝 测试最小数据...")
        minimal_data = {
            'customer_code': 'MIN',
            'theme': 'Min',
            'start_number': 'MIN00001',
            'total_sheets': 1
        }
        
        min_template = create_template_data(minimal_data, {'sheets_per_box': 1}, 'two_level')
        assert min_template is not None, "最小数据处理失败"
        assert len(min_template.pages) >= 1, "最小数据模板页面数不足"
        print("    ✅ 最小数据处理通过")
        
        # 测试大数据
        print("  📝 测试大数据处理...")
        large_data = {
            'customer_code': 'BIG',
            'theme': 'Large Test',
            'start_number': 'BIG00001',
            'total_sheets': 285000  # 100盒 * 2850张/盒
        }
        
        large_template = create_template_data(large_data, {'sheets_per_box': 2850}, 'game_info')
        assert large_template is not None, "大数据处理失败"
        assert len(large_template.pages) == 100, f"大数据页面数错误，期望100，得到{len(large_template.pages)}"
        print("    ✅ 大数据处理通过")
        
        print("✅ 边界情况测试通过\n")
        
    except Exception as e:
        print(f"❌ 边界情况测试失败: {e}")
        traceback.print_exc()
        return False
    
    return True

def main():
    """主测试函数"""
    print("🚀 开始运行测试套件")
    print("="*60)
    
    test_functions = [
        ("基础功能测试", test_basic_functionality),
        ("模板创建测试", test_template_creation),
        ("序列号逻辑测试", test_serial_number_logic),
        ("箱标逻辑测试", test_case_label_logic),
        ("边界情况测试", test_edge_cases)
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in test_functions:
        print(f"🔍 正在执行: {test_name}")
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} - 通过")
            else:
                failed += 1
                print(f"❌ {test_name} - 失败")
        except Exception as e:
            failed += 1
            print(f"❌ {test_name} - 异常: {e}")
        
        print("-" * 40)
    
    print("\n" + "="*60)
    print("📊 测试结果汇总")
    print("="*60)
    print(f"✅ 通过: {passed}")
    print(f"❌ 失败: {failed}")
    print(f"📈 成功率: {passed/(passed+failed)*100:.1f}%" if (passed+failed) > 0 else "0%")
    print("="*60)
    
    if failed == 0:
        print("🎉 所有测试通过！")
        return True
    else:
        print("⚠️ 部分测试失败，请检查上述错误信息")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)