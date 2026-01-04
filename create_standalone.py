import base64

# 读取 CSV 内容
with open('date09.csv', 'rb') as f:
    csv_content = f.read()

# 将 CSV 内容转换为 Base64，避免特殊字符问题
csv_base64 = base64.b64encode(csv_content).decode('utf-8')

# 读取 index.html 内容
with open('index.html', 'r', encoding='utf-8') as f:
    html_content = f.read()

# 替换 loadData 函数逻辑，使其使用内联数据
# 我们注入一个 script 标签来包含数据，并修改 loadData
injection_script = f"""
    <script>
        const embeddedCsvBase64 = "{csv_base64}";
        
        function loadEmbeddedData() {{
            try {{
                // 解码 Base64
                const binaryString = window.atob(embeddedCsvBase64);
                // 处理中文编码 (GBK or UTF-8)
                // 假设 CSV 是 UTF-8，如果不是，需要更复杂的解码
                // 这里的 date09.csv 如果是 UTF-8 就可以直接用
                // 如果包含中文，简单的 atob -> string 可能会乱码，需要用 TextDecoder
                
                const bytes = new Uint8Array(binaryString.length);
                for (let i = 0; i < binaryString.length; i++) {{
                    bytes[i] = binaryString.charCodeAt(i);
                }}
                
                // 尝试用 UTF-8 解码
                const decoder = new TextDecoder('utf-8'); // 或者 'gbk'
                const csvString = decoder.decode(bytes);
                
                Papa.parse(csvString, {{
                    complete: function(results) {{
                        handleParseResults(results);
                    }},
                    error: function(error) {{
                        showError('内联数据解析失败: ' + error.message);
                    }}
                }});
            }} catch (e) {{
                showError('内联数据加载异常: ' + e.message);
            }}
        }}
    </script>
"""

# 修改 body onload 或者直接调用
# 我们可以简单地替换 loadData 函数体
new_load_data = """
        function loadData() {
            document.getElementById('loading').style.display = 'block';
            document.getElementById('error').style.display = 'none';
            
            if (typeof embeddedCsvBase64 !== 'undefined') {
                loadEmbeddedData();
            } else {
                // 原有的加载逻辑
                Papa.parse('date09.csv', {
                    download: true,
                    complete: function(results) {
                        handleParseResults(results);
                    },
                    error: function(error) {
                        console.error(error);
                        showError('自动加载失败');
                    }
                });
            }
        }
"""

# 替换 loadData 函数
html_content = html_content.replace('function loadData() {', new_load_data.replace('function loadData() {', '', 1))

# 在 </body> 前插入数据脚本
html_content = html_content.replace('</body>', injection_script + '\n</body>')

# 写入新文件
with open('sales_dashboard_standalone.html', 'w', encoding='utf-8') as f:
    f.write(html_content)

print("Standalone dashboard created: sales_dashboard_standalone.html")
