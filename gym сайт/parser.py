import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

def scrape_exercises_all_pages(base_url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    exercises = []
    # Список страниц: базовая (n=1) и n=2...9
    pages = [base_url] + [f"{base_url}&n={i}" for i in range(2, 10)]

    for url in pages:
        print(f"Загрузка страницы: {url}")
        try:
            response = requests.get(url, headers=headers)
            response.encoding = 'cp1251'

            if response.status_code != 200:
                continue

            soup = BeautifulSoup(response.text, 'html.parser')

            # Выбираем карточки упражнений
            items = soup.select('div.grid-4')

            for item in items:
                # Извлекаем данные
                img_tag = item.select_one('img')
                title = img_tag['alt'] if img_tag and img_tag.has_attr('alt') else ""
                text = item.select_one('div.desc').text.strip() if item.select_one('div.desc') else ""
                img_url = img_tag['src'] if img_tag and img_tag.has_attr('src') else ""

                # Формируем полную ссылку на картинку, если она относительная
                if img_url and img_url.startswith('/'):
                    img_url = f"https://powermens.ru{img_url}"

                # Добавляем словарь в список
                exercises.append({
                    'Name': title,
                    'Description': text,
                    'Image_URL': img_url
                })

            time.sleep(0.1)
        except Exception as e:
            print(f"Ошибка на {url}: {e}")

    return pd.DataFrame(exercises)

base_url = 'https://powermens.ru/?modul=catfiles&p=viewfiles&idkatf=32'
df = scrape_exercises_all_pages(base_url)

if not df.empty:
    df = df.drop_duplicates().reset_index(drop=True)
    print(f"Всего найдено уникальных упражнений: {len(df)}")
    print(df)
else:
    print('Упражнения не найдены.')