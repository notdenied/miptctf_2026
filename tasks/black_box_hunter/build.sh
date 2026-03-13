# 1. Сборка артефактов (через Docker для консистентности окружения)
echo "Generating black box artifacts via Docker..."
rm -rf build && mkdir -p build

# Запускаем генерацию в контейнере с тем же питоном
docker run --rm -v "$(pwd)/source/only_org:/app" -w /app python:3.12-slim bash -c "pip install numpy && python3 create_black_box.py && python3 compile_core.py"

# Переносим результат в build/
cp source/only_org/black_box.pkl build/
cp source/only_org/black_box_core.pyc build/
cp source/only_org/secret_params.json build/
# baseline.py может не быть
[ -f source/participant/baseline.py ] && cp source/participant/baseline.py build/

# 2. Создание архива для участников
echo "Creating participant archive..."
tar -czf build/source.tar.gz -C build black_box.pkl black_box_core.pyc $([ -f build/baseline.py ] && echo "baseline.py")

echo "✅ Artifacts generated in source/only_org/ and copied to build/"
echo "✅ Participant archive created: build/source.tar.gz"

echo "🚀 DONE"
