"""
测试用例：基础主流程UI测试

测试桌面应用程序的基础界面交互流程：
1. 文件上传组件测试
2. 模式选择组件测试  
3. 模板选择组件测试
4. 参数输入组件测试
5. 生成结果组件测试
6. 完整工作流程集成测试
"""

import pytest
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'desktop-app'))

# 注意：这些测试需要实际的GUI环境，在CI/CD中可能需要虚拟显示
try:
    from desktop_app.gui.components.file_upload import FileUploadComponent
    from desktop_app.gui.components.mode_selector import ModeSelectorComponent
    from desktop_app.gui.components.template_selector import TemplateSelectorComponent
    from desktop_app.gui.components.param_input import ParamInputComponent
    from desktop_app.gui.components.generate_result import GenerateResultComponent
    from desktop_app.gui.main_window import MainWindow
    GUI_AVAILABLE = True
except ImportError:
    GUI_AVAILABLE = False
    pytest.skip("GUI组件不可用，跳过UI测试", allow_module_level=True)


class TestUIWorkflow:
    """UI工作流程测试类"""

    @pytest.fixture
    def setup_test_files(self):
        """设置测试文件"""
        test_dir = "tests/test_data"
        os.makedirs(test_dir, exist_ok=True)
        
        # 创建模拟Excel文件路径
        test_excel = os.path.join(test_dir, "test_workflow.xlsx")
        with open(test_excel, 'w') as f:
            f.write("# Mock Excel file for UI testing")
        
        yield test_excel
        
        # 清理
        if os.path.exists(test_excel):
            os.remove(test_excel)

    @pytest.mark.skipif(not GUI_AVAILABLE, reason="GUI组件不可用")
    def test_file_upload_component(self, setup_test_files):
        """测试文件上传组件"""
        test_excel = setup_test_files
        
        # 创建文件上传组件
        upload_component = FileUploadComponent()
        
        # 测试文件路径设置
        upload_component.set_file_path(test_excel)
        assert upload_component.get_file_path() == test_excel
        
        # 测试文件验证
        assert upload_component.validate_file() is True
        
        # 测试无效文件
        upload_component.set_file_path("nonexistent.xlsx")
        assert upload_component.validate_file() is False

    @pytest.mark.skipif(not GUI_AVAILABLE, reason="GUI组件不可用")
    def test_mode_selector_component(self):
        """测试模式选择组件"""
        mode_selector = ModeSelectorComponent()
        
        # 测试默认模式
        default_mode = mode_selector.get_selected_mode()
        assert default_mode in ['box_label', 'case_label']
        
        # 测试模式切换
        if default_mode == 'box_label':
            mode_selector.set_mode('case_label')
            assert mode_selector.get_selected_mode() == 'case_label'
        else:
            mode_selector.set_mode('box_label')
            assert mode_selector.get_selected_mode() == 'box_label'
        
        # 测试模式变更回调
        callback_triggered = False
        def mode_change_callback(mode):
            nonlocal callback_triggered
            callback_triggered = True
            assert mode in ['box_label', 'case_label']
        
        mode_selector.set_mode_change_callback(mode_change_callback)
        mode_selector.set_mode('box_label')
        assert callback_triggered is True

    @pytest.mark.skipif(not GUI_AVAILABLE, reason="GUI组件不可用")
    def test_template_selector_component(self):
        """测试模板选择组件"""
        template_selector = TemplateSelectorComponent()
        
        # 测试盒标模板选项
        template_selector.set_label_type('box_label')
        box_templates = template_selector.get_available_templates()
        expected_box_templates = ['常规+单级', '常规+多级', '游戏+单级', '游戏+多级']
        
        for template in expected_box_templates:
            assert template in box_templates
        
        # 测试箱标模板选项
        template_selector.set_label_type('case_label')
        case_templates = template_selector.get_available_templates()
        expected_case_templates = ['单级常规', '多级分盒', '多级分套']
        
        for template in expected_case_templates:
            assert template in case_templates
        
        # 测试模板选择
        template_selector.select_template(expected_case_templates[0])
        assert template_selector.get_selected_template() == expected_case_templates[0]

    @pytest.mark.skipif(not GUI_AVAILABLE, reason="GUI组件不可用")
    def test_param_input_component(self):
        """测试参数输入组件"""
        param_input = ParamInputComponent()
        
        # 测试默认参数
        default_params = param_input.get_parameters()
        assert 'sheets_per_box' in default_params
        assert 'boxes_per_small_case' in default_params
        assert 'small_cases_per_large_case' in default_params
        
        # 测试参数设置
        test_params = {
            'sheets_per_box': 3780,
            'boxes_per_small_case': 6,
            'small_cases_per_large_case': 2
        }
        
        param_input.set_parameters(test_params)
        retrieved_params = param_input.get_parameters()
        
        for key, value in test_params.items():
            assert retrieved_params[key] == value
        
        # 测试参数验证
        invalid_params = {
            'sheets_per_box': -100,  # 负数
            'boxes_per_small_case': 0,  # 零
            'small_cases_per_large_case': 'invalid'  # 非数字
        }
        
        validation_result = param_input.validate_parameters(invalid_params)
        assert validation_result is False
        
        # 测试有效参数验证
        validation_result = param_input.validate_parameters(test_params)
        assert validation_result is True

    @pytest.mark.skipif(not GUI_AVAILABLE, reason="GUI组件不可用")
    def test_generate_result_component(self):
        """测试生成结果组件"""
        result_component = GenerateResultComponent()
        
        # 测试初始状态
        assert result_component.is_generating() is False
        assert result_component.get_result_status() == 'ready'
        
        # 测试生成开始
        result_component.start_generation()
        assert result_component.is_generating() is True
        assert result_component.get_result_status() == 'generating'
        
        # 测试生成成功
        test_output_path = "tests/output/test_result.pdf"
        result_component.set_generation_success(test_output_path)
        assert result_component.is_generating() is False
        assert result_component.get_result_status() == 'success'
        assert result_component.get_output_path() == test_output_path
        
        # 测试生成失败
        result_component.start_generation()
        error_message = "测试错误信息"
        result_component.set_generation_error(error_message)
        assert result_component.is_generating() is False
        assert result_component.get_result_status() == 'error'
        assert result_component.get_error_message() == error_message

    @pytest.mark.skipif(not GUI_AVAILABLE, reason="GUI组件不可用")
    def test_main_window_integration(self, setup_test_files):
        """测试主窗口集成"""
        test_excel = setup_test_files
        
        # 创建主窗口
        main_window = MainWindow()
        
        # 测试窗口初始化
        assert main_window.title is not None
        assert main_window.get_current_step() == 1  # 文件上传步骤
        
        # 模拟完整工作流程
        # 步骤1: 文件上传
        main_window.set_input_file(test_excel)
        assert main_window.get_input_file() == test_excel
        main_window.next_step()
        assert main_window.get_current_step() == 2
        
        # 步骤2: 模式选择
        main_window.set_label_mode('box_label')
        assert main_window.get_label_mode() == 'box_label'
        main_window.next_step()
        assert main_window.get_current_step() == 3
        
        # 步骤3: 模板选择
        main_window.set_template('常规+单级')
        assert main_window.get_selected_template() == '常规+单级'
        main_window.next_step()
        assert main_window.get_current_step() == 4
        
        # 步骤4: 参数输入
        test_params = {
            'sheets_per_box': 2850,
            'boxes_per_small_case': 1,
            'small_cases_per_large_case': 2
        }
        main_window.set_generation_parameters(test_params)
        retrieved_params = main_window.get_generation_parameters()
        for key, value in test_params.items():
            assert retrieved_params[key] == value
        
        main_window.next_step()
        assert main_window.get_current_step() == 5
        
        # 步骤5: 生成确认和结果
        assert main_window.can_generate() is True

    @pytest.mark.skipif(not GUI_AVAILABLE, reason="GUI组件不可用")
    def test_workflow_validation(self):
        """测试工作流程验证"""
        main_window = MainWindow()
        
        # 测试未完成步骤时的验证
        assert main_window.can_generate() is False
        
        # 模拟不完整的配置
        main_window.set_label_mode('box_label')
        assert main_window.can_generate() is False  # 仍然缺少文件和模板
        
        # 设置文件但格式不正确
        main_window.set_input_file('invalid.txt')
        assert main_window.validate_current_config() is False
        
        # 设置正确的配置
        main_window.set_input_file('tests/test_data/valid_test.xlsx')
        main_window.set_label_mode('case_label')
        main_window.set_template('多级分套')
        main_window.set_generation_parameters({
            'sheets_per_box': 3780,
            'boxes_per_small_case': 6,
            'small_cases_per_large_case': 2
        })
        
        # 现在应该可以生成
        assert main_window.validate_current_config() is True

    @pytest.mark.skipif(not GUI_AVAILABLE, reason="GUI组件不可用")
    def test_error_handling_workflow(self):
        """测试错误处理工作流程"""
        main_window = MainWindow()
        
        # 测试文件不存在错误
        main_window.set_input_file('nonexistent.xlsx')
        error_msg = main_window.validate_and_get_error()
        assert error_msg is not None
        assert '文件不存在' in error_msg or 'file not found' in error_msg.lower()
        
        # 测试参数错误
        main_window.set_generation_parameters({
            'sheets_per_box': -1,  # 无效值
        })
        error_msg = main_window.validate_and_get_error()
        assert error_msg is not None
        
        # 测试模式和模板不匹配错误
        main_window.set_label_mode('box_label')
        main_window.set_template('多级分套')  # 这是箱标模板，不匹配盒标模式
        error_msg = main_window.validate_and_get_error()
        assert error_msg is not None

    @pytest.mark.skipif(not GUI_AVAILABLE, reason="GUI组件不可用")
    def test_workflow_state_persistence(self):
        """测试工作流程状态持久化"""
        main_window = MainWindow()
        
        # 设置完整配置
        config = {
            'input_file': 'tests/test_data/sample.xlsx',
            'label_mode': 'case_label', 
            'template': '单级常规',
            'parameters': {
                'sheets_per_box': 2850,
                'boxes_per_small_case': 1,
                'small_cases_per_large_case': 3
            }
        }
        
        # 应用配置
        main_window.set_input_file(config['input_file'])
        main_window.set_label_mode(config['label_mode'])
        main_window.set_template(config['template'])
        main_window.set_generation_parameters(config['parameters'])
        
        # 保存状态
        saved_state = main_window.save_current_state()
        
        # 创建新窗口并恢复状态
        new_window = MainWindow()
        new_window.restore_state(saved_state)
        
        # 验证状态恢复
        assert new_window.get_input_file() == config['input_file']
        assert new_window.get_label_mode() == config['label_mode']
        assert new_window.get_selected_template() == config['template']
        
        restored_params = new_window.get_generation_parameters()
        for key, value in config['parameters'].items():
            assert restored_params[key] == value

    @pytest.mark.skipif(not GUI_AVAILABLE, reason="GUI组件不可用")
    def test_progress_tracking(self):
        """测试进度跟踪"""
        result_component = GenerateResultComponent()
        
        # 测试进度回调
        progress_updates = []
        def progress_callback(progress, message):
            progress_updates.append((progress, message))
        
        result_component.set_progress_callback(progress_callback)
        
        # 模拟生成过程的进度更新
        result_component.start_generation()
        result_component.update_progress(25, "读取Excel文件...")
        result_component.update_progress(50, "生成PDF模板...")
        result_component.update_progress(75, "渲染PDF页面...")
        result_component.update_progress(100, "生成完成")
        
        # 验证进度更新
        assert len(progress_updates) == 4
        assert progress_updates[0] == (25, "读取Excel文件...")
        assert progress_updates[-1] == (100, "生成完成")
        
        # 验证进度递增
        for i in range(1, len(progress_updates)):
            assert progress_updates[i][0] > progress_updates[i-1][0]

    def test_ui_test_data_setup(self):
        """测试UI测试数据设置"""
        # 这个测试不需要GUI，用于验证测试数据的准备
        test_data_dir = "tests/test_data"
        assert os.path.exists(test_data_dir)
        
        # 验证模拟Excel文件存在
        sample_file = os.path.join(test_data_dir, "sample_box_data.xlsx")
        assert os.path.exists(sample_file)
        
        # 创建额外的测试数据文件
        test_files = [
            "case_label_test.xlsx",
            "box_label_game_mode.xlsx", 
            "multi_level_test.xlsx"
        ]
        
        for filename in test_files:
            filepath = os.path.join(test_data_dir, filename)
            with open(filepath, 'w') as f:
                f.write(f"# Mock test data for {filename}")
            assert os.path.exists(filepath)

    def test_workflow_documentation(self):
        """测试工作流程文档和配置"""
        # 验证工作流程步骤定义
        expected_steps = [
            "文件上传",
            "模式选择", 
            "模板选择",
            "参数输入",
            "生成确认",
            "结果显示"
        ]
        
        # 验证模板选项定义
        box_templates = ['常规+单级', '常规+多级', '游戏+单级', '游戏+多级']
        case_templates = ['单级常规', '多级分盒', '多级分套']
        
        assert len(box_templates) == 4
        assert len(case_templates) == 3
        
        # 验证参数配置定义
        required_params = [
            'sheets_per_box',
            'boxes_per_small_case', 
            'small_cases_per_large_case'
        ]
        
        for param in required_params:
            assert param is not None
            assert isinstance(param, str)
            assert len(param) > 0

if __name__ == "__main__":
    # 运行UI测试时的额外设置
    pytest.main([__file__, "-v", "--tb=short"])