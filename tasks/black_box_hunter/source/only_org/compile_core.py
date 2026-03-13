import py_compile
import os

# Компилируем ядро в .pyc
py_compile.compile('black_box_core.py', cfile='black_box_core.pyc')

print("✅ black_box_core.pyc создан")

# Опционально: удаляем исходный .py файл
# os.remove('black_box_core.py')