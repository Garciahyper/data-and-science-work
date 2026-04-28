import zipfile
import xml.etree.ElementTree as ET
from collections import Counter

def read_xlsx(file_path):
    ns = {'ns': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    with zipfile.ZipFile(file_path, 'r') as z:
        shared_strings = []
        if 'xl/sharedStrings.xml' in z.namelist():
            xml_content = z.read('xl/sharedStrings.xml')
            root = ET.fromstring(xml_content)
            for si in root.findall('.//ns:si', ns):
                texts = [t.text for t in si.findall('.//ns:t', ns) if t.text is not None]
                shared_strings.append("".join(texts))
        
        sheet_xml = z.read('xl/worksheets/sheet1.xml')
        root = ET.fromstring(sheet_xml)
        
        rows = []
        for row in root.findall('.//ns:row', ns):
            row_data = []
            last_col = 0
            for c in row.findall('.//ns:c', ns):
                r_attr = c.get('r')
                if r_attr:
                    col_letters = ''.join([char for char in r_attr if char.isalpha()])
                    col_idx = 0
                    for char in col_letters:
                        col_idx = col_idx * 26 + (ord(char.upper()) - ord('A') + 1)
                    while last_col < col_idx - 1:
                        row_data.append("")
                        last_col += 1
                    last_col += 1

                v = c.find('ns:v', ns)
                val = v.text if v is not None else ""
                if c.get('t') == 's' and val != "":
                    val = shared_strings[int(val)]
                row_data.append(val)
            rows.append(row_data)
    return rows

# 读取数据
file_path = r"c:\Users\lenovo\Desktop\机器学习课程作业\Dining Recommendation\data.xlsx"
data = read_xlsx(file_path)
headers = data[0]

all_dishes = [
    '番茄炒蛋', '土豆牛腩', '宫保鸡丁', '青椒肉丝', '回锅肉',
    '梅菜扣肉', '清炒西兰花', '地三鲜', '糖醋里脊', '清炒莴苣片',
    '炒豆角', '啤酒鸭', '小炒肉', '咖喱鸡烧腊', '酸汤肥牛',
    '手撕包菜', '干锅花菜', '卤肉', '鱼香肉丝', '麻婆豆腐',
    '剁椒鱼片', '水煮肉片', '红烧肉', '热干面', '馄饨',
    '牛肉面', '酸辣粉', '炸酱面', '豆皮'
]

# 查找菜品列
dish_cols = {}
for i, h in enumerate(headers):
    for d in all_dishes:
        if d in str(h):
            dish_cols[d] = i

# 处理用户数据
users = []
for row in data[1:]:
    if len(row) < 12:
        continue
    
    # Q2: 口味刺激 (第7列，索引从0开始)
    # Q6: 主食要求 (第11列)
    taste = 'A' if row[7] == '1' else 'B'
    staple = 'A' if row[11] == '1' else 'B'
    
    selected_dishes = []
    for d, idx in dish_cols.items():
        if idx < len(row) and str(row[idx]).strip() == '1':
            selected_dishes.append(d)
            
    users.append({
        'type': taste + staple,
        'dishes': selected_dishes
    })

print(f"总用户数: {len(users)}")

# 计算各类型的Top 6菜品
top_dishes_by_type = {}
for utype in ['AA', 'AB', 'BA', 'BB']:
    dishes = []
    for u in users:
        if u['type'] == utype:
            dishes.extend(u['dishes'])
    c = Counter(dishes)
    top_dishes_by_type[utype] = [d for d, cnt in c.most_common(6)]
    print(f"类型 {utype} Top 6: {top_dishes_by_type[utype]}")

# 计算点击率
type_hits = {'AA': 0, 'AB': 0, 'BA': 0, 'BB': 0}
type_totals = {'AA': 0, 'AB': 0, 'BA': 0, 'BB': 0}
overall_hits = 0
hit_dishes = []

for u in users:
    utype = u['type']
    type_totals[utype] += 1
    
    user_hit_dishes = [d for d in u['dishes'] if d in top_dishes_by_type[utype]]
    if len(user_hit_dishes) > 0:
        type_hits[utype] += 1
        overall_hits += 1
        hit_dishes.extend(user_hit_dishes)

print("\n--- 概率计算 ---")
hit_rates = {}
for utype in ['AA', 'AB', 'BA', 'BB']:
    if type_totals[utype] > 0:
        rate = type_hits[utype] / type_totals[utype]
        hit_rates[utype] = rate
        print(f"P(Click | {utype}) = {type_hits[utype]} / {type_totals[utype]} = {rate:.4f}")

overall_rate = overall_hits / len(users)
print(f"\n整体点击率: {overall_hits} / {len(users)} = {overall_rate:.4f}")

# 生成JavaScript代码
js_code = f"""// 更新后的推荐算法 (基于收集的问卷数据)
// 根据Q2(口味刺激)和Q6(主食要求)计算用户类型

// 默认推荐列表 - 基于实际数据统计
const defaultRecs = {{
    'AA': {top_dishes_by_type['AA']},  // 重口味+主食型
    'AB': {top_dishes_by_type['AB']},  // 重口味+自由型
    'BA': {top_dishes_by_type['BA']},  // 清淡+主食型
    'BB': {top_dishes_by_type['BB']}   // 清淡+自由型
}};

// 各类型点击率（推荐成功率）
const hitRates = {{
    'AA': {hit_rates['AA']:.4f},
    'AB': {hit_rates['AB']:.4f},
    'BA': {hit_rates['BA']:.4f},
    'BB': {hit_rates['BB']:.4f}
}};
"""

print("\n--- 生成的JavaScript代码 ---")
print(js_code)

# 写入文件
with open('recommendation_config.js', 'w', encoding='utf-8') as f:
    f.write(js_code)

print("\n配置文件已生成: recommendation_config.js")
