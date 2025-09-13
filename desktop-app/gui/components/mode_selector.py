#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
包装模式选择步骤组件
"""

import tkinter as tk
from tkinter import ttk

from gui.components.base_step import BaseStep


class ModeSelectorStep(BaseStep):
    """包装模式选择步骤"""
    
    def __init__(self, parent, app_data, title="选择包装模式"):
        self.mode_var = tk.StringVar()
        self.mode_frames = {}
        super().__init__(parent, app_data, title)
    
    def setup_content(self):
        """设置步骤具体内容"""
        # 说明文本
        info_label = tk.Label(
            self.content_frame, 
            text="请选择适合的包装模式，这将影响序列号格式和箱标样式",
            font=("Arial", 11)
        )
        info_label.pack(pady=(0, 20))
        
        # 模式选择区域 - 添加滚动条支持
        modes_frame = ttk.LabelFrame(self.content_frame, text="包装模式", padding=10)
        modes_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 创建可滚动的Canvas和Scrollbar
        canvas = tk.Canvas(modes_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(modes_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # 绑定鼠标滚轮事件
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        
        canvas.bind_all("<MouseWheel>", _on_mousewheel)  # Windows
        canvas.bind_all("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))  # Linux
        canvas.bind_all("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))   # Linux
        
        # 布局Canvas和Scrollbar
        canvas.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side="right", fill="y", pady=10)
        
        # 模式选项
        modes = [
            {
                'value': 'regular',
                'title': '常规模式（单级）',
                'description': '适用于简单包装，使用单级序列号\n序列号格式：JAW01001, JAW01002...\n箱标类型：常规单级箱标',
                'example': '示例：每盒2850张，序列号 LAN01001, LAN01002, LAN01003...'
            },
            {
                'value': 'separate',
                'title': '分盒模式（多级）', 
                'description': '适用于分盒包装，使用多级序列号\n序列号格式：JAW01001-01, JAW01001-02...\n箱标类型：多级分盒箱标',
                'example': '示例：每盒2850张，每小箱4盒\n序列号 LAN01001-01, LAN01001-02, LAN01002-01...'
            },
            {
                'value': 'set', 
                'title': '套盒模式（多级）',
                'description': '适用于套装包装，使用多级序列号\n序列号格式：JAW01001-01, JAW01001-02...\n箱标类型：多级分套箱标',
                'example': '示例：每套6盒，每小箱1套\n序列号 JAW01001-01, JAW01001-02, JAW01001-03...'
            },
            {
                'value': 'set_overweight',
                'title': '套盒模式（超重）',
                'description': '适用于超重套装包装，一套分多箱\n序列号格式：JAW01001-01, JAW01001-02...\n箱标类型：超重分套箱标',
                'example': '示例：每套6盒分3箱，每箱2盒\n箱号：1-1, 1-2, 1-3, 2-1, 2-2, 2-3...'
            }
        ]
        
        for i, mode in enumerate(modes):
            # 单选按钮和标题 - 使用scrollable_frame作为父容器
            mode_frame = ttk.Frame(scrollable_frame)
            mode_frame.pack(fill=tk.X, pady=(0, 15))
            
            # 单选按钮
            radio_btn = ttk.Radiobutton(
                mode_frame,
                text=mode['title'],
                variable=self.mode_var,
                value=mode['value'],
                command=self.on_mode_change
            )
            radio_btn.pack(anchor=tk.W)
            
            # 描述信息
            desc_frame = ttk.Frame(mode_frame)
            desc_frame.pack(fill=tk.X, padx=(20, 0), pady=(5, 0))
            
            desc_label = ttk.Label(
                desc_frame,
                text=mode['description']
            )
            desc_label.pack(anchor=tk.W)
            
            # 示例信息
            example_label = ttk.Label(
                desc_frame,
                text=mode['example']
            )
            example_label.pack(anchor=tk.W, pady=(3, 0))
            
            self.mode_frames[mode['value']] = mode_frame
        
        # 详细说明区域 - 减小高度为滚动区域留出更多空间
        detail_frame = ttk.LabelFrame(self.content_frame, text="模式详细说明", padding=15)
        detail_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.detail_text = tk.Text(
            detail_frame,
            height=6,
            wrap=tk.WORD,
            state='disabled',
            font=("Arial", 10),
            bg='#f8f8f8'
        )
        self.detail_text.pack(fill=tk.X)
        
        # 绑定变量变化事件
        self.mode_var.trace_add('write', self.update_detail)
        
        # 默认选择第一个模式
        self.mode_var.set('regular')
        self.update_detail()
    
    def on_mode_change(self):
        """模式变化处理"""
        self.clear_error()
        self.update_detail()
    
    def update_detail(self, *args):
        """更新详细说明"""
        mode = self.mode_var.get()
        
        details = {
            'regular': """常规模式（单级编号）

特点：
• 使用单级序列号，格式简单直观
• 每个盒子有独立的序列号（如 LAN01001, LAN01002）
• 适合传统包装方式
• 箱标使用常规单级样式

适用场景：
• 简单包装需求
• 不需要复杂分级管理
• 传统游戏卡片包装

参数要求：
• 只需要设置每盒张数
• 每小箱盒数自动设为1
• 生成的序列号连续递增""",

            'separate': """分盒模式（多级编号）

特点：
• 使用多级序列号，支持分盒管理
• 序列号格式：主号-子号（如 LAN01001-01, LAN01001-02）
• 每个小箱包含多个盒子
• 箱标使用多级分盒样式

适用场景：
• 需要分盒包装管理
• 每个主序列号下有多个子包装
• 便于库存分类管理

参数要求：
• 需要设置每盒张数
• 需要设置每小箱盒数（大于1）
• 需要设置每大箱小箱数
• 序列号按分盒规则生成""",

            'set': """套盒模式（多级编号）

特点：
• 使用多级序列号，支持套装管理
• 序列号格式：主号-套号（如 JAW01001-01, JAW01001-02）
• 每套包含固定数量的盒子
• 箱标使用多级分套样式

适用场景：
• 套装产品包装
• 每个主题下有多个套装
• 需要按套装分类管理

参数要求：
• 需要设置每盒张数
• 需要设置每小箱盒数（套装内盒数）
• 需要设置每大箱小箱数
• 序列号按套装规则生成""",

            'set_overweight': """套盒模式（超重）

特点：
• 专门用于超重套装包装场景
• 一套需要分成多个箱子包装
• 序列号格式：主号-盒号（如 JAW01001-01, JAW01001-02）
• 箱号格式：套号-箱号（如 1-1, 1-2, 1-3）
• 只生成箱标，无大小箱区别

适用场景：
• 套装包装重量超限
• 需要将一套分装到多个箱子
• 物流运输重量限制

参数要求：
• 需要设置每套张数
• 需要设置每套盒数
• 需要设置一套分几箱（用户判断超重后输入）
• 需要设置每箱装几盒（用户根据重量限制输入）"""
        }
        
        detail_text = details.get(mode, "")
        
        self.detail_text.config(state='normal')
        self.detail_text.delete(1.0, tk.END)
        self.detail_text.insert(tk.END, detail_text)
        self.detail_text.config(state='disabled')
    
    def validate(self) -> bool:
        """验证模式选择"""
        mode = self.mode_var.get()
        
        if not mode:
            self.show_error("请选择包装模式")
            return False
        
        if mode not in ['regular', 'separate', 'set', 'set_overweight']:
            self.show_error("选择的包装模式无效")
            return False
        
        return True
    
    def save_data(self):
        """保存模式选择到app_data"""
        self.app_data.package_mode = self.mode_var.get()
    
    def on_show(self):
        """当步骤显示时调用"""
        super().on_show()
        
        # 如果已经有数据，恢复选择
        if self.app_data.package_mode:
            self.mode_var.set(self.app_data.package_mode)
            self.update_detail()