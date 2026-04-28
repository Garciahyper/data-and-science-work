import zipfile
import xml.etree.ElementTree as ET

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

file2 = r"c:\Users\lenovo\Desktop\冷启动项目数据收集.xlsx"
data = read_xlsx(file2)

headers = data[0]

def convert_ans(val):
    if val == '1': return 'A'
    if val == '2': return 'B'
    return ''

all_dishes = [
    '番茄炒蛋', '土豆牛腩', '宫保鸡丁', '青椒肉丝', '回锅肉',
    '梅菜扣肉', '清炒西兰花', '地三鲜', '糖醋里脊', '清炒莴苣片',
    '炒豆角', '啤酒鸭', '小炒肉', '咖喱鸡烧腊', '酸汤肥牛',
    '手撕包菜', '干锅花菜', '卤肉', '鱼香肉丝', '麻婆豆腐',
    '剁椒鱼片', '水煮肉片', '红烧肉', '热干面', '馄饨',
    '牛肉面', '酸辣粉', '炸酱面', '豆皮'
]

# Find dish columns
dish_cols = {}
for i, h in enumerate(headers):
    for d in all_dishes:
        if d in h:
            dish_cols[d] = i

users = []
for row in data[1:]:
    if len(row) < 12: continue
    q2 = convert_ans(row[7]) # 2、既然想吃顿大餐，你今天更偏好哪种口味刺激？
    q6 = convert_ans(row[11]) # 6、你今天对主食类型的硬性要求是？
    
    selected_dishes = []
    for d, idx in dish_cols.items():
        if idx < len(row) and str(row[idx]).strip() == '1':
            selected_dishes.append(d)
            
    if q2 and q6:
        users.append({
            'type': q2 + q6,
            'dishes': selected_dishes
        })

print("Total valid users:", len(users))

# Top 6 dishes for each type
from collections import Counter
top_dishes_by_type = {}
for utype in ['AA', 'AB', 'BA', 'BB']:
    dishes = []
    for u in users:
        if u['type'] == utype:
            dishes.extend(u['dishes'])
    c = Counter(dishes)
    top_dishes_by_type[utype] = [d for d, cnt in c.most_common(6)]
    print(f"Type {utype} top 6:", top_dishes_by_type[utype])

# Compute hit rates
type_hits = {'AA': 0, 'AB': 0, 'BA': 0, 'BB': 0}
type_totals = {'AA': 0, 'AB': 0, 'BA': 0, 'BB': 0}
overall_hits = 0

hit_dishes = []

for u in users:
    utype = u['type']
    type_totals[utype] += 1
    
    # Hit if any selected dish is in top 6
    user_hit_dishes = [d for d in u['dishes'] if d in top_dishes_by_type[utype]]
    if len(user_hit_dishes) > 0:
        type_hits[utype] += 1
        overall_hits += 1
        hit_dishes.extend(user_hit_dishes)

print("\n--- Probabilities ---")
for utype in ['AA', 'AB', 'BA', 'BB']:
    if type_totals[utype] > 0:
        print(f"P(Click | {utype}) = {type_hits[utype]} / {type_totals[utype]} = {type_hits[utype]/type_totals[utype]:.4f}")
    else:
        print(f"P(Click | {utype}) = N/A (0 users)")

print(f"P(Click) overall = {overall_hits} / {len(users)} = {overall_hits/len(users):.4f}")

# Product probabilities given hit
hit_counter = Counter(hit_dishes)
print("\n--- Product distribution given hit ---")
for d, cnt in hit_counter.most_common():
    print(f"P(Product={d} | Click) = {cnt} / {len(hit_dishes)} = {cnt/len(hit_dishes):.4f}")

