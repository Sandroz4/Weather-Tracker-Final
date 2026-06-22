import requests
import matplotlib.pyplot as plt
import csv
import json
from datetime import datetime

city = input("Enter city: ")

geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1"
try:
    geo_res = requests.get(geo_url, timeout=10)
    geo_data = geo_res.json()
except Exception:
    print("Network error, please check your internet connection.")
    exit()

if not geo_data or 'results' not in geo_data or len(geo_data['results']) == 0:
    print("Could not find that city, try checking the spelling.")
    exit()

first_result = geo_data['results'][0]
lat = first_result['latitude']
lon = first_result['longitude']
city_name = first_result['name']

weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max,windspeed_10m_max&timezone=auto"
try:
    weather_res = requests.get(weather_url, timeout=10)
    weather_data = weather_res.json()
except Exception:
    print("Failed to download weather data.")
    exit()

dates = weather_data['daily']['time']
max_temps = weather_data['daily']['temperature_2m_max']
min_temps = weather_data['daily']['temperature_2m_min']
rain_probs = weather_data['daily']['precipitation_probability_max']
wind_speeds = weather_data['daily']['windspeed_10m_max']

plot_labels = []
for d in dates:
    date_object = datetime.strptime(d, "%Y-%m-%d")
    weekday = date_object.strftime("%A")
    plot_labels.append(f"{d}\n({weekday})")

avg_temps = []
for i in range(len(max_temps)):
    average = (max_temps[i] + min_temps[i]) / 2
    avg_temps.append(average)

temp_sum = 0
for t in max_temps:
    temp_sum += t
average_max_temp = temp_sum / len(max_temps)

rain_sum = 0
for r in rain_probs:
    rain_sum += r
average_rain_prob = rain_sum / len(rain_probs)

with open('weather_data.csv', 'w', newline='', encoding='utf-8') as csv_file:
    writer = csv.writer(csv_file)
    writer.writerow(['date', 'max_temp', 'min_temp', 'rain_prob', 'max_wind'])
    for i in range(len(dates)):
        writer.writerow([dates[i], max_temps[i], min_temps[i], rain_probs[i], wind_speeds[i]])

with open('weather_data.json', 'w', encoding='utf-8') as json_file:
    json.dump(weather_data, json_file, indent=4)

plt.style.use('seaborn-v0_8-whitegrid')
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10), sharex=True)

ax1.fill_between(plot_labels, min_temps, max_temps, color='#3498db', alpha=0.15, label='temp range')
ax1.plot(plot_labels, max_temps, marker='^', color='#e74c3c', linewidth=2, label='max temp (°C)')
ax1.plot(plot_labels, min_temps, marker='v', color='#3498db', linewidth=2, label='min temp (°C)')
ax1.plot(plot_labels, avg_temps, marker='o', color='#2ecc71', linestyle='--', linewidth=1.5, label='avg temp (°C)')

for i in range(1, len(plot_labels)):
    if max_temps[i] < max_temps[i-1] - 4:
        ax1.annotate('sharp drop', xy=(plot_labels[i], max_temps[i]), xytext=(-15, 15), textcoords='offset points', color='#9b59b6', weight='bold', arrowprops=dict(arrowstyle='->', color='#9b59b6'))

ax1.set_title(f"weather forecast for {city_name}", fontsize=14, weight='bold')
ax1.set_ylabel("temperature (°C)", fontsize=12)
ax1.legend(loc='upper left')

stats_box_text = f"avg max temp: {average_max_temp:.1f}°C\navg rain prob: {average_rain_prob:.1f}%"
ax1.text(0.82, 0.05, stats_box_text, transform=ax1.transAxes, bbox=dict(boxstyle='round,pad=0.5', facecolor='white', alpha=0.8, edgecolor='#bdc3c7'))

ax2.bar(plot_labels, rain_probs, color='#9b59b6', alpha=0.6, width=0.4, label='rain probability (%)')
ax2.plot(plot_labels, wind_speeds, color='#e67e22', marker='x', linewidth=2, label='max wind speed (km/h)')
ax2.set_ylabel("rain % / wind speed", fontsize=12)
ax2.set_xlabel("date", fontsize=12)
ax2.legend(loc='upper left')

plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig('weather_analysis.png', dpi=300)
plt.show()