import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Загрузка данных из JSON
with open('botsv1.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Извлечение полей result
records = [item['result'] for item in data]

# Нормализация: если поле является списком, берём первый элемент
def normalize_list_fields(record):
    new_record = {}
    for key, value in record.items():
        if isinstance(value, list):
            # Для полей с несколькими значениями оставляем только первое
            new_record[key] = value[0] if value else None
        else:
            new_record[key] = value
    return new_record

normalized_records = [normalize_list_fields(rec) for rec in records]

# Создание DataFrame
df = pd.DataFrame(normalized_records)

# Приведение EventCode к целому числу
df['EventCode'] = pd.to_numeric(df['EventCode'])

# Список подозрительных EventID (на основе известных индикаторов)
suspicious_ids = [4625, 4648, 4672, 4688, 4698, 4703, 4720, 4732, 4740,
                  4768, 4769, 4776, 4793, 5140, 5156, 5158]

# Фильтрация только подозрительных событий
df_suspicious = df[df['EventCode'].isin(suspicious_ids)]

# Если в данных нет таких EventID, используем ручной отбор (как в нашем случае)
if df_suspicious.empty:
    # Вручную определяем подозрительные: 4703, 4688, 4656
    df_suspicious = df[df['EventCode'].isin([4703, 4688, 4656])]

# Подсчёт частоты
top_events = df_suspicious['EventCode'].value_counts().head(10).reset_index()
top_events.columns = ['EventID', 'Count']

# Визуализация
plt.figure(figsize=(10, 6))
sns.barplot(data=top_events, x='EventID', y='Count', palette='Reds_r')
plt.title('Топ-10 подозрительных событий в WinEventLog')
plt.xlabel('EventID')
plt.ylabel('Количество')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('top10_suspicious_events.png')
plt.show()
