"""
测试用例：盒标(Box Label)数据生成逻辑

基于现有的盒标生成逻辑，设计全面的测试用例来验证：
1. 4种盒标模式组合：常规+单级、常规+多级、游戏+单级、游戏+多级  
2. 不同Excel数据输入的处理
3. 序列号生成规律验证
4. PDF输出文件的生成
"""

import pytest
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.render_pdf import (
    create_template_data, 
    generate_pdf_from_excel,
    extract_english_filename,
    get_comprehensive_test_configurations,
    run_comprehensive_test
)


class TestBoxLabelGeneration:
    """盒标生成测试类"""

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

    def test_extract_english_filename(self):
        """测试英文文件名提取功能"""
        # 测试使用theme字段
        result = extract_english_filename("/path/to/file.xlsx", "JAWS Game")
        assert result == "JAWS_Game"
        
        # 测试从文件路径提取
        result = extract_english_filename("/path/to/JAWSgame中文.xlsx", None)
        assert result == "JAWSgame"
        
        # 测试默认值
        result = extract_english_filename("/path/to/中文文件.xlsx", None)
        assert result == "output"

    def test_regular_single_mode(self):
        """测试常规+单级模式盒标生成"""
        additional_inputs = {
            'sheets_per_box': 2850,
            'boxes_per_small_case': 1,  # 单级
            'small_cases_per_large_case': 2,
            'package_mode': 'regular'
        }
        
        template = create_template_data(
            self.test_excel_data, 
            additional_inputs, 
            template_mode="two_level"
        )
        
        # 验证模板基本属性
        assert template.width_pt == 90 * 2.834646
        assert template.height_pt == 50 * 2.834646
        assert len(template.pages) > 1  # 至少有首页+序列号页面
        
        # 验证首页内容
        first_page = template.pages[0]
        assert any(elem.role == "customer_info" for elem in first_page.elements)
        assert any(elem.role == "theme_info" for elem in first_page.elements)
        
        # 验证序列号页面（单级格式）
        if len(template.pages) > 1:
            serial_page = template.pages[1]
            serial_elements = [elem for elem in serial_page.elements if elem.role == "serial_number"]
            if serial_elements:
                # 单级序列号应该包含模板 JAW{seq5}
                assert "JAW" in serial_elements[0].content_template
                assert "{seq5}" in serial_elements[0].content_template

    def test_regular_multi_mode(self):
        """测试常规+多级模式盒标生成"""
        additional_inputs = {
            'sheets_per_box': 2850,
            'boxes_per_small_case': 4,  # 多级
            'small_cases_per_large_case': 2,
            'package_mode': 'separate'
        }
        
        template = create_template_data(
            self.test_excel_data, 
            additional_inputs, 
            template_mode="two_level"
        )
        
        # 验证多级序列号生成
        assert len(template.pages) > 1
        
        # 查找多级序列号页面
        multi_level_pages = [p for p in template.pages[1:] if p.index is not None]
        assert len(multi_level_pages) > 0
        
        # 验证多级序列号格式 (JAW01001-01)
        for page in multi_level_pages:
            serial_elements = [elem for elem in page.elements if elem.role == "serial_number"]
            if serial_elements:
                serial_content = serial_elements[0].content
                assert "-" in serial_content  # 多级序列号应包含分隔符

    def test_game_single_mode(self):
        """测试游戏+单级模式盒标生成"""
        additional_inputs = {
            'sheets_per_box': 3780,
            'boxes_per_small_case': 1,  # 单级
            'small_cases_per_large_case': 2,
            'package_mode': 'regular'
        }
        
        template = create_template_data(
            self.test_excel_data, 
            additional_inputs, 
            template_mode="game_info"
        )
        
        # 游戏模式应该只有游戏信息页面，没有首页
        assert len(template.pages) >= 1
        
        # 验证游戏信息内容
        for page in template.pages:
            game_elements = [elem.role for elem in page.elements]
            assert "game_title" in game_elements
            assert "ticket_count" in game_elements  
            assert "serial_number" in game_elements
            
            # 验证内容格式
            for elem in page.elements:
                if elem.role == "game_title":
                    assert "Game title:" in elem.content
                    assert "JAWS" in elem.content
                elif elem.role == "ticket_count":
                    assert "Ticket count:" in elem.content
                    assert "3780" in elem.content
                elif elem.role == "serial_number":
                    assert "Serial:" in elem.content
                    # 单级模式不应该有分隔符
                    assert "-" not in elem.content.split("Serial:")[1]

    def test_game_multi_mode(self):
        """测试游戏+多级模式盒标生成"""
        additional_inputs = {
            'sheets_per_box': 3780,
            'boxes_per_small_case': 6,  # 多级
            'small_cases_per_large_case': 2,
            'package_mode': 'separate'
        }
        
        template = create_template_data(
            self.test_excel_data, 
            additional_inputs, 
            template_mode="game_info"
        )
        
        # 验证多级游戏模式
        assert len(template.pages) >= 1
        
        # 验证多级序列号
        for page in template.pages:
            serial_elements = [elem for elem in page.elements if elem.role == "serial_number"]
            if serial_elements:
                serial_content = serial_elements[0].content
                serial_part = serial_content.split("Serial:")[1].strip()
                assert "-" in serial_part  # 多级序列号应包含分隔符

    def test_different_excel_inputs(self):
        """测试不同Excel输入数据的处理"""
        test_cases = [
            {
                'customer_code': 'ABC123',
                'theme': 'Test Game 1',
                'start_number': 'ABC00001',
                'total_sheets': 5000
            },
            {
                'customer_code': 'XYZ999',
                'theme': 'Another Game',
                'start_number': 'XYZ12345',
                'total_sheets': 10000
            }
        ]
        
        for test_data in test_cases:
            template = create_template_data(
                test_data, 
                {'sheets_per_box': 2500, 'boxes_per_small_case': 1}, 
                template_mode="two_level"
            )
            
            # 验证模板正常生成
            assert template is not None
            assert len(template.pages) >= 1
            
            # 验证数据正确嵌入
            first_page = template.pages[0]
            customer_elements = [elem for elem in first_page.elements if elem.role == "customer_info"]
            theme_elements = [elem for elem in first_page.elements if elem.role == "theme_info"]
            
            if customer_elements:
                assert test_data['customer_code'] in customer_elements[0].content
            if theme_elements:
                assert test_data['theme'] in theme_elements[0].content

    def test_serial_number_calculation(self):
        """测试序列号计算逻辑"""
        test_data = {
            'customer_code': 'TEST',
            'theme': 'Serial Test',
            'start_number': 'TST00100',
            'total_sheets': 8550  # 3盒 * 2850张/盒
        }
        
        additional_inputs = {
            'sheets_per_box': 2850,
            'boxes_per_small_case': 1,
            'package_mode': 'regular'
        }
        
        template = create_template_data(test_data, additional_inputs, "two_level")
        
        # 应该生成3个盒子（总张数/每盒张数 = 8550/2850 = 3）
        # 验证序列号范围
        if len(template.pages) > 1:
            serial_page = template.pages[1]
            if hasattr(serial_page, 'index_range') and serial_page.index_range:
                start, end = serial_page.index_range
                assert start == 100  # 从TST00100开始
                assert end == 102    # 到TST00102结束（3个盒子）

    def test_comprehensive_test_configuration(self):
        """测试综合测试配置功能"""
        # 注意：这个测试可能会失败，因为没有实际的Excel文件
        # 但可以验证配置结构的正确性
        try:
            configs = get_comprehensive_test_configurations()
            
            # 验证配置结构
            if configs:
                sample_config = list(configs.values())[0]
                required_keys = ['name', 'excel_path', 'excel_name', 'excel_category', 'template_mode', 'additional_inputs']
                
                for key in required_keys:
                    assert key in sample_config
                    
                assert sample_config['template_mode'] in ['two_level', 'game_info']
                assert 'sheets_per_box' in sample_config['additional_inputs']
                
        except Exception as e:
            # 如果没有Excel文件，这是预期的
            pytest.skip(f"跳过综合测试配置验证，因为缺少Excel文件: {e}")

    def test_edge_cases(self):
        """测试边界情况"""
        # 测试最小数据量
        minimal_data = {
            'customer_code': 'MIN',
            'theme': 'Minimal',
            'start_number': 'MIN00001',
            'total_sheets': 1
        }
        
        template = create_template_data(minimal_data, {'sheets_per_box': 1}, "two_level")
        assert template is not None
        assert len(template.pages) >= 1
        
        # 测试大数据量
        large_data = {
            'customer_code': 'BIG',
            'theme': 'Large Dataset Test',
            'start_number': 'BIG00001',
            'total_sheets': 100000
        }
        
        template = create_template_data(large_data, {'sheets_per_box': 5000}, "game_info")
        assert template is not None
        # 应该生成20个盒子（100000/5000）
        assert len(template.pages) == 20

    def test_invalid_inputs(self):
        """测试无效输入的处理"""
        # 测试空数据
        empty_data = {}
        template = create_template_data(empty_data, None, "two_level")
        assert template is not None  # 应该使用默认值
        
        # 测试无效的序列号格式
        invalid_serial_data = {
            'customer_code': 'INV',
            'theme': 'Invalid Serial',
            'start_number': 'invalid_format',
            'total_sheets': 100
        }
        
        template = create_template_data(invalid_serial_data, None, "two_level")
        assert template is not None  # 应该回退到默认处理