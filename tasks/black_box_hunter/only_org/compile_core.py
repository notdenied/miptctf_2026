import py_compile
import os

# Компилируем ядро в .pyc
py_compile.compile('new_ctf/org/black_box_core.py', cfile='new_ctf/black_box_core.pyc')

print("✅ black_box_core.pyc создан")

# Опционально: удаляем исходный .py файл
# os.remove('black_box_core.py')