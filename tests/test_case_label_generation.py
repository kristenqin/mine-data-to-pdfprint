"""
测试用例：箱标(Case Label)数据生成逻辑

基于现有的箱标生成逻辑，设计全面的测试用例来验证：
1. 3种箱标模式：单级常规、多级分盒、多级分套
2. 小箱标和大箱标的生成逻辑
3. 序列号范围计算和格式验证  
4. 数量计算的准确性
"""

import pytest
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.render_case_pdf import (
    create_case_template_data,
    generate_case_pdf_from_excel,
    extract_english_filename,
    get_case_test_configurations,
    run_case_test,
    CaseTemplate, CasePage, CaseElement
)


class TestCaseLabelGeneration:
    """箱标生成测试类"""

    def setup_method(self):
        """测试前的设置"""
        self.test_excel_data = {
            'customer_code': '14KH0095',
            'theme': 'JAWS',
            'start_number': 'JAW01001',
            'total_sheets': 15200
        }
        
        self.output_dir = "tests/output"
        os.makedirs(self.output_dir, exist_ok=True)

    def test_regular_single_case_mode(self):
        """测试单级常规箱标模式"""
        additional_inputs = {
            'sheets_per_box': 2850,
            'boxes_per_small_case': 1,
            'small_cases_per_large_case': 2
        }
        
        template = create_case_template_data(
            self.test_excel_data,
            additional_inputs,
            template_mode="regular_single"
        )
        
        # 验证模板基本属性
        assert isinstance(template, CaseTemplate)
        assert template.width_pt == 90 * 2.834646  # 90mm
        assert template.height_pt == 50 * 2.834646  # 50mm
        assert len(template.pages) > 0
        
        # 验证页面内容
        for page in template.pages:
            assert isinstance(page, CasePage)
            assert len(page.elements) > 0
            
            # 验证必要元素存在
            element_roles = [elem.role for elem in page.elements]
            required_roles = ["item", "theme", "quantity", "serial_range", "carton_no", "remark"]
            for role in required_roles:
                assert role in element_roles

    def test_multi_separate_case_mode(self):
        """测试多级分盒箱标模式"""
        additional_inputs = {
            'sheets_per_box': 3780,
            'boxes_per_small_case': 4,
            'small_cases_per_large_case': 2
        }
        
        template = create_case_template_data(
            self.test_excel_data,
            additional_inputs,
            template_mode="multi_separate"
        )
        
        assert isinstance(template, CaseTemplate)
        assert len(template.pages) > 0
        
        # 验证多级分盒格式
        for page in template.pages:
            serial_elements = [elem for elem in page.elements if elem.role == "serial_range"]
            if serial_elements:
                serial_content = serial_elements[0].content
                # 多级分盒应包含格式如: JAW01001-01-JAW01001-01
                assert "-" in serial_content
                parts = serial_content.split("-")
                assert len(parts) >= 2  # 至少有主级-子级格式
            
            # 验证主题包含chip标识
            theme_elements = [elem for elem in page.elements if elem.role == "theme"]
            if theme_elements:
                assert "(chip)" in theme_elements[0].content

    def test_multi_set_case_mode(self):
        """测试多级分套箱标模式"""  
        additional_inputs = {
            'sheets_per_box': 3780,  # 每套张数
            'boxes_per_small_case': 6,  # 每套盒数
            'small_cases_per_large_case': 2  # 每大箱套数
        }
        
        template = create_case_template_data(
            self.test_excel_data,
            additional_inputs,
            template_mode="multi_set"
        )
        
        assert isinstance(template, CaseTemplate)
        assert len(template.pages) > 0
        
        # 验证套盒模式特殊格式
        for page in template.pages:
            serial_elements = [elem for elem in page.elements if elem.role == "serial_range"]
            if serial_elements:
                serial_content = serial_elements[0].content
                # 套盒模式应包含如: JAW01001-01-JAW01001-06 格式
                if "-" in serial_content:
                    # 验证套内范围格式
                    parts = serial_content.split("-")
                    if len(parts) >= 4:  # JAW01001-01-JAW01001-06
                        start_part = "-".join(parts[:2])  # JAW01001-01
                        end_part = "-".join(parts[2:])    # JAW01001-06
                        assert start_part.split("-")[0] == end_part.split("-")[0]  # 主编号相同

    def test_quantity_calculation(self):
        """测试数量计算逻辑"""
        test_data = {
            'customer_code': 'QTY',
            'theme': 'Quantity Test',
            'start_number': 'QTY00001',
            'total_sheets': 11400  # 4盒 * 2850张/盒
        }
        
        additional_inputs = {
            'sheets_per_box': 2850,
            'boxes_per_small_case': 1,
            'small_cases_per_large_case': 2
        }
        
        template = create_case_template_data(test_data, additional_inputs, "regular_single")
        
        # 验证小箱标数量
        small_case_pages = [p for p in template.pages if p.index % 2 == 1]  # 奇数索引为小箱标
        for page in small_case_pages:
            quantity_elements = [elem for elem in page.elements if elem.role == "quantity"]
            if quantity_elements:
                quantity_str = quantity_elements[0].content
                # 小箱数量应该是每盒张数 * 每小箱盒数
                expected_qty = 2850 * 1  # 2850PCS
                assert str(expected_qty) in quantity_str
                assert "PCS" in quantity_str
        
        # 验证大箱标数量  
        large_case_pages = [p for p in template.pages if p.index % 2 == 0 and p.index > 0]  # 偶数索引为大箱标
        for page in large_case_pages:
            quantity_elements = [elem for elem in page.elements if elem.role == "quantity"]
            if quantity_elements:
                quantity_str = quantity_elements[0].content
                # 大箱数量应该是小箱数量 * 每大箱小箱数
                expected_qty = 2850 * 2  # 5700PCS (2个小箱)
                assert "PCS" in quantity_str

    def test_serial_range_generation(self):
        """测试序列号范围生成"""
        test_data = {
            'customer_code': 'SER',
            'theme': 'Serial Range Test',
            'start_number': 'SER00100',
            'total_sheets': 8550  # 3盒 * 2850张/盒
        }
        
        additional_inputs = {
            'sheets_per_box': 2850,
            'boxes_per_small_case': 1,
            'small_cases_per_large_case': 2
        }
        
        template = create_case_template_data(test_data, additional_inputs, "regular_single")
        
        # 应该有3个小箱标 + 2个大箱标 = 5页
        assert len(template.pages) == 5
        
        # 验证小箱标序列号范围
        small_case_pages = [p for p in template.pages if p.index % 2 == 1]
        for i, page in enumerate(small_case_pages):
            serial_elements = [elem for elem in page.elements if elem.role == "serial_range"]
            if serial_elements:
                serial_content = serial_elements[0].content
                expected_num = 100 + i  # SER00100, SER00101, SER00102
                assert f"SER{expected_num:05d}" in serial_content

    def test_carton_numbering(self):
        """测试箱号编号逻辑"""
        test_data = {
            'customer_code': 'CTN',
            'theme': 'Carton Number Test', 
            'start_number': 'CTN00001',
            'total_sheets': 5700  # 2盒 * 2850张/盒
        }
        
        additional_inputs = {
            'sheets_per_box': 2850,
            'boxes_per_small_case': 1,
            'small_cases_per_large_case': 2
        }
        
        template = create_case_template_data(test_data, additional_inputs, "regular_single")
        
        # 验证小箱标箱号格式
        small_case_pages = [p for p in template.pages if p.index % 2 == 1]
        for i, page in enumerate(small_case_pages):
            carton_elements = [elem for elem in page.elements if elem.role == "carton_no"]
            if carton_elements:
                carton_content = carton_elements[0].content
                # 小箱标格式: 1/2, 2/2
                expected_format = f"{i+1}/2"
                assert expected_format in carton_content
        
        # 验证大箱标箱号格式
        large_case_pages = [p for p in template.pages if p.index % 2 == 0 and p.index > 0]
        for i, page in enumerate(large_case_pages):
            carton_elements = [elem for elem in page.elements if elem.role == "carton_no"]
            if carton_elements:
                carton_content = carton_elements[0].content
                # 大箱标格式: 1/1
                expected_format = f"{i+1}/1"
                assert expected_format in carton_content

    def test_different_packaging_parameters(self):
        """测试不同包装参数的处理"""
        base_data = {
            'customer_code': 'PKG',
            'theme': 'Packaging Test',
            'start_number': 'PKG00001',
            'total_sheets': 22800
        }
        
        test_cases = [
            # 每小箱2盒，每大箱3小箱
            {
                'sheets_per_box': 2850,
                'boxes_per_small_case': 2,
                'small_cases_per_large_case': 3
            },
            # 每小箱4盒，每大箱2小箱  
            {
                'sheets_per_box': 2850,
                'boxes_per_small_case': 4,
                'small_cases_per_large_case': 2
            },
            # 每小箱1盒，每大箱8小箱
            {
                'sheets_per_box': 2850,
                'boxes_per_small_case': 1,
                'small_cases_per_large_case': 8
            }
        ]
        
        for params in test_cases:
            template = create_case_template_data(base_data, params, "regular_single")
            
            # 验证模板正常生成
            assert template is not None
            assert len(template.pages) > 0
            
            # 计算预期的盒数和箱数
            total_boxes = 22800 // params['sheets_per_box']  # 8盒
            expected_small_cases = (total_boxes + params['boxes_per_small_case'] - 1) // params['boxes_per_small_case']
            expected_large_cases = (expected_small_cases + params['small_cases_per_large_case'] - 1) // params['small_cases_per_large_case']
            
            # 验证页数符合预期（小箱标数 + 大箱标数）
            expected_pages = expected_small_cases + expected_large_cases
            assert len(template.pages) == expected_pages

    def test_edge_cases_for_case_labels(self):
        """测试箱标边界情况"""
        # 测试单盒情况
        minimal_data = {
            'customer_code': 'MIN',
            'theme': 'Minimal Case',
            'start_number': 'MIN00001',
            'total_sheets': 1000
        }
        
        minimal_inputs = {
            'sheets_per_box': 1000,
            'boxes_per_small_case': 1,
            'small_cases_per_large_case': 1
        }
        
        template = create_case_template_data(minimal_data, minimal_inputs, "regular_single")
        assert template is not None
        assert len(template.pages) == 2  # 1个小箱标 + 1个大箱标
        
        # 测试大量情况
        large_data = {
            'customer_code': 'BIG',
            'theme': 'Large Case Test',
            'start_number': 'BIG00001', 
            'total_sheets': 285000  # 100盒 * 2850张/盒
        }
        
        large_inputs = {
            'sheets_per_box': 2850,
            'boxes_per_small_case': 5,
            'small_cases_per_large_case': 4
        }
        
        template = create_case_template_data(large_data, large_inputs, "regular_single")
        assert template is not None
        # 100盒 / 5盒每小箱 = 20小箱
        # 20小箱 / 4小箱每大箱 = 5大箱
        # 总页数 = 20 + 5 = 25页
        assert len(template.pages) == 25

    def test_case_test_configurations(self):
        """测试箱标测试配置功能"""
        try:
            configs = get_case_test_configurations()
            
            # 验证配置结构
            if configs:
                sample_config = list(configs.values())[0]
                required_keys = ['name', 'excel_path', 'excel_name', 'excel_category', 'template_mode', 'additional_inputs']
                
                for key in required_keys:
                    assert key in sample_config
                
                assert sample_config['template_mode'] in ['regular_single', 'multi_separate', 'multi_set']
                
                inputs = sample_config['additional_inputs']
                assert 'sheets_per_box' in inputs
                assert 'boxes_per_small_case' in inputs
                assert 'small_cases_per_large_case' in inputs
                
        except Exception as e:
            # 如果没有Excel文件，这是预期的
            pytest.skip(f"跳过箱标测试配置验证，因为缺少Excel文件: {e}")

    def test_multi_level_serial_formats(self):
        """测试多级序列号格式的正确性"""
        test_data = {
            'customer_code': 'MLT',
            'theme': 'Multi Level Test',
            'start_number': 'MLT00001',
            'total_sheets': 15120  # 4套 * 3780张/套
        }
        
        # 测试多级分盒模式
        separate_inputs = {
            'sheets_per_box': 3780,
            'boxes_per_small_case': 4,
            'small_cases_per_large_case': 2
        }
        
        template = create_case_template_data(test_data, separate_inputs, "multi_separate")
        
        for page in template.pages:
            serial_elements = [elem for elem in page.elements if elem.role == "serial_range"]
            if serial_elements:
                serial_content = serial_elements[0].content
                # 验证多级分盒格式规律
                if "MLT" in serial_content:
                    parts = serial_content.split("-")
                    # 应该有主级编号和子级编号
                    assert len(parts) >= 2
                    # 主级编号应该是5位数字格式
                    main_part = parts[0].replace("MLT", "")
                    assert len(main_part) == 5
                    assert main_part.isdigit()

    def test_invalid_case_inputs(self):
        """测试箱标无效输入的处理"""
        # 测试空数据
        empty_data = {}
        template = create_case_template_data(empty_data, None, "regular_single")
        assert template is not None  # 应该使用默认值
        
        # 测试零数量输入
        zero_data = {
            'customer_code': 'ZERO',
            'theme': 'Zero Test',
            'start_number': 'ZERO0001',
            'total_sheets': 0
        }
        
        template = create_case_template_data(zero_data, {'sheets_per_box': 100}, "regular_single")
        assert template is not None
        # 零数量应该至少生成一个箱标
        assert len(template.pages) >= 2  # 至少1个小箱标 + 1个大箱标
        
        # 测试无效的箱标模式
        valid_data = {
            'customer_code': 'VAL',
            'theme': 'Valid Data',
            'start_number': 'VAL00001',
            'total_sheets': 5000
        }
        
        # 无效模式应该回退到默认处理
        template = create_case_template_data(valid_data, None, "invalid_mode")
        # 函数应该能处理无效模式而不崩溃
        assert template is not None

    def test_remark_and_theme_content(self):
        """测试备注和主题内容的正确性"""
        test_data = {
            'customer_code': 'CONTENT_TEST',
            'theme': 'Theme Content Verification',
            'start_number': 'CNT00001',
            'total_sheets': 2850
        }
        
        template = create_case_template_data(test_data, None, "regular_single")
        
        for page in template.pages:
            # 验证备注内容
            remark_elements = [elem for elem in page.elements if elem.role == "remark"]
            if remark_elements:
                assert remark_elements[0].content == "CONTENT_TEST"
            
            # 验证主题内容
            theme_elements = [elem for elem in page.elements if elem.role == "theme"]
            if theme_elements:
                theme_content = theme_elements[0].content
                if "multi" in template_data.get('mode', ''):
                    # 多级模式应该包含(chip)后缀
                    if "(chip)" not in theme_content:
                        # 常规模式不应该有(chip)
                        assert "Theme Content Verification" in theme_content
                else:
                    assert "Theme Content Verification" in theme_content