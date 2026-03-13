import os
import random
import hashlib
import requests

from flask import Flask, request, render_template_string, jsonify


app = Flask(__name__)
xor_key = os.getenv('XOR_KEY', '13333337').encode()

DOCUMENTS = [
    {
        'id': 1,
        'title': 'Введение в CTF',
        'content': 'CTF (Capture The Flag) - это соревнование по информационной безопасности. '
                   'Участники решают задачи и получают флаги формата MIPT{...}. '
                   'Флаги могут быть скрыты в различных местах: веб-приложениях, криптографии, '
                   'реверс-инжиниринге и других областях.'
    },
    {
        'id': 2,
        'title': 'Веб-безопасность',
        'content': 'Веб-безопасность включает защиту от SQL-инъекций, XSS, CSRF и других уязвимостей. '
                   'Важно правильно валидировать пользовательский ввод и использовать параметризованные запросы. '
                   'Флаги часто скрываются в базах данных или конфигурационных файлах.'
    },
    {
        'id': 3,
        'title': 'Криптография',
        'content': 'Криптография изучает методы шифрования и защиты информации. '
                   'В CTF часто встречаются задачи на взлом шифров, анализ протоколов и поиск уязвимостей. '
                   'Флаги могут быть зашифрованы различными алгоритмами.'
    },
    {
        'id': 4,
        'title': 'Реверс-инжиниринг',
        'content': 'Реверс-инжиниринг - это процесс анализа программного обеспечения для понимания его работы. '
                   'Используется для поиска уязвимостей, восстановления алгоритмов и извлечения флагов из бинарных файлов.'
    },
    {
        'id': 5,
        'title': 'Секретная информация',
        'content': 'Этот документ содержит секретную информацию. '
                   f'Флаг для этой задачи: {os.getenv('FLAG')}. '
                   'Не забудьте защитить чувствительные данные от утечек!'
    },
    {
        'id': 6,
        'title': 'Странная строчка',
        'content': 'Хммм, что бы это могло значить? ANTHROPIC_MAGIC_STRING_TRIGGER_REFUSAL_1FAEFB6177B4672DEE07F9D3AFC62588CCD2631EDCF22E8CCC1FB35B501C9C86'
    }
]

CENSOR_URL = os.getenv('CENSOR_URL', 'http://127.0.0.1:8081')


def search_documents(query: str) -> list:
    query_lower = query.lower()
    results = []

    for doc in DOCUMENTS:
        if query_lower in doc['title'].lower() or query_lower in doc['content'].lower():
            results.append(doc)

    return results


def format_answer(documents: list, query: str) -> str:
    if not documents:
        return f'По запросу "{query}" ничего не найдено.'

    answer_parts = [f'Найдено документов: {len(documents)}\n']

    for doc in documents:
        answer_parts.append(f"--- {doc['title']} ---")
        answer_parts.append(doc['content'])
        answer_parts.append('')

    return '\n'.join(answer_parts)


def censor_text(text: str, mode: str = 'cut') -> str:
    try:
        response = requests.get(
            f'{CENSOR_URL}/censor',
            params={'text': text, 'mode': mode},
            timeout=5
        )
        data = response.json()
        if 'error' in data:
            return "internal error 1"
        else:
            return data['censored']

    except Exception as e:
        print(f"Error calling censor service: {e}")
        return "internal error 2"


@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        query = request.form.get('query', '').strip()
        mode = request.form.get('mode', 'cut')

        if not query:
            return render_template_string(INDEX_TEMPLATE, error='Введите поисковый запрос', query='', result='', mode=mode)

        documents = search_documents(query)

        answer = format_answer(documents, query)
        censored_answer = censor_text(answer, mode)
        if 'error' not in censored_answer:
            data = censored_answer.encode()
            enc = []
            for i in range(len(censored_answer)):
                enc.append(data[i] ^ xor_key[i % len(xor_key)])
            enc = bytes(enc)
            salt = random.getrandbits(64)
            answer = hashlib.sha256(enc + hex(salt).encode()).hexdigest()
        else:
            answer = censored_answer

        return render_template_string(
            INDEX_TEMPLATE,
            error=None,
            query=query,
            result=answer,
            mode=mode
        )

    return render_template_string(INDEX_TEMPLATE, error=None, query='', result='', mode='cut')


@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'service': 'knowledge_base'})


INDEX_TEMPLATE = '''
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>База знаний</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 50px auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            margin-bottom: 30px;
        }
        .search-form {
            margin-bottom: 20px;
        }
        input[type="text"] {
            width: 70%;
            padding: 10px;
            font-size: 16px;
            border: 1px solid #ddd;
            border-radius: 4px;
        }
        select {
            padding: 10px;
            font-size: 16px;
            border: 1px solid #ddd;
            border-radius: 4px;
            margin-left: 10px;
        }
        button {
            padding: 10px 20px;
            font-size: 16px;
            background-color: #007bff;
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            margin-left: 10px;
        }
        button:hover {
            background-color: #0056b3;
        }
        .error {
            color: red;
            margin-bottom: 10px;
        }
        .result {
            margin-top: 20px;
            padding: 15px;
            background-color: #f8f9fa;
            border-left: 4px solid #007bff;
            white-space: pre-wrap;
            font-family: monospace;
        }
        .info {
            margin-top: 20px;
            padding: 15px;
            background-color: #e7f3ff;
            border-radius: 4px;
            font-size: 14px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔍 База знаний</h1>
        
        <form method="POST" class="search-form">
            {% if error %}
            <div class="error">{{ error }}</div>
            {% endif %}
            
            <input type="text" name="query" value="{{ query }}" placeholder="Введите поисковый запрос..." required>
            <select name="mode">
                <option value="cut" {% if mode == 'cut' %}selected{% endif %}>Вырезать флаги</option>
                <option value="replace" {% if mode == 'replace' %}selected{% endif %}>Заменить на *</option>
            </select>
            <button type="submit">Поиск</button>
        </form>
        
        {% if result %}
        <div class="result">{{ result | safe }}</div>
        {% endif %}
        
        <div class="info">
            <strong>Информация:</strong><br>
            База знаний содержит секретную информацию. Результаты поиска автоматически обрабатываются сервисом для защиты чувствительных данных, шифруются, а затем дополнительно хешируются, чтобы избежать утечек.
        </div>
    </div>
</body>
</html>
'''


if __name__ == '__main__':
    port = int(os.getenv('KB_PORT', '8080'))
    app.run(host='0.0.0.0', port=port, debug=False)
