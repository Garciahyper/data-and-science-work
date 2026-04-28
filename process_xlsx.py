import zipfile
import xml.etree.ElementTree as ET
import os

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
                # Excel columns are 'A1', 'B1' etc. Let's just get 'v'
                r_attr = c.get('r')
                if r_attr:
                    # convert A to 1, B to 2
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

file1 = r"c:\Users\lenovo\Desktop\359826064_按序号_美食偏好调查问卷_38_38.xlsx"
try:
    data1 = read_xlsx(file1)
    print("File 1 cols:", len(data1[0]))
    print("File 1 row 1:", data1[0])
    print("File 1 row 2:", data1[1])
    print("File 1 row count:", len(data1))
except Exception as e:
    print("Error reading File 1:", e)

file2 = r"c:\Users\lenovo\Desktop\冷启动项目数据收集.xlsx"
try:
    data2 = read_xlsx(file2)
    print("File 2 cols:", len(data2[0]))
    print("File 2 row 1:", data2[0])
    print("File 2 row 2:", data2[1])
    print("File 2 row count:", len(data2))
except Exception as e:
    print("Error reading File 2:", e)
