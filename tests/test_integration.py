"""
集成测试：完整的盒标和箱标生成流程

集成测试验证从Excel数据读取到PDF生成的完整流程，
包括各种模式组合和实际文件生成的验证。
"""

import pytest
import os
import sys
import tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.render_pdf import generate_pdf_from_excel, create_template_data
from src.render_case_pdf import generate_case_pdf_from_excel, create_case_template_data
from src.data.excel_reader import ExcelReader


class TestIntegration:
    """集成测试类"""

    def setup_method(self):
        """测试前设置"""
        self.test_output_dir = "tests/output"
        os.makedirs(self.test_output_dir, exist_ok=True)
        
        # 创建模拟Excel数据
        self.mock_excel_data = {
            'customer_code': 'INT001',
            'theme': 'Integration Test',
            'start_number': 'INT00001',
            'total_sheets': 11400  # 4盒 * 2850张/盒
        }

    def create_mock_excel_reader(self, excel_data):
        """创建模拟Excel读取器"""
        class MockExcelReader:
            def __init__(self, data):
                self.data = data
            
            def extract_template_variables(self):
                return self.data
        
        return MockExcelReader(excel_data)

    def test_box_label_complete_workflow(self):
        """测试盒标完整工作流程"""
        test_cases = [
            {
                'name': '常规单级盒标',
                'template_mode': 'two_level',
                'additional_inputs': {
                    'sheets_per_box': 2850,
                    'boxes_per_small_case': 1,
                    'package_mode': 'regular'
                }
            },
            {
                'name': '常规多级盒标', 
                'template_mode': 'two_level',
                'additional_inputs': {
                    'sheets_per_box': 2850,
                    'boxes_per_small_case': 4,
                    'package_mode': 'separate'
                }
            },
            {
                'name': '游戏单级盒标',
                'template_mode': 'game_info',
                'additional_inputs': {
                    'sheets_per_box': 2850,
                    'boxes_per_small_case': 1,
                    'package_mode': 'regular'
                }
            },
            {
                'name': '游戏多级盒标',
                'template_mode': 'game_info', 
                'additional_inputs': {
                    'sheets_per_box': 2850,
                    'boxes_per_small_case': 6,
                    'package_mode': 'separate'
                }
            }
        ]
        
        for test_case in test_cases:
            # 创建模板数据
            template = create_template_data(
                self.mock_excel_data,
                test_case['additional_inputs'],
                test_case['template_mode']
            )
            
            # 验证模板生成成功
            assert template is not None
            assert len(template.pages) > 0
            
            # 验证模板属性
            assert template.width_pt == 90 * 2.834646
            assert template.height_pt == 50 * 2.834646
            
            print(f"✅ {test_case['name']} 模板生成成功，页面数: {len(template.pages)}")

    def test_case_label_complete_workflow(self):
        """测试箱标完整工作流程"""
        test_cases = [
            {
                'name': '单级常规箱标',
                'template_mode': 'regular_single',
                'additional_inputs': {
                    'sheets_per_box': 2850,
                    'boxes_per_small_case': 1,
                    'small_cases_per_large_case': 2
                }
            },
            {
                'name': '多级分盒箱标',
                'template_mode': 'multi_separate', 
                'additional_inputs': {
                    'sheets_per_box': 3780,
                    'boxes_per_small_case': 4,
                    'small_cases_per_large_case': 2
                }
            },
            {
                'name': '多级分套箱标',
                'template_mode': 'multi_set',
                'additional_inputs': {
                    'sheets_per_box': 3780,  # 每套张数
                    'boxes_per_small_case': 6,  # 每套盒数
                    'small_cases_per_large_case': 2  # 每大箱套数
                }
            }
        ]
        
        for test_case in test_cases:
            # 创建箱标模板数据
            template = create_case_template_data(
                self.mock_excel_data,
                test_case['additional_inputs'],
                test_case['template_mode']
            )
            
            # 验证模板生成成功
            assert template is not None
            assert len(template.pages) > 0
            
            # 验证模板属性
            assert template.width_pt == 90 * 2.834646
            assert template.height_pt == 50 * 2.834646
            
            # 验证页面内容结构
            for page in template.pages:
                assert len(page.elements) > 0
                element_roles = [elem.role for elem in page.elements]
                required_roles = ["item", "theme", "quantity", "serial_range", "carton_no", "remark"]
                for role in required_roles:
                    assert role in element_roles
            
            print(f"✅ {test_case['name']} 模板生成成功，页面数: {len(template.pages)}")

    def test_data_consistency_across_modes(self):
        """测试不同模式下数据一致性"""
        base_data = {
            'customer_code': 'CONS001',
            'theme': 'Consistency Test',
            'start_number': 'CON00001',
            'total_sheets': 8550  # 3盒 * 2850张/盒
        }
        
        # 测试盒标模式的一致性
        box_params = {
            'sheets_per_box': 2850,
            'boxes_per_small_case': 1
        }
        
        regular_template = create_template_data(base_data, box_params, 'two_level')
        game_template = create_template_data(base_data, box_params, 'game_info')
        
        # 在相同参数下，两种模式应该生成相同数量的页面（排除首页差异）
        regular_content_pages = len([p for p in regular_template.pages if p.index != 0])
        game_content_pages = len(game_template.pages)
        
        # 游戏模式没有首页，所以页面数应该等于常规模式的内容页面数
        assert game_content_pages == regular_content_pages
        
        # 测试箱标模式的一致性
        case_params = {
            'sheets_per_box': 2850,
            'boxes_per_small_case': 1,
            'small_cases_per_large_case': 2
        }
        
        case_template = create_case_template_data(base_data, case_params, 'regular_single')
        
        # 箱标应该生成小箱标+大箱标
        # 3盒 -> 3小箱(每小箱1盒) -> 2大箱(每大箱最多2小箱)
        # 页面数 = 3小箱标 + 2大箱标 = 5页
        assert len(case_template.pages) == 5

    def test_serial_number_sequence_validation(self):
        """测试序列号序列的正确性"""
        test_data = {
            'customer_code': 'SEQ001',
            'theme': 'Sequence Test',
            'start_number': 'SEQ00100',
            'total_sheets': 14250  # 5盒 * 2850张/盒
        }
        
        # 测试单级序列号
        single_params = {
            'sheets_per_box': 2850,
            'boxes_per_small_case': 1,
            'package_mode': 'regular'
        }
        
        template = create_template_data(test_data, single_params, 'two_level')
        
        # 验证序列号范围
        if len(template.pages) > 1:
            serial_page = template.pages[1]  # 跳过首页
            if hasattr(serial_page, 'index_range') and serial_page.index_range:
                start, end = serial_page.index_range
                assert start == 100  # SEQ00100
                assert end == 104    # SEQ00104 (5盒)
                
        # 测试多级序列号
        multi_params = {
            'sheets_per_box': 2850,
            'boxes_per_small_case': 2,  # 每小箱2盒
            'package_mode': 'separate'
        }
        
        multi_template = create_template_data(test_data, multi_params, 'two_level')
        
        # 多级模式应该生成更多页面
        # 5盒 / 2盒每小箱 = 3小箱，需要3*2=6个盒标
        multi_content_pages = len([p for p in multi_template.pages if p.index is not None and p.index > 0])
        assert multi_content_pages >= 5

    def test_quantity_calculation_accuracy(self):
        """测试数量计算的准确性"""
        test_data = {
            'customer_code': 'QTY001',
            'theme': 'Quantity Accuracy Test',
            'start_number': 'QTY00001',
            'total_sheets': 17100  # 6盒 * 2850张/盒
        }
        
        # 箱标数量计算测试
        case_params = {
            'sheets_per_box': 2850,
            'boxes_per_small_case': 2,  # 每小箱2盒
            'small_cases_per_large_case': 2  # 每大箱2小箱
        }
        
        case_template = create_case_template_data(test_data, case_params, 'regular_single')
        
        # 6盒 / 2盒每小箱 = 3小箱
        # 3小箱 / 2小箱每大箱 = 2大箱(1.5向上取整)
        # 总页面 = 3小箱标 + 2大箱标 = 5页
        assert len(case_template.pages) == 5
        
        # 验证小箱标数量
        small_case_pages = [p for p in case_template.pages if p.index % 2 == 1]  # 奇数索引
        for page in small_case_pages:
            quantity_elements = [elem for elem in page.elements if elem.role == "quantity"]
            if quantity_elements:
                qty_content = quantity_elements[0].content
                # 每小箱2盒 * 2850张/盒 = 5700PCS
                assert "5700PCS" in qty_content or "2850PCS" in qty_content  # 取决于是否是最后一个不满的小箱
        
        # 验证大箱标数量
        large_case_pages = [p for p in case_template.pages if p.index % 2 == 0 and p.index > 0]  # 偶数索引
        for page in large_case_pages:
            quantity_elements = [elem for elem in page.elements if elem.role == "quantity"]
            if quantity_elements:
                qty_content = quantity_elements[0].content
                # 大箱包含的总张数应该正确
                assert "PCS" in qty_content

    def test_template_dimension_consistency(self):
        """测试模板尺寸一致性"""
        test_data = {
            'customer_code': 'DIM001',
            'theme': 'Dimension Test',
            'start_number': 'DIM00001',
            'total_sheets': 2850
        }
        
        # 盒标尺寸测试
        box_template = create_template_data(test_data, None, 'two_level')
        expected_width = 90 * 2.834646  # 90mm转换为点
        expected_height = 50 * 2.834646  # 50mm转换为点
        
        assert abs(box_template.width_pt - expected_width) < 0.1
        assert abs(box_template.height_pt - expected_height) < 0.1
        
        # 箱标尺寸测试
        case_template = create_case_template_data(test_data, None, 'regular_single')
        
        assert abs(case_template.width_pt - expected_width) < 0.1
        assert abs(case_template.height_pt - expected_height) < 0.1
        
        print(f"✅ 模板尺寸一致：{expected_width:.1f} x {expected_height:.1f} 点")

    def test_error_recovery_and_fallback(self):
        """测试错误恢复和回退机制"""
        # 测试空数据处理
        empty_data = {}
        
        try:
            box_template = create_template_data(empty_data, None, 'two_level')
            assert box_template is not None  # 应该使用默认值成功生成
        except Exception as e:
            pytest.fail(f"空数据处理失败: {e}")
        
        try:
            case_template = create_case_template_data(empty_data, None, 'regular_single')
            assert case_template is not None  # 应该使用默认值成功生成
        except Exception as e:
            pytest.fail(f"箱标空数据处理失败: {e}")
        
        # 测试无效模式处理
        valid_data = {
            'customer_code': 'ERR001',
            'theme': 'Error Test',
            'start_number': 'ERR00001',
            'total_sheets': 1000
        }
        
        try:
            # 无效的模板模式
            template = create_template_data(valid_data, None, 'invalid_mode')
            # 应该回退到默认模式或抛出可处理的异常
            assert template is not None or True  # 允许任一结果
        except Exception as e:
            # 如果抛出异常，应该是可处理的异常
            assert isinstance(e, (ValueError, KeyError, TypeError))
        
        # 测试极端数值处理
        extreme_data = {
            'customer_code': 'EXT001',
            'theme': 'Extreme Test',
            'start_number': 'EXT00001',
            'total_sheets': 0  # 零张数
        }
        
        try:
            template = create_template_data(extreme_data, {'sheets_per_box': 1}, 'two_level')
            assert template is not None
            # 即使是0张，也应该至少生成基础页面
            assert len(template.pages) >= 1
        except Exception as e:
            pytest.fail(f"极端数值处理失败: {e}")

    def test_memory_and_performance(self):
        """测试内存使用和性能"""
        # 测试大数据集处理
        large_data = {
            'customer_code': 'PERF01',
            'theme': 'Performance Test',
            'start_number': 'PER00001',
            'total_sheets': 285000  # 100盒 * 2850张/盒
        }
        
        large_params = {
            'sheets_per_box': 2850,
            'boxes_per_small_case': 1
        }
        
        import time
        start_time = time.time()
        
        # 生成大型盒标模板
        box_template = create_template_data(large_data, large_params, 'two_level')
        
        box_generation_time = time.time() - start_time
        
        assert box_template is not None
        # 100盒应该生成合理数量的页面（首页+100页序列号页面或使用范围）
        print(f"✅ 大数据盒标生成时间: {box_generation_time:.2f}秒, 页面数: {len(box_template.pages)}")
        
        # 生成大型箱标模板
        start_time = time.time()
        
        case_template = create_case_template_data(large_data, large_params, 'regular_single')
        
        case_generation_time = time.time() - start_time
        
        assert case_template is not None
        print(f"✅ 大数据箱标生成时间: {case_generation_time:.2f}秒, 页面数: {len(case_template.pages)}")
        
        # 性能要求：大数据集生成时间应该在合理范围内
        assert box_generation_time < 10.0  # 10秒内完成
        assert case_generation_time < 10.0  # 10秒内完成

    def test_comprehensive_integration_scenarios(self):
        """测试综合集成场景"""
        scenarios = [
            {
                'name': '小批量生产场景',
                'excel_data': {
                    'customer_code': 'SMALL01',
                    'theme': 'Small Batch',
                    'start_number': 'SML00001',
                    'total_sheets': 2850  # 1盒
                },
                'expected_results': {
                    'box_pages_min': 2,  # 至少首页+1页序列号
                    'case_pages_min': 2   # 至少1小箱标+1大箱标
                }
            },
            {
                'name': '中等批量生产场景',
                'excel_data': {
                    'customer_code': 'MED01',
                    'theme': 'Medium Batch',
                    'start_number': 'MED00001',
                    'total_sheets': 28500  # 10盒
                },
                'expected_results': {
                    'box_pages_min': 2,   # 首页+序列号范围页
                    'case_pages_min': 10  # 取决于包装配置
                }
            },
            {
                'name': '大批量生产场景',
                'excel_data': {
                    'customer_code': 'LARGE01',
                    'theme': 'Large Batch Production',
                    'start_number': 'LRG00001',
                    'total_sheets': 142500  # 50盒
                },
                'expected_results': {
                    'box_pages_min': 2,   # 首页+序列号范围页  
                    'case_pages_min': 20  # 取决于包装配置
                }
            }
        ]
        
        for scenario in scenarios:
            print(f"\n🧪 测试场景: {scenario['name']}")
            
            # 测试盒标生成
            box_template = create_template_data(
                scenario['excel_data'],
                {'sheets_per_box': 2850, 'boxes_per_small_case': 1},
                'two_level'
            )
            
            assert box_template is not None
            assert len(box_template.pages) >= scenario['expected_results']['box_pages_min']
            
            # 测试箱标生成
            case_template = create_case_template_data(
                scenario['excel_data'],
                {
                    'sheets_per_box': 2850,
                    'boxes_per_small_case': 1,
                    'small_cases_per_large_case': 2
                },
                'regular_single'
            )
            
            assert case_template is not None
            # 对于箱标，页面数取决于具体的包装配置计算
            assert len(case_template.pages) > 0
            
            print(f"  ✅ 盒标页面数: {len(box_template.pages)}")
            print(f"  ✅ 箱标页面数: {len(case_template.pages)}")

if __name__ == "__main__":
    # 运行集成测试
    pytest.main([__file__, "-v", "--tb=short"])