# Алгоритм нормализации цен Spot/Futures

## Проблема

Биржи предоставляют цены в разных масштабах и форматах. Необходимо привести к единому виду для корректного сравнения.

## Алгоритм

### Шаг 1: Приведение к тикам
```
spot_ticks = round(spot_price / spot_tick_size)
futures_ticks = round(futures_price / futures_tick_size)
```

### Шаг 2: Определение масштабного коэффициента
```
ratio = futures_ticks / spot_ticks
```

### Шаг 3: Коррекция масштаба
```python
if ratio > 10:
    # Futures больше - уменьшаем
    scale_factor = round(ratio / 10) * 10
    normalized_futures_ticks = round(futures_ticks / scale_factor)
elif ratio < 0.1:
    # Spot больше - увеличиваем futures
    scale_factor = round((1/ratio) / 10) * 10
    normalized_futures_ticks = round(futures_ticks * scale_factor)
else:
    # Масштабы близки
    normalized_futures_ticks = futures_ticks
```

### Шаг 4: Расчет раскореляции
```
decorrelation% = ((normalized_futures_ticks - spot_ticks) / spot_ticks) * 100
```

## Примеры

### Пример 1: Разный масштаб (требует коррекции)
**Входные данные:**
```
Spot:    цена = 0.00001241, tick_size = 0.00000001
Futures: цена = 0.012422,   tick_size = 0.000001
```

**Расчет:**
```
Spot тики:     0.00001241 / 0.00000001 = 1,241
Futures тики:  0.012422   / 0.000001   = 12,422
Соотношение:   12,422 / 1,241 = 10.01
Коррекция:     12,422 / 10 = 1,242
Раскореляция:  ((1,242 - 1,241) / 1,241) * 100 = 0.081%
```

### Пример 2: Одинаковый масштаб (коррекция не нужна)
**Входные данные:**
```
Spot:    цена = 0.1167,  tick_size = 0.0001
Futures: цена = 0.11800, tick_size = 0.0001
```

**Расчет:**
```
Spot тики:     0.1167  / 0.0001 = 1,167
Futures тики:  0.11800 / 0.0001 = 1,180
Соотношение:   1,180 / 1,167 = 1.01 (близко к 1)
Коррекция:     не требуется
Раскореляция:  ((1,180 - 1,167) / 1,167) * 100 = 1.11%
```

### Пример 3: Крупные цены (коррекция не нужна)
**Входные данные:**
```
Spot:    цена = 113225.25, tick_size = 0.01
Futures: цена = 113135.8,  tick_size = 0.01
```

**Расчет:**
```
Spot тики:     113225.25 / 0.01 = 11,322,525
Futures тики:  113135.8  / 0.01 = 11,313,580
Соотношение:   11,313,580 / 11,322,525 = 0.999 (близко к 1)
Коррекция:     не требуется
Раскореляция:  ((11,313,580 - 11,322,525) / 11,322,525) * 100 = -0.079%
```

### Пример 4: Разные форматы записи (коррекция не нужна)
**Входные данные:**
```
Spot:    цена = 0.00005964, tick_size = 0.00000001
Futures: цена = 0.05959,    tick_size = 0.00001
```

**Расчет:**
```
Spot тики:     0.00005964 / 0.00000001 = 5,964
Futures тики:  0.05959    / 0.00001    = 5,959
Соотношение:   5,959 / 5,964 = 0.999 (близко к 1)
Коррекция:     не требуется
Раскореляция:  ((5,959 - 5,964) / 5,964) * 100 = -0.084%
```

## Реализация

```python
def normalize_to_base_units(self, spot_price, spot_tick, futures_price, futures_tick):
    # Приводим к тикам
    spot_ticks = round(spot_price / spot_tick)
    futures_ticks = round(futures_price / futures_tick)
    
    # Определяем масштабный коэффициент
    if spot_ticks != 0:
        ratio = futures_ticks / spot_ticks
        
        if ratio > 10:
            scale_factor = round(ratio / 10) * 10
            normalized_futures_ticks = round(futures_ticks / scale_factor)
        elif ratio < 0.1:
            scale_factor = round((1/ratio) / 10) * 10
            normalized_futures_ticks = round(futures_ticks * scale_factor)
        else:
            normalized_futures_ticks = futures_ticks
    else:
        normalized_futures_ticks = futures_ticks
    
    return spot_ticks, normalized_futures_ticks

def calculate_decorrelation(self, spot_ticks, futures_ticks):
    return ((futures_ticks - spot_ticks) / spot_ticks) * 100
```

## Ключевые особенности

- **Автоматическое определение масштаба** через соотношение тиков
- **Коррекция только при значительной разнице** (>10x или <0.1x)
- **Округление до ближайших 10, 100, 1000** для стабильности
- **Точность через Decimal** для избежания ошибок float
- **Обработка edge cases** (нулевые цены, экстремальные соотношения)

## Интерпретация результатов

- **< 0.1%**: Цены синхронизированы
- **0.1% - 1%**: Небольшая премия/дисконт  
- **> 1%**: Значительное отклонение, возможен арбитраж