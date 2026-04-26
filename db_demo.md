# SQLite 操作速查

先切到 bash 终端，然后运行下面命令：

## 查看 users 表

```bash
python -c "
import sqlite3
conn = sqlite3.connect('D:/srgz/清理的相关文件/agent/xinyu/xinyu.db')
conn.row_factory = sqlite3.Row
for r in conn.execute('SELECT * FROM users'):
    print(f'ID={r[\"id\"]}  {r[\"name\"]}')
conn.close()
"
```

## 插入一行

```bash
python -c "
import sqlite3
conn = sqlite3.connect('D:/srgz/清理的相关文件/agent/xinyu/xinyu.db')
conn.execute(\"INSERT INTO users (name) VALUES ('小明')\")
conn.commit()
conn.close()
print('ok')
"
```

## 修改一行

```bash
python -c "
import sqlite3
conn = sqlite3.connect('D:/srgz/清理的相关文件/agent/xinyu/xinyu.db')
conn.execute(\"UPDATE users SET name = '小红' WHERE name = '小明'\")
conn.commit()
conn.close()
print('ok')
"
```

## 删除一行

```bash
python -c "
import sqlite3
conn = sqlite3.connect('D:/srgz/清理的相关文件/agent/xinyu/xinyu.db')
conn.execute(\"DELETE FROM users WHERE name = '小红'\")
conn.commit()
conn.close()
print('ok')
"
```

## 清空某张表

```bash
python -c "
import sqlite3
conn = sqlite3.connect('D:/srgz/清理的相关文件/agent/xinyu/xinyu.db')
conn.execute('DELETE FROM assessments')
conn.commit()
print('assessments 已清空')
conn.close()
"
```

---

改 **表名、字段名、值** 就能套用到任何操作。
