import requests
import csv
import time
import statistics

def main():
    cities = []
    try:
        with open('cities.csv', 'r') as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                if row:
                    cities.append(row[0])
    except:
        print("Создай файл с городами cities.csv")
        return
    
    pogoda = []
    for i, city in enumerate(cities, 1):
        print(f"\n{i}. {city}")
        
        headers = {'User-Agent': 'MyWeatherBot/1.0'}
        
        try:
            r = requests.get(
                f"https://nominatim.openstreetmap.org/search?q={city}&format=json&limit=1",
                headers=headers, 
                timeout=10
            )
            data = r.json()
            lat = float(data[0]['lat'])
            lon = float(data[0]['lon'])
            print(f"{lat:.3f}, {lon:.3f}")
        except:
            print("Координаты ошибка")
            time.sleep(3)
            continue
        
        try:
            url = f"https://api.open-meteo.com/v1/forecast"
            params = {
                'latitude': lat, 
                'longitude': lon,
                'current': 'temperature_2m,relative_humidity_2m,wind_speed_10m',
                'timezone': 'auto'
            }
            r = requests.get(url, params=params, timeout=10)
            data = r.json()
            temp = data['current']['temperature_2m']
            vlazh = data['current']['relative_humidity_2m']
            wind = data['current']['wind_speed_10m']
            
            pogoda.append({'city': city, 'temp': temp, 'vlazh': vlazh, 'wind': wind})
            print(f"{temp:.1f}°C, {vlazh}% влажн., {wind:.1f} км/ч")
        except:
            print("Погода ошибка")
        
        time.sleep(3)
    
    if not pogoda:
        print("Нет данных")
        return
    
    print("\n" + "="*40)
    print("Погода:")
    print(f"{'Город':<12} {'T':<6} {'Вл%':<4} {'Ветер'}")
    print("-"*35)
    for p in pogoda:
        print(f"{p['city']:<12} {p['temp']:<5.1f}° {p['vlazh']:<3.0f}%  {p['wind']:<4.1f}")
    
    temps = [p['temp'] for p in pogoda]
    print(f"\nСтатистика:")
    print(f"{'Показатель':<12} {'Среднее':<8} {'Макс':<6} {'Мин':<6}")
    print("-"*40)
    
    metrics = ['temp', 'vlazh', 'wind']
    names = {'temp': 'Темп °C', 'vlazh': 'Влажн %', 'wind': 'Ветер'}
    
    for metric in metrics:
        values = [p[metric] for p in pogoda]
        print(f"{names[metric]:<12} {statistics.mean(values):<7.1f} "
              f"{max(values):<5.1f}  {min(values):<5.1f}")

    with open("погода.txt", "w", encoding="utf-8") as f:
        f.write("Анализ погоды\n\n")
        f.write("По городам:\n")
        for p in pogoda:
            f.write(f"{p['city']}: {p['temp']:.1f}°C, {p['vlazh']:.0f}% "
                   f"{p['wind']:.1f}км/ч\n")
        
        f.write("\nСтатистика:\n")
        f.write("-"*30 + "\n")
        for metric in metrics:
            values = [p[metric] for p in pogoda]
            f.write(f"{names[metric]}: ср={statistics.mean(values):.1f}, "
                   f"макс={max(values):.1f}, мин={min(values):.1f}\n")

    
    print("\nСохранено: погода.txt")

if __name__ == "__main__":
    main()

