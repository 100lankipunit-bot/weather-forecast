import unittest
from unittest.mock import patch
from datetime import date,timedelta
from model import fit,train
from app import demo,live

class WeatherTests(unittest.TestCase):
    def test_fit(self):
        self.assertEqual(fit([(1,3),(2,5),(3,7)]),(1.0,2.0))
    def test_train(self):
        today=date(2025,1,1)
        rows=[((today+timedelta(days=i)).isoformat(),i+10) for i in range(60)]
        m=train(rows)
        self.assertEqual(m['prediction'],71)
        self.assertEqual(m['mae'],0)
        self.assertEqual(m['target_date'],(today+timedelta(days=61)).isoformat())
    def test_demo(self):
        d=demo();self.assertEqual(d['mode'],'demo');self.assertEqual(len(d['forecast']),7)
    def test_live_mock(self):
        today=date(2025,5,1); dates=[(today+timedelta(days=i)).isoformat() for i in range(-92,7)]
        payload={'current':{'time':today.isoformat()+'T12:00','temperature_2m':30,'relative_humidity_2m':50,'weather_code':0,'wind_speed_10m':10},'daily':{'time':dates,'temperature_2m_max':[30]*99,'temperature_2m_min':[20]*99,'weather_code':[0]*99,'precipitation_probability_max':[0]*99}}
        geo={'results':[{'name':'Test','latitude':1,'longitude':2}]}
        with patch('app.fetch',side_effect=[geo,payload]):
            d=live('Test')
        self.assertEqual(len(d['forecast']),7);self.assertEqual(d['model']['prediction'],30);self.assertEqual(d['model']['history_count'],92)
        self.assertEqual(d['model']['target_date'],'2025-05-02')
    def test_short_history(self):
        with self.assertRaises(ValueError): train([])

if __name__=='__main__': unittest.main()
