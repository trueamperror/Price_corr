"""
Spot-Futures Price Normalization and Decorrelation Calculator with Real Exchange Data
"""

import sys
import requests
import time
import math
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional, Dict, Tuple

try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

class ExchangeAPI:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Price-Correlation-Tool/1.0',
            'Accept': 'application/json'
        })
    
    def get_binance_spot_data(self, symbol: str) -> Optional[Dict]:
        """Получение данных спот рынка Binance"""
        try:
            url = f"https://api.binance.com/api/v3/exchangeInfo"
            response = self.session.get(url, timeout=10)
            if response.status_code != 200:
                return None
            
            data = response.json()
            for s in data['symbols']:
                if s['symbol'] == symbol and s['status'] == 'TRADING':
                    tick_size = None
                    for f in s['filters']:
                        if f['filterType'] == 'PRICE_FILTER':
                            tick_size = float(f['tickSize'])
                            break
                    
                    # Получаем текущую цену
                    price_url = f"https://api.binance.com/api/v3/ticker/price?symbol={symbol}"
                    price_response = self.session.get(price_url, timeout=10)
                    if price_response.status_code == 200:
                        price_data = price_response.json()
                        return {
                            'price': float(price_data['price']),
                            'tick_size': tick_size,
                            'symbol': symbol
                        }
            return None
        except Exception:
            return None
    
    def get_binance_futures_data(self, symbol: str) -> Optional[Dict]:
        """Получение данных фьючерсов Binance"""
        try:
            url = f"https://fapi.binance.com/fapi/v1/exchangeInfo"
            response = self.session.get(url, timeout=10)
            if response.status_code != 200:
                return None
            
            data = response.json()
            for s in data['symbols']:
                if s['symbol'] == symbol and s['status'] == 'TRADING':
                    tick_size = None
                    for f in s['filters']:
                        if f['filterType'] == 'PRICE_FILTER':
                            tick_size = float(f['tickSize'])
                            break
                    
                    # Получаем текущую цену
                    price_url = f"https://fapi.binance.com/fapi/v1/ticker/price?symbol={symbol}"
                    price_response = self.session.get(price_url, timeout=10)
                    if price_response.status_code == 200:
                        price_data = price_response.json()
                        return {
                            'price': float(price_data['price']),
                            'tick_size': tick_size,
                            'symbol': symbol
                        }
            return None
        except Exception:
            return None
    
    def get_bybit_spot_data(self, symbol: str) -> Optional[Dict]:
        """Получение данных спот рынка Bybit"""
        try:
            # Получаем информацию об инструменте
            info_url = f"https://api.bybit.com/v5/market/instruments-info?category=spot&symbol={symbol}"
            response = self.session.get(info_url, timeout=10)
            if response.status_code != 200:
                return None
            
            data = response.json()
            if data['retCode'] != 0 or not data['result']['list']:
                return None
            
            instrument = data['result']['list'][0]
            tick_size = float(instrument['priceFilter']['tickSize'])
            
            # Получаем текущую цену
            price_url = f"https://api.bybit.com/v5/market/tickers?category=spot&symbol={symbol}"
            price_response = self.session.get(price_url, timeout=10)
            if price_response.status_code == 200:
                price_data = price_response.json()
                if price_data['retCode'] == 0 and price_data['result']['list']:
                    return {
                        'price': float(price_data['result']['list'][0]['lastPrice']),
                        'tick_size': tick_size,
                        'symbol': symbol
                    }
            return None
        except Exception:
            return None
    
    def get_bybit_futures_data(self, symbol: str) -> Optional[Dict]:
        """Получение данных фьючерсов Bybit"""
        try:
            # Получаем информацию об инструменте
            info_url = f"https://api.bybit.com/v5/market/instruments-info?category=linear&symbol={symbol}"
            response = self.session.get(info_url, timeout=10)
            if response.status_code != 200:
                return None
            
            data = response.json()
            if data['retCode'] != 0 or not data['result']['list']:
                return None
            
            instrument = data['result']['list'][0]
            tick_size = float(instrument['priceFilter']['tickSize'])
            
            # Получаем текущую цену
            price_url = f"https://api.bybit.com/v5/market/tickers?category=linear&symbol={symbol}"
            price_response = self.session.get(price_url, timeout=10)
            if price_response.status_code == 200:
                price_data = price_response.json()
                if price_data['retCode'] == 0 and price_data['result']['list']:
                    return {
                        'price': float(price_data['result']['list'][0]['lastPrice']),
                        'tick_size': tick_size,
                        'symbol': symbol
                    }
            return None
        except Exception:
            return None
    
    def get_okx_spot_data(self, symbol: str) -> Optional[Dict]:
        """Получение данных спот рынка OKX"""
        try:
            # Получаем информацию об инструменте
            info_url = f"https://www.okx.com/api/v5/public/instruments?instType=SPOT&instId={symbol}"
            response = self.session.get(info_url, timeout=10)
            if response.status_code != 200:
                return None
            
            data = response.json()
            if data['code'] != '0' or not data['data']:
                return None
            
            instrument = data['data'][0]
            tick_size = float(instrument['tickSz'])
            
            # Получаем текущую цену
            price_url = f"https://www.okx.com/api/v5/market/ticker?instId={symbol}"
            price_response = self.session.get(price_url, timeout=10)
            if price_response.status_code == 200:
                price_data = price_response.json()
                if price_data['code'] == '0' and price_data['data']:
                    return {
                        'price': float(price_data['data'][0]['last']),
                        'tick_size': tick_size,
                        'symbol': symbol
                    }
            return None
        except Exception:
            return None
    
    def get_okx_futures_data(self, symbol: str) -> Optional[Dict]:
        """Получение данных фьючерсов OKX (SWAP)"""
        try:
            # Получаем информацию об инструменте
            info_url = f"https://www.okx.com/api/v5/public/instruments?instType=SWAP&instId={symbol}"
            response = self.session.get(info_url, timeout=10)
            if response.status_code != 200:
                return None
            
            data = response.json()
            if data['code'] != '0' or not data['data']:
                return None
            
            instrument = data['data'][0]
            tick_size = float(instrument['tickSz'])
            
            # Получаем текущую цену
            price_url = f"https://www.okx.com/api/v5/market/ticker?instId={symbol}"
            price_response = self.session.get(price_url, timeout=10)
            if price_response.status_code == 200:
                price_data = price_response.json()
                if price_data['code'] == '0' and price_data['data']:
                    return {
                        'price': float(price_data['data'][0]['last']),
                        'tick_size': tick_size,
                        'symbol': symbol
                    }
            return None
        except Exception:
            return None

class PriceNormalizer:
    def __init__(self):
        self.api = ExchangeAPI()
    
    def normalize_price(self, price: float, tick_size: float) -> int:
        if tick_size <= 0:
            raise ValueError("Tick size должен быть больше 0")
        
        price_decimal = Decimal(str(price))
        tick_decimal = Decimal(str(tick_size))
        ticks = price_decimal / tick_decimal
        return int(ticks.quantize(Decimal('1'), rounding=ROUND_HALF_UP))
    
    def calculate_decorrelation(self, spot_ticks: int, futures_ticks: int) -> float:
        if spot_ticks == 0:
            raise ValueError("Spot цена не может быть равна 0")
        
        decorrelation = ((futures_ticks - spot_ticks) / spot_ticks) * 100
        return round(decorrelation, 6)
    
    def get_symbol_variations(self, base_symbol: str) -> Dict[str, Dict[str, str]]:
        """Генерирует вариации символов для разных бирж"""
        base = base_symbol.upper().replace('-', '').replace('/', '')
        
        return {
            'binance': {
                'spot': f"{base}",
                'futures': f"{base}"
            },
            'bybit': {
                'spot': f"{base}",
                'futures': f"{base}"
            },
            'okx': {
                'spot': f"{base[:3]}-{base[3:]}",
                'futures': f"{base[:3]}-{base[3:]}-SWAP"
            }
        }
    
    def fetch_exchange_data(self, symbol: str) -> Dict:
        """Получение данных со всех бирж"""
        variations = self.get_symbol_variations(symbol)
        results = {}
        
        exchanges = [
            ('binance', self.api.get_binance_spot_data, self.api.get_binance_futures_data),
            ('bybit', self.api.get_bybit_spot_data, self.api.get_bybit_futures_data),
            ('okx', self.api.get_okx_spot_data, self.api.get_okx_futures_data)
        ]
        
        for exchange, spot_func, futures_func in exchanges:
            print(f"Получение данных с {exchange.upper()}...")
            
            spot_symbol = variations[exchange]['spot']
            futures_symbol = variations[exchange]['futures']
            
            spot_data = spot_func(spot_symbol)
            futures_data = futures_func(futures_symbol)
            
            if spot_data and futures_data:
                results[exchange] = {
                    'spot': spot_data,
                    'futures': futures_data
                }
                print(f"✓ {exchange.upper()}: Spot {spot_data['price']}, Futures {futures_data['price']}")
            else:
                print(f"✗ {exchange.upper()}: Данные не найдены")
            
            time.sleep(0.1)  # Небольшая задержка между запросами
        
        return results
    
    def analyze_exchange_data(self, exchange_data: Dict) -> Dict:
        """Анализ данных с бирж"""
        results = {}
        
        for exchange, data in exchange_data.items():
            try:
                spot_price = data['spot']['price']
                spot_tick = data['spot']['tick_size']
                futures_price = data['futures']['price']
                futures_tick = data['futures']['tick_size']
                
                spot_ticks = self.normalize_price(spot_price, spot_tick)
                futures_ticks = self.normalize_price(futures_price, futures_tick)
                decorrelation = self.calculate_decorrelation(spot_ticks, futures_ticks)
                
                results[exchange] = {
                    'spot_price': spot_price,
                    'spot_tick_size': spot_tick,
                    'spot_ticks': spot_ticks,
                    'futures_price': futures_price,
                    'futures_tick_size': futures_tick,
                    'futures_ticks': futures_ticks,
                    'decorrelation_percent': decorrelation,
                    'ticks_difference': futures_ticks - spot_ticks
                }
            except Exception as e:
                print(f"Ошибка анализа {exchange}: {e}")
        
        return results
    
    def normalize_to_base_units(self, spot_price: float, spot_tick: float, futures_price: float, futures_tick: float) -> tuple:
        """Умное приведение цен к единому масштабу"""
        
        # Приводим к тикам через собственные tick_size
        spot_ticks = round(spot_price / spot_tick)
        futures_ticks = round(futures_price / futures_tick)
        
        print(f"Первичные тики: Spot={spot_ticks}, Futures={futures_ticks}")
        
        # Определяем масштабный коэффициент между тиками
        if spot_ticks != 0:
            ratio = futures_ticks / spot_ticks
            
            # Если разница в 10+ раз, ищем правильный масштаб
            if ratio > 10:
                # Futures больше - нужно уменьшить
                scale_factor = round(ratio / 10) * 10  # Округляем до ближайшего 10, 100, 1000
                normalized_futures_ticks = round(futures_ticks / scale_factor)
                print(f"Коррекция: Futures {futures_ticks} / {scale_factor} = {normalized_futures_ticks}")
                
            elif ratio < 0.1:
                # Spot больше - нужно увеличить futures
                scale_factor = round((1/ratio) / 10) * 10
                normalized_futures_ticks = round(futures_ticks * scale_factor)
                print(f"Коррекция: Futures {futures_ticks} * {scale_factor} = {normalized_futures_ticks}")
                
            else:
                # Масштабы близки
                normalized_futures_ticks = futures_ticks
                print("Масштабы близки, коррекция не нужна")
        else:
            normalized_futures_ticks = futures_ticks
        
        # Используем наименьший tick для единообразия
        min_tick = min(spot_tick, futures_tick)
        
        return spot_ticks, normalized_futures_ticks, min_tick

    def analyze_manual(self, spot_price: float, spot_tick_size: float, futures_price: float, futures_tick_size: float) -> dict:
        """Ручной анализ с нормализацией к базовым единицам"""
        
        # Приводим к базовым единицам
        spot_ticks, futures_ticks, base_tick = self.normalize_to_base_units(
            spot_price, spot_tick_size, futures_price, futures_tick_size
        )
        
        decorrelation = self.calculate_decorrelation(spot_ticks, futures_ticks)
        
        return {
            "original_spot_price": spot_price,
            "original_futures_price": futures_price,
            "base_tick_size": base_tick,
            "spot_ticks": spot_ticks,
            "futures_ticks": futures_ticks,
            "decorrelation_percent": decorrelation,
            "ticks_difference": futures_ticks - spot_ticks
        }

def print_results(results: Dict):
    """Вывод результатов анализа"""
    print("\n" + "="*80)
    print("РЕЗУЛЬТАТЫ АНАЛИЗА")
    print("="*80)
    
    for exchange, data in results.items():
        print(f"\n{exchange.upper()}:")
        print(f"  Spot:    {data['spot_price']:>12.8f} (tick: {data['spot_tick_size']}) → {data['spot_ticks']:,} тиков")
        print(f"  Futures: {data['futures_price']:>12.8f} (tick: {data['futures_tick_size']}) → {data['futures_ticks']:,} тиков")
        print(f"  Разница: {data['ticks_difference']:>12,} тиков")
        print(f"  Раскореляция: {data['decorrelation_percent']:>8.6f}%")

def load_config():
    """Загрузка конфигурации из файла config.txt"""
    try:
        with open('config.txt', 'r') as f:
            lines = [line.strip() for line in f.readlines() if line.strip()]
            if len(lines) == 1:
                return {'mode': 'exchange', 'symbol': lines[0]}
            elif len(lines) == 4:
                return {
                    'mode': 'manual',
                    'spot_price': float(lines[0]),
                    'spot_tick': float(lines[1]),
                    'futures_price': float(lines[2]),
                    'futures_tick': float(lines[3])
                }
    except FileNotFoundError:
        return None
    except Exception as e:
        print(f"Ошибка чтения конфигурации: {e}")
        return None

def create_config_template():
    """Создание шаблона конфигурации"""
    template = """# Конфигурация для анализа цен
# 
# Режим 1: Анализ с биржи (одна строка - символ)
# BTCUSDT
#
# Режим 2: Ручной анализ (4 строки - цены и tick size)
# 4277.32
# 0.01
# 4275.54
# 0.01
#
# Раскомментируйте нужный режим:

BTCUSDT
"""
    
    with open('config.txt', 'w') as f:
        f.write(template)
    print("Создан файл config.txt с шаблоном конфигурации")

def main():
    normalizer = PriceNormalizer()
    
    # Проверяем наличие файла конфигурации
    if len(sys.argv) == 1:
        config = load_config()
        if config:
            if config['mode'] == 'exchange':
                print(f"Анализ из config.txt: {config['symbol']}")
                exchange_data = normalizer.fetch_exchange_data(config['symbol'])
                if exchange_data:
                    results = normalizer.analyze_exchange_data(exchange_data)
                    if results:
                        print_results(results)
                    else:
                        print("Ошибка анализа данных")
                else:
                    print("Не удалось получить данные ни с одной биржи")
                return
            elif config['mode'] == 'manual':
                print("Ручной анализ из config.txt")
                result = normalizer.analyze_manual(
                    config['spot_price'], config['spot_tick'],
                    config['futures_price'], config['futures_tick']
                )
                print(f"Spot тики: {result['spot_ticks']:,}")
                print(f"Futures тики: {result['futures_ticks']:,}")
                print(f"Разница тиков: {result['ticks_difference']:,}")
                print(f"Раскореляция: {result['decorrelation_percent']}%")
                return
    
    if len(sys.argv) == 2 and sys.argv[1] == '--create-config':
        create_config_template()
        return
    
    if len(sys.argv) == 2:
        # Режим получения данных с бирж
        symbol = sys.argv[1]
        print(f"Анализ инструмента: {symbol}")
        
        exchange_data = normalizer.fetch_exchange_data(symbol)
        if not exchange_data:
            print("Не удалось получить данные ни с одной биржи")
            return
        
        results = normalizer.analyze_exchange_data(exchange_data)
        if results:
            print_results(results)
        else:
            print("Ошибка анализа данных")
            
    elif len(sys.argv) == 5:
        # Ручной режим с аргументами
        try:
            spot_price = float(sys.argv[1])
            spot_tick = float(sys.argv[2])
            futures_price = float(sys.argv[3])
            futures_tick = float(sys.argv[4])
            
            result = normalizer.analyze_manual(spot_price, spot_tick, futures_price, futures_tick)
            
            print(f"Исходные цены:")
            print(f"  Spot: {result['original_spot_price']}")
            print(f"  Futures: {result['original_futures_price']}")
            print(f"Базовый tick size: {result['base_tick_size']}")
            print(f"Spot тики: {result['spot_ticks']:,}")
            print(f"Futures тики: {result['futures_ticks']:,}")
            print(f"Разница тиков: {result['ticks_difference']:,}")
            print(f"Раскореляция: {result['decorrelation_percent']}%")
            
        except ValueError:
            print("Ошибка: все аргументы должны быть числами")
    else:
        # Интерактивный режим
        print("Выберите режим:")
        print("1. Анализ с биржи (введите символ, например: BTCUSDT)")
        print("2. Ручной ввод данных")
        
        try:
            choice = input("Выбор (1/2): ").strip()
            
            if choice == '1':
                symbol = input("Введите символ инструмента: ").strip()
                if not symbol:
                    print("Символ не может быть пустым")
                    return
                
                print(f"Анализ инструмента: {symbol}")
                exchange_data = normalizer.fetch_exchange_data(symbol)
                if not exchange_data:
                    print("Не удалось получить данные ни с одной биржи")
                    return
                
                results = normalizer.analyze_exchange_data(exchange_data)
                if results:
                    print_results(results)
                else:
                    print("Ошибка анализа данных")
                    
            elif choice == '2':
                spot_price = float(input("Spot цена: "))
                spot_tick = float(input("Spot tick size: "))
                futures_price = float(input("Futures цена: "))
                futures_tick = float(input("Futures tick size: "))
                
                result = normalizer.analyze_manual(spot_price, spot_tick, futures_price, futures_tick)
                
                print(f"Исходные цены:")
                print(f"  Spot: {result['original_spot_price']}")
                print(f"  Futures: {result['original_futures_price']}")
                print(f"Базовый tick size: {result['base_tick_size']}")
                print(f"Spot тики: {result['spot_ticks']:,}")
                print(f"Futures тики: {result['futures_ticks']:,}")
                print(f"Разница тиков: {result['ticks_difference']:,}")
                print(f"Раскореляция: {result['decorrelation_percent']}%")
            else:
                print("Неверный выбор")
                
        except ValueError:
            print("Ошибка: введите корректные данные")
        except (EOFError, KeyboardInterrupt):
            print("\nВыход")

if __name__ == "__main__":
    main()