"""Two-day-ahead temperature regression, using only completed days."""
from statistics import mean
from datetime import date
import math


def fit(pairs):
    xs, ys = zip(*pairs)
    xbar, ybar = mean(xs), mean(ys)
    variance = sum((x-xbar)**2 for x in xs)
    slope = sum((x-xbar)*(y-ybar) for x,y in pairs)/variance if variance else 0.0
    return ybar-slope*xbar, slope


def predict(coeff, x):
    return coeff[0] + coeff[1]*x


def train(rows):
    # Rows are (ISO date, maximum temperature), in chronological order.
    by_day = {date.fromisoformat(d).toordinal(): float(v) for d,v in rows
              if v is not None and math.isfinite(float(v))}
    days = sorted(by_day)
    pairs = [(d, by_day[d], by_day[d+2]) for d in days if d+2 in by_day]
    if len(pairs) < 20:
        raise ValueError('Not enough complete temperature history to train the model.')
    cut = int(len(pairs)*0.8)
    test = pairs[cut:]
    # No training target may come after the first test forecast origin.
    training = [(x,y) for d,x,y in pairs[:cut] if d+2 <= test[0][0]]
    coeff = fit(training)
    errors = [abs(predict(coeff,x)-y) for _,x,y in test]
    baseline = [abs(x-y) for _,x,y in test]
    final = fit([(x,y) for _,x,y in pairs])
    return {'prediction': round(predict(final,by_day[days[-1]]),1),
            'target_date': date.fromordinal(days[-1]+2).isoformat(),
            'latest_date': date.fromordinal(days[-1]).isoformat(),
            'mae': round(mean(errors),2), 'baseline_mae': round(mean(baseline),2),
            'train_count':len(training), 'test_count':len(test),
            'history_count':len(days), 'slope':round(final[1],3),
            'intercept':round(final[0],3)}
