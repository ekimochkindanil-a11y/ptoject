# -------СКАЧИВАЕТ ВСЕ КАРТИНКИ ИЗ ДАТАФРЕЙМА -----------

import os
import requests
from parser import df
# Создаем папку для картинок, если она не существует
folder_name = 'exercises_images'
if not os.path.exists(folder_name):
    os.makedirs(folder_name)
    print(f"Папка '{folder_name}' создана.")

def download_images(dataframe, save_path):
    count = 0
    for index, row in dataframe.iterrows():
        img_url = row['Image_URL']
        if not img_url or not img_url.startswith('http'):
            continue

        try:
            # Извлекаем расширение файла или используем .jpg по умолчанию
            ext = img_url.split('.')[-1]
            if len(ext) > 4: ext = 'jpg'

            # Формируем имя файла (индекс + очищенное имя или просто индекс)
            file_name = f"exercise_{index}.{ext}"
            full_path = os.path.join(save_path, file_name)

            img_data = requests.get(img_url).content
            with open(full_path, 'wb') as handler:
                handler.write(img_data)

            count += 1
            if count % 10 == 0:
                print(f"Скачано {count} картинок...")

        except Exception as e:
            print(f"Ошибка при скачивании {img_url}: {e}")

    print(f"Готово! Всего скачано: {count} изображений в папку '{save_path}'")

download_images(df,folder_name)