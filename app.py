import argparse
import json
import math
import random
import webbrowser
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlencode, urlparse, parse_qs
from urllib.request import urlopen, Request
from urllib.error import URLError
from model import train

PAGE = Path(__file__).with_name('index.html')
GEO = 'https://geocoding-api.open-meteo.com/v1/search'
FORECAST = 'https://api.open-meteo.com/v1/forecast'


def fetch(url, params):
    req = Request(url+'?'+urlencode(params), headers={'User-Agent':'WeatherLab-Education/1.0'})
    with urlopen(req, timeout=18) as response:
        data = json.load(response)
    if data.get('error'):
        raise ValueError(data.get('reason','Weather service error.'))
    return data


def live(city):
    matches = fetch(GEO, {'name':city,'count':1,'language':'en','format':'json'}).get('results',[])
    if not matches:
        raise ValueError('City not found. Try a city name such as Indore or Mumbai.')
    place = matches[0]
    data = fetch(FORECAST, {'latitude':place['latitude'],'longitude':place['longitude'],
        'current':'temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m',
        'daily':'temperature_2m_max,temperature_2m_min,weather_code,precipitation_probability_max',
        'past_days':92,'forecast_days':7,'timezone':'auto','temperature_unit':'celsius','wind_speed_unit':'kmh'})
    current = data['current']; today = current['time'][:10]; daily = data['daily']
    rows = list(zip(daily['time'],daily['temperature_2m_max']))
    history = [(d,t) for d,t in rows if d<today]
    result = train(history)
    if result['latest_date'] != (date.fromisoformat(today)-timedelta(days=1)).isoformat():
        raise ValueError('Yesterday’s temperature data is missing. Try again later.')
    forecast = [{'date':d,'high':daily['temperature_2m_max'][i],
        'low':daily['temperature_2m_min'][i],'code':daily['weather_code'][i],
        'rain':daily['precipitation_probability_max'][i]}
        for i,d in enumerate(daily['time']) if d>=today]
    return {'mode':'live','location':', '.join(str(place[k]) for k in ('name','admin1','country') if place.get(k)),
        'current':{'temp':current['temperature_2m'],'humidity':current['relative_humidity_2m'],
        'wind':current['wind_speed_10m'],'code':current['weather_code'],'time':current['time']},
        'forecast':forecast,'model':result,'history':history[-14:]}


def demo():
    today = date.today(); rng = random.Random(42)
    history = [((today-timedelta(days=92-i)).isoformat(), round(29+4*math.sin(i/12)+rng.gauss(0,1.3),1)) for i in range(92)]
    return {'mode':'demo','location':'Example city (synthetic data)',
        'current':{'temp':27.4,'humidity':58,'wind':12,'code':2,'time':today.isoformat()},
        'forecast':[{'date':(today+timedelta(days=i)).isoformat(),'high':round(30+math.sin(i)*2,1),
        'low':round(20+math.sin(i),1),'code':[2,0,3,61,2,0,1][i],'rain':[10,5,25,75,15,5,10][i]} for i in range(7)],
        'model':train(history),'history':history[-14:]}


class Handler(BaseHTTPRequestHandler):
    def send(self, status, content, kind):
        self.send_response(status); self.send_header('Content-Type',kind)
        self.send_header('Content-Length',str(len(content))); self.send_header('Cache-Control','no-store')
        self.end_headers(); self.wfile.write(content)

    def reply(self,status,data):
        self.send(status,json.dumps(data,allow_nan=False).encode(),'application/json; charset=utf-8')

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == '/':
            self.send(200,PAGE.read_bytes(),'text/html; charset=utf-8'); return
        if url.path == '/api/demo':
            self.reply(200,demo()); return
        if url.path != '/api/weather':
            self.reply(404,{'error':'Not found'}); return
        city = parse_qs(url.query).get('city',[''])[0].strip()
        if not 2<=len(city)<=100:
            self.reply(400,{'error':'Enter a city name (2–100 characters).'}); return
        try:
            self.reply(200,live(city))
        except (URLError,TimeoutError,OSError):
            self.reply(502,{'error':'Weather service unavailable. Check internet or try the offline demo.'})
        except (ValueError,KeyError,TypeError,IndexError) as exc:
            self.reply(422,{'error':str(exc) if isinstance(exc,ValueError) else 'Incomplete weather data. Try another city.'})


def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--port',type=int,default=8502)
    parser.add_argument('--no-browser',action='store_true'); args=parser.parse_args()
    server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
    url=f'http://127.0.0.1:{args.port}'
    print(f'WeatherLab running at {url} | Ctrl+C to stop',flush=True)
    if not args.no_browser:
        webbrowser.open(url)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()

if __name__=='__main__': main()
