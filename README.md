# WeatherLab — Weather Forecasting using Machine Learning

A local Python web application showing city weather, a seven-day API forecast, and a separately trained linear regression model predicting tomorrow's daily maximum temperature.

## Run on macOS / VS Code

1. Extract this folder and open it in VS Code (**File → Open Folder**).
2. Open **Terminal → New Terminal**. Confirm `ls` shows `app.py`.
3. Run `python3 app.py` (Python 3.9+). Open http://127.0.0.1:8502 if the browser does not open automatically.
4. The offline demo opens immediately, with clearly labelled synthetic data. For real weather, enter a city and click **Get weather**. Internet is required for real data; no API key or additional Python libraries are needed.
5. Stop with Control+C. Run the same command to restart. If the port is busy: `python3 app.py --port 8503`.

## Machine learning

- Algorithm: ordinary least squares linear regression, implemented with Python's standard library.
- Input: maximum temperature two days before the prediction date. Latest completed day (yesterday) is used to predict tomorrow's high, avoiding today's incomplete data.
- Training data: up to 92 recent completed days from Open-Meteo's Forecast API past-days feature (modeled data, not independent station observations).
- Chronological 80/20 split of available input/target pairs, with a boundary gap where needed to prevent future leakage. Test MAE (mean absolute error, °C) and a persistence baseline (use the input temperature unchanged) are shown. After testing, the model refits on all available historical pairs for the next prediction.
- The seven-day forecast and current weather come from Open-Meteo; they are **not** predictions produced by this simple ML model. It does not predict rainfall itself.
- Offline demo is synthetic; its metrics do not establish real-world forecast skill. The model is an educational baseline and may be worse than persistence. Not for emergency or safety-critical use.

## Files

`app.py` — local server and API integration; `model.py` — training, evaluation and inference; `index.html` — responsive HTML/CSS/JS interface; `tests/` — unit and mocked API tests.

## Tests

`python3 -m unittest discover -s tests -v`

## Data attribution

Weather data: [Open-Meteo](https://open-meteo.com/), [Forecast API](https://open-meteo.com/en/docs). City search: [Open-Meteo Geocoding API](https://open-meteo.com/en/docs/geocoding-api), based on GeoNames. Live API free access is intended for non-commercial use, subject to provider terms.

## GitHub

Create an empty repository named `weather-forecast`, then in the project terminal run `git init`, `git add .`, `git commit -m "Initial weather forecasting project"`, `git branch -M main`, `git remote add origin https://github.com/YOUR_USERNAME/weather-forecast.git`, `git push -u origin main`. Replace YOUR_USERNAME. GitHub stores source code; it does not run the Python server automatically.
