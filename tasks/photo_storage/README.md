Идея нагло позаимствована отсюда: https://lab.ctbb.show/research/parse-and-parse-mime-validation-bypass-to-xss-via-parser-differential

В чём прикол: разность парсинга `content-type` на стороне браузеров (Chrome/Firefox) и ряда библиотек.

Значение `image/png;,text/html` для `python-mimeparse` будет ~ `image/png`, а для браузера -- это `text/html`.

Загрузив html-страничку в конце png'шки с таким `content-type`, тривиально получаем XSS -> флаг от бота.
