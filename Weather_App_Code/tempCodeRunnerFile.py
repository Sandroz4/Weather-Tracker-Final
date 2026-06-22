import requests
import matplotlib.pyplot as plt
import csv
import json

c = input("enter city: ")

g_url = f"https://geocoding-api.open-meteo.com/v1/search?name={c}&count=1"
try:
    g_req = requests.get(g_url, timeout=10)
    g_data = g_req.json()
except:
    print("network error")
    exit()

if not g_data or 'results' not in g_data or len(g_data['results']) == 0:
    print("city not found")
    exit()

lat = g_data['results'][0]['latitude']
lon = g_data['results'][0]['longitude']
name = g_data['results'][0]['name']

w_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max,windspeed_10m_max&timezone=auto"
try:
    w_req = requests.get(w_url, timeout=10)
    w_data = w_req.json()
except:
    print("could not get weather data")
    exit()

dts = w_data['daily']['time']
hi = w_data['daily']['temperature_2m_max']
lo = w_data['daily']['temperature_2m_min']
rain = w_data['daily']['precipitation_probability_max']
wind = w_data['daily']['windspeed_10m_max']

mid = []
for i in range(len(hi)):
    mid.append((hi[i] + lo[i]) / 2)

total_hi = 0
for x in hi:
    total_hi += x
avg_hi = total_hi / len(hi)

total_rain = 0
for x in rain:
    total_rain += x
avg_rain = total_rain / len(rain)

with open('weather_data.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['date', 'max_temp', 'min_temp', 'rain_prob', 'max_wind'])
    for i in range(len(dts)):
        writer.writerow([dts[i], hi[i], lo[i], rain[i], wind[i]])

with open('weather_data.json', 'w', encoding='utf-8') as f:
    json.dump(w_data, f, indent=4)

plt.style.use('seaborn-v0_8-whitegrid')
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10), sharex=True)

ax1.fill_between(dts, lo, hi, color='#3498db', alpha=0.15, label='temp range')
ax1.plot(dts, hi, marker='^', color='#e74c3c', linewidth=2, label='max temp (°C)')
ax1.plot(dts, lo, marker='v', color='#3498db', linewidth=2, label='min temp (°C)')
ax1.plot(dts, mid, marker='o', color='#2ecc71', linestyle='--', linewidth=1.5, label='avg temp (°C)')

for i in range(1, len(dts)):
    if hi[i] < hi[i-1] - 4:
        ax1.annotate('sharp drop', xy=(dts[i], hi[i]), xytext=(-15, 15), textcoords='offset points', color='#9b59b6', weight='bold', arrowprops=dict(arrowstyle='->', color='#9b59b6'))

ax1.set_title(f"weather forecast for {name}", fontsize=14, weight='bold')
ax1.set_ylabel("temperature (°C)", fontsize=12)
ax1.legend(loc='upper left')

stats_text = f"avg max temp: {avg_hi:.1f}°C\navg rain prob: {avg_rain:.1f}%"
ax1.text(0.82, 0.05, stats_text, transform=ax1.transAxes, bbox=dict(boxstyle='round,pad=0.5', facecolor='white', alpha=0.8, edgecolor='#bdc3c7'))

ax2.bar(dts, rain, color='#9b59b6', alpha=0.6, width=0.4, label='rain probability (%)')
ax2.plot(dts, wind, color='#e67e22', marker='x', linewidth=2, label='max wind speed (km/h)')
ax2.set_ylabel("rain % / wind speed", fontsize=12)
ax2.set_xlabel("date", fontsize=12)
ax2.legend(loc='upper left')

plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig('weather_analysis.png', dpi=300)
plt.show()