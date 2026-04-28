import os
import chardet

file_path = r"c:\Users\lenovo\Desktop\food_recommendation.html"

# 使用chardet检测编码
with open(file_path, "rb") as f:
    raw_data = f.read()
    result = chardet.detect(raw_data)
    encoding = result['encoding']
    print(f"Detected encoding: {encoding}")

# 以检测到的编码读取文件（如果是utf-8有错误，使用errors='ignore'或'replace'）
with open(file_path, "r", encoding=encoding, errors='replace') as f:
    content = f.read()

# 替换推荐逻辑中的类型判断
old_str1 = "user.answers['q1'] + (user.answers['q4'] === 'A' ? 'A' : 'B') === userType"
new_str1 = "((user.answers['q2'] === 'A') ? 'A' : 'B') + ((user.answers['q6'] === 'A') ? 'A' : 'B') === userType"

# 替换默认推荐结果
old_str2 = """                const defaultRecs = {
                    'AA': ['红烧肉', '回锅肉', '麻婆豆腐', '水煮肉片', '鱼香肉丝', '小炒肉'],
                    'AB': ['宫保鸡丁', '干锅花菜', '酸辣粉', '牛肉面', '炸酱面', '剁椒鱼片'],
                    'BA': ['清炒西兰花', '地三鲜', '番茄炒蛋', '清炒莴苣片', '手撕包菜', '炒豆角'],
                    'BB': ['热干面', '馄饨', '豆皮', '酸辣粉', '牛肉面', '炸酱面']
                };"""
new_str2 = """                const defaultRecs = {
                    'AA': ['回锅肉', '土豆牛腩', '梅菜扣肉', '糖醋里脊', '水煮肉片', '小炒肉'],
                    'AB': ['回锅肉', '麻婆豆腐', '红烧肉', '热干面', '酸辣粉', '啤酒鸭'],
                    'BA': ['土豆牛腩', '糖醋里脊', '酸汤肥牛', '清炒西兰花', '啤酒鸭', '宫保鸡丁'],
                    'BB': ['土豆牛腩', '糖醋里脊', '番茄炒蛋', '青椒肉丝', '回锅肉', '梅菜扣肉']
                };"""
            
# 替换按受欢迎程度排序并计算概率的逻辑
old_str3 = """                .map(([dish, score]) => ({
                    name: dish,
                    probability: Math.round((score / similarUsers.length) * 100)
                }));"""
new_str3 = """                .map(([dish, score]) => {
                    // 计算基础概率
                    let baseProb = (score / similarUsers.length);
                    // 根据不同用户类型乘上点击率（推荐成功率）
                    const typeRates = {
                        'AA': 1.0,
                        'AB': 1.0,
                        'BA': 0.92,
                        'BB': 0.90
                    };
                    const hitRate = typeRates[userType] || 0.90;
                    
                    return {
                        name: dish,
                        probability: Math.round(baseProb * hitRate * 100)
                    };
                });"""

replaced1 = False
replaced2 = False
replaced3 = False

if old_str1 in content:
    content = content.replace(old_str1, new_str1)
    replaced1 = True

if old_str2 in content:
    content = content.replace(old_str2, new_str2)
    replaced2 = True
    
if old_str3 in content:
    content = content.replace(old_str3, new_str3)
    replaced3 = True

print(f"Replaced 1: {replaced1}")
print(f"Replaced 2: {replaced2}")
print(f"Replaced 3: {replaced3}")

if replaced1 or replaced2 or replaced3:
    # 写入文件
    with open(file_path, "w", encoding=encoding, errors='replace') as f:
        f.write(content)
    print("File updated successfully.")
