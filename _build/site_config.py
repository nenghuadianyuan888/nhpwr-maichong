# -*- coding: utf-8 -*-
"""十站群站点配置（nhpwr.com）。每站唯一主词、独立关键词簇与版式参数。"""

COMPANY = {
    "name": "济南能华机电设备有限公司",
    "short": "能华机电",
    "en": "Jinan Nenghua Electromechanical Equipment Co., Ltd.",
    "addr": "济南市高新区联合财富广场1号楼1506",
    "tel": "0531-68684888",
    "mobile": "18766446695",
    "whatsapp": "+8618766446695",
    "email": "18766446695@163.com",
    "wechat": "18766446695",
    "postcode": "250101",
    "lat": 36.6786,
    "lng": 117.1298,
    "hours": "周一至周六 08:30–18:00",
    "addr_en": "Room 1506, Building 1, Lianhe Caifu Plaza, High-tech Zone, Jinan, Shandong, China",
    "hours_en": "Mon–Sat 08:30–18:00 (CST)",
}

SITES = [
    {
        "sub": "maichong",
        "cn_name": "脉冲电源",
        "head": "脉冲电源",
        "title_kw": ["脉冲电源", "双脉冲电源", "高频脉冲电源", "脉冲电镀电源", "大功率脉冲电源"],
        "en_head": "Pulse Power Supply",
        "accent": "#17b8c8",
        "accent2": "#0e8aa0",
        "hero_style": "grid",
        "card": "spec",
        "intro": "单脉冲、双脉冲、高频脉冲、微弧氧化与脉冲电解电源，1–100 kW 全功率段可按槽液、镀层与工艺节拍定制。",
        "intro_en": "Single-pulse, dual-pulse, high-frequency, micro-arc oxidation and pulse electrolysis supplies — 1–100 kW, configured to your bath, coating and takt.",
    },
    {
        "sub": "zhengliu", "cn_name": "整流电源", "head": "整流电源",
        "title_kw": ["整流电源", "可控硅整流电源", "高频开关整流电源", "电解整流电源", "大功率整流柜"],
        "en_head": "Rectifier Power Supply", "accent": "#2f7de1", "accent2": "#1b57a8",
        "hero_style": "lines", "card": "spec",
        "intro": "可控硅与高频开关两条技术路线，覆盖电解、电化学、阳极氧化与工业直流母线整流场景。",
    },
    {
        "sub": "gaoya", "cn_name": "高压直流电源", "head": "高压直流电源",
        "title_kw": ["高压直流电源", "高压电源", "静电除尘电源", "高压充电电源", "大功率高压电源"],
        "en_head": "High Voltage DC Power Supply", "accent": "#7a5cf0", "accent2": "#4b34b8",
        "hero_style": "grid", "card": "spec",
        "intro": "1–100 kV 高压直流输出，恒压恒流双闭环，适用于静电除尘、电容充电、科研加速与耐压试验。",
    },
    {
        "sub": "wenyuan", "cn_name": "直流稳压电源", "head": "直流稳压电源",
        "title_kw": ["直流稳压电源", "可编程直流电源", "实验室直流电源", "稳压电源", "高精度直流电源"],
        "en_head": "DC Stabilized Power Supply", "accent": "#0f9d76", "accent2": "#0a6b51",
        "hero_style": "lines", "card": "spec",
        "intro": "低纹波、高稳定度直流稳压电源，覆盖实验室、通信基站、老化测试与精密仪器供电。",
    },
    {
        "sub": "ketiao", "cn_name": "可调直流电源", "head": "可调直流电源",
        "title_kw": ["可调直流电源", "程控直流电源", "连续可调电源", "手动调节电源", "宽范围直流电源"],
        "en_head": "Adjustable DC Power Supply", "accent": "#e08a1e", "accent2": "#a35c07",
        "hero_style": "grid", "card": "spec",
        "intro": "0–额定连续可调，支持手动旋钮、模拟量与 RS485/Modbus 程控，适配测试台与产线调试。",
    },
    {
        "sub": "dadianliu", "cn_name": "大电流电源", "head": "大电流电源",
        "title_kw": ["大电流电源", "低压大电流电源", "大电流直流电源", "电解电源", "大电流整流电源"],
        "en_head": "High Current Power Supply", "accent": "#d94b3d", "accent2": "#9c2b21",
        "hero_style": "lines", "card": "spec",
        "intro": "500–20000 A 低压大电流输出，铜排直出、水冷散热，面向电镀、电解、感应加热与熔炼。",
    },
    {
        "sub": "diandu", "cn_name": "电镀电源", "head": "电镀电源",
        "title_kw": ["电镀电源", "电镀整流器", "硬铬电镀电源", "PCB电镀电源", "挂镀电源"],
        "en_head": "Electroplating Power Supply", "accent": "#c9a227", "accent2": "#8a6c10",
        "hero_style": "grid", "card": "spec",
        "intro": "按镀种与产线节拍配置的直流、脉冲、换向电镀电源，含槽液温升与电流密度核算。",
    },
    {
        "sub": "laohua", "cn_name": "老化电源", "head": "老化电源",
        "title_kw": ["老化电源", "老化测试电源", "电池老化电源", "回馈老化电源", "组件老化电源"],
        "en_head": "Burn-in Test Power Supply", "accent": "#3c8f4e", "accent2": "#256232",
        "hero_style": "lines", "card": "spec",
        "intro": "多通道、可编程、能量回馈的老化与测试电源，支持恒压恒流恒功率与循环工况编辑。",
    },
    {
        "sub": "gaopin", "cn_name": "高频开关电源", "head": "高频开关电源",
        "title_kw": ["高频开关电源", "IGBT开关电源", "软开关电源", "高频整流电源", "开关直流电源"],
        "en_head": "High Frequency Switching Power Supply", "accent": "#1f9fd6", "accent2": "#12688c",
        "hero_style": "grid", "card": "spec",
        "intro": "IGBT 全桥软开关拓扑，功率密度与效率兼顾，替代传统可控硅整流的技术路线说明与选型。",
    },
    {
        "sub": "fangan", "cn_name": "电源定制方案", "head": "电源定制",
        "title_kw": ["电源定制", "非标电源", "直流电源方案", "电源系统集成", "工业电源解决方案"],
        "en_head": "Custom Power Supply Solutions", "accent": "#8a6fb0", "accent2": "#5a4380",
        "hero_style": "lines", "card": "spec",
        "intro": "从负载核算、拓扑选择到柜体集成与并机扩容的非标电源交付流程，含验收与备件方案。",
    },
]

def get_site(sub):
    for s in SITES:
        if s["sub"] == sub:
            return s
    raise KeyError(sub)
