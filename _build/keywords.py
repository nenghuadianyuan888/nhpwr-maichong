# -*- coding: utf-8 -*-
"""生成十站关键词表（CSV + Markdown 表）。"""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_config import SITES

KW = {
 "maichong": ["脉冲电源厂家", "脉冲电镀电源价格", "双脉冲电源工作原理", "高频脉冲电源 20kHz", "微弧氧化电源", "脉冲阳极氧化电源",
              "单脉冲电源", "换向脉冲电源", "脉冲电源 电镀铜", "脉冲电解电源", "脉冲电源选型", "脉冲整流电源",
              "硬质氧化脉冲电源", "脉冲电源 占空比", "大功率脉冲电源 100kW"],
 "zhengliu": ["整流电源厂家", "电镀整流器", "电解整流柜", "可控硅整流器原理", "高频整流电源效率", "整流电源水冷",
              "整流变压器配套", "电化学整流电源", "阳极氧化整流电源", "12V 2000A 整流电源", "整流电源 六相半波",
              "工业直流整流柜", "整流电源 谐波治理", "电解电源 低纹波", "整流电源 并机扩容"],
 "gaoya": ["高压直流电源厂家", "1kV 高压直流电源", "100kV 高压电源", "静电除尘高频电源", "电容充电电源",
           "高压电源 科研", "高压直流稳压电源", "耐压试验电源", "高压电源 加速器", "高压电源 绝缘",
           "高压直流电源 恒流", "静电喷涂高压电源", "高压电源 保护电阻", "高压电源 放电", "高压电源 定制"],
 "wenyuan": ["直流稳压电源厂家", "可编程直流电源", "实验室直流电源", "低纹波直流电源", "高精度直流电源",
             "直流稳压电源 老化测试", "恒压恒流电源", "通信基站直流电源", "直流稳压电源 30V", "直流电源 程控",
             "直流稳压电源 纹波", "直流电源 远程采样", "稳压电源 并联均流", "直流稳压电源 校准", "直流电源 0-1000V"],
 "ketiao": ["可调直流电源厂家", "程控直流电源", "连续可调直流电源", "宽范围直流电源", "手动调节直流电源",
            "可调直流电源 0-300V", "实验室可调电源", "可调电源 RS485", "可调直流电源 大功率", "可调电源 恒流模式",
            "可调直流电源 维修", "可调电源 旋钮", "可调直流电源 光伏测试", "可调电源 老化", "可调直流电源 定制"],
 "dadianliu": ["大电流电源厂家", "低压大电流电源", "1000A 直流电源", "5000A 电解电源", "10000A 整流电源",
               "大电流电源 铜排输出", "水冷大电流电源", "电解电源 大电流", "感应加热电源", "电镀大电流电源",
               "大电流电源 均流", "大电流电源 母线", "低压大电流 12V", "大电流电源 熔炼", "大电流电源 定制"],
 "diandu": ["电镀电源厂家", "电镀整流器价格", "硬铬电镀电源", "PCB 电镀电源", "挂镀电源", "滚镀电源",
            "塑料电镀电源", "电镀电源 12V 1000A", "电镀电源 换向", "电镀电源 波纹", "电镀电源 节电",
            "电镀线整流电源", "镀镍电源", "镀锌电源", "电镀电源 双脉冲"],
 "laohua": ["老化电源厂家", "老化测试电源", "电池老化电源", "能量回馈老化电源", "光伏组件老化电源",
            "LED 老化电源", "电源老化柜", "电池充放电测试电源", "多通道老化电源", "老化电源 程控",
            "老化电源 恒功率", "老化电源 循环工况", "逆变器老化电源", "老化电源 回馈效率", "老化电源 定制"],
 "gaopin": ["高频开关电源厂家", "IGBT 开关电源", "软开关电源", "高频整流电源", "开关直流电源",
            "高频开关电源 效率", "移相全桥电源", "高频电源 功率密度", "开关电源 纹波", "高频开关电源 电磁兼容",
            "高频电源 水冷", "高频开关电源 24V", "高频电源 并联", "开关电源 谐波", "高频电源 定制"],
 "fangan": ["电源定制厂家", "非标电源定制", "直流电源方案", "电源系统集成", "工业电源解决方案",
            "电源柜成套", "电源改造", "电源并机扩容", "电源远程监控", "电源技术协议",
            "电源验收标准", "电源备件方案", "电源 EMC 整改", "电源 谐波治理", "电源 整线供电"],
}
EN = {
 "maichong": "pulse power supply, dual pulse power supply, high frequency pulse rectifier",
 "zhengliu": "rectifier power supply, SCR rectifier, high frequency rectifier",
 "gaoya": "high voltage DC power supply, electrostatic precipitator power supply",
 "wenyuan": "DC stabilized power supply, programmable DC power supply",
 "ketiao": "adjustable DC power supply, programmable DC source",
 "dadianliu": "high current power supply, low voltage high current rectifier",
 "diandu": "electroplating power supply, plating rectifier",
 "laohua": "burn-in test power supply, battery cycling power supply",
 "gaopin": "high frequency switching power supply, IGBT rectifier",
 "fangan": "custom power supply, power system integration",
}
OUT = "/home/user/Doubao/chats/38461629926005762/docs"

rows = []
for s in SITES:
    kws = KW[s["sub"]]
    rows.append([f"{s['sub']}.nhpwr.com", s["cn_name"], s["head"], " / ".join(s["title_kw"]),
                 " / ".join(kws), s["en_head"], EN[s["sub"]]])
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "nhpwr十站关键词表.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["站点", "站点主题", "主词(H1)", "标题 5 词", "长尾/场景词（15）", "英文主词", "英文关键词"])
    w.writerows(rows)
print("rows", len(rows))
