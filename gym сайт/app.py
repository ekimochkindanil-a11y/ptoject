from flask import Flask, render_template, jsonify, request, abort
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json
import os

app = Flask(__name__)
# Настройка подключения к базе данных SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///exercises.db'
# Отключаем отслеживание модификаций для экономии памяти
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# Для поддержки кириллицы
app.config['JSON_AS_ASCII'] = False  

db = SQLAlchemy(app)

def run_parser():
    """Запускает парсер и обновляет exercises.json"""
    try:
        from parser import scrape_exercises_all_pages
        
        base_url = 'https://powermens.ru/?modul=catfiles&p=viewfiles&idkatf=32'
        df = scrape_exercises_all_pages(base_url)
        
        if not df.empty:
            df = df.drop_duplicates().reset_index(drop=True)
            exercises = df.to_dict('records')
            
            # Сохраняем в JSON
            with open('exercises.json', 'w', encoding='utf-8') as f:
                json.dump(exercises, f, ensure_ascii=False, indent=2)
            
            print(f"✅ Парсер завершен: загружено {len(exercises)} упражнений")
            return True, len(exercises)
        else:
            print("❌ Упражнения не найдены")
            return False, 0
    except Exception as e:
        print(f"❌ Ошибка при запуске парсера: {e}")
        return False, 0

# Функция загрузки упражнений из JSON
def load_exercises():
    if os.path.exists('exercises.json'):
        with open('exercises.json', 'r', encoding='utf-8') as f:
            exercises = json.load(f)
            # Добавляем ID для каждого упражнения
            for idx, exercise in enumerate(exercises):
                exercise['id'] = idx
            return exercises
    return []

# Функция для группировки упражнений по категориям (по ключевым словам)
def categorize_exercises(exercises):
    """Улучшенная категоризация упражнений по группам мышц"""
    categories = {
        'back': [],      # Спина
        'chest': [],     # Грудь
        'abs': [],       # Пресс
        'arms': [],      # Руки
        'legs': [],      # Ноги
        'shoulders': []  # Плечи
    }
    
    # Расширенные ключевые слова для каждой группы
    keywords = {
        'back': [
            'спина', 'тяга', 'подтягивание', 'гиперэкстензия', 'широчайшие', 
            'трапеция', 'поясница', 'верх спины', 'низ спины', 'горизонтальная тяга',
            'вертикальная тяга', 'пуловер', 'становой', 'мертвая тяга'
        ],
        'chest': [
            'грудь', 'жим', 'отжимание', 'грудные', 'пекторальные', 'разведение',
            'сведение', 'кроссовер', 'пуловер', 'грудная клетка'
        ],
        'abs': [
            'пресс', 'скручивание', 'планка', 'подъем ног', 'косые', 'живот',
            'кор', 'вакуум', 'боковые', 'пресса', 'абдоминальные'
        ],
        'arms': [
            'бицепс', 'трицепс', 'руки', 'предплечье', 'сгибание', 'разгибание',
            'молоток', 'французский жим', 'брахиалис', 'плечо рука'
        ],
        'legs': [
            'ноги', 'приседание', 'выпад', 'жим ногами', 'разгибание', 'сгибание',
            'ягодицы', 'квадрицепс', 'бицепс бедра', 'икры', 'голень', 'плие',
            'гоблет', 'бабочка', 'аддуктор', 'абдуктор'
        ],
        'shoulders': [
            'плечи', 'жим над головой', 'армейский жим', 'махи', 'разведение',
            'дельты', 'трапеция', 'дельтовидные', 'шраги', 'пронация', 'супинация'
        ]
    }
    
    for exercise in exercises:
        name = exercise.get('Name', '').lower()
        desc = exercise.get('Description', '').lower()
        text = name + ' ' + desc
        
        # Считаем совпадения для каждой категории
        scores = {}
        for category, words in keywords.items():
            score = sum(1 for word in words if word in text)
            if score > 0:
                scores[category] = score
        
        # Выбираем категорию с максимальным количеством совпадений
        if scores:
            best_category = max(scores, key=scores.get)
            categories[best_category].append(exercise)
        else:
            # Если не определилось, пытаемся определить по первому слову
            first_word = name.split()[0] if name else ''
            if first_word in ['жим', 'отжимание']:
                categories['chest'].append(exercise)
            elif first_word in ['присед', 'выпад']:
                categories['legs'].append(exercise)
            else:
                categories['back'].append(exercise)  # По умолчанию в спину
    
    return categories

# Загружаем упражнения при старте
exercises = load_exercises()
categories = categorize_exercises(exercises)
print(f"📚 Загружено упражнений: {len(exercises)}")
print(f"📊 Категории: Спина - {len(categories['back'])}, Пресс - {len(categories['abs'])}, Руки - {len(categories['arms'])}, Ноги - {len(categories['legs'])}")

@app.route('/')
@app.route('/home')
def index():
    return render_template("index.html", categories=categories)

@app.route('/about')
def about():
    return render_template('exercises.html', exercises=exercises)

@app.route('/api/exercises')
def api_exercises():
    return jsonify(exercises)

# Маршруты для конкретных категорий
@app.route('/category/back')
def back_exercises():
    return render_template('category_exercises.html', exercises=categories['back'], category_name="Упражнения для спины", category_id="back")

@app.route('/category/chest')
def chest_exercises():
    return render_template('category_exercises.html', exercises=categories['chest'], category_name="Упражнения для груди", category_id="chest")

@app.route('/category/abs')
def abs_exercises():
    return render_template('category_exercises.html', exercises=categories['abs'], category_name="Упражнения для пресса", category_id="abs")

@app.route('/category/arms')
def arms_exercises():
    return render_template('category_exercises.html', exercises=categories['arms'], category_name="Упражнения для рук", category_id="arms")

@app.route('/category/legs')
def legs_exercises():
    return render_template('category_exercises.html', exercises=categories['legs'], category_name="Упражнения для ног", category_id="legs")

@app.route('/category/shoulders')
def shoulders_exercises():
    return render_template('category_exercises.html', exercises=categories['shoulders'], category_name="Упражнения для плеч", category_id="shoulders")

@app.route('/exercise/<int:exercise_id>')
def exercise_detail(exercise_id):
    if 0 <= exercise_id < len(exercises):
        return render_template('detail.html', exercise=exercises[exercise_id], exercise_id=exercise_id, exercises=exercises)
    return render_template('404.html'), 404

@app.route('/admin/update-exercises')
def update_exercises():
    """Обновляет базу упражнений из парсера"""
    success, count = run_parser()
    if success:
        global exercises, categories
        exercises = load_exercises()
        categories = categorize_exercises(exercises)
        return f"✅ Успешно обновлено! Загружено {count} упражнений. <a href='/'>Вернуться на главную</a>"
    else:
        return "❌ Ошибка при обновлении данных. Проверьте работу парсера."

@app.route('/search')
def search():
    """Поиск упражнений"""
    query = request.args.get('q', '').lower()
    if query:
        filtered = [e for e in exercises if query in e.get('Name', '').lower() or query in e.get('Description', '').lower()]
        return render_template('exercises.html', exercises=filtered, search_query=query)
    return render_template('exercises.html', exercises=exercises)

if __name__ == "__main__":
    # При первом запуске, если нет файла с упражнениями, запускаем парсер
    if not os.path.exists('exercises.json') or os.path.getsize('exercises.json') == 0:
        print("📡 Файл exercises.json не найден. Запускаем парсер...")
        run_parser()
        exercises = load_exercises()
        categories = categorize_exercises(exercises)
    
    app.run(debug=True)