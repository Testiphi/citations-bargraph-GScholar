import io
import unittest
from contextlib import redirect_stderr
from importlib import import_module
from unittest.mock import patch

import matplotlib

matplotlib.use('Agg')
chart = import_module('citations-bargraph-GScholar')


class RotationTest(unittest.TestCase):
    @patch.object(chart, 'get_citations_years')
    def test_tick_angles(self, fetch):
        soup = chart.BeautifulSoup('<div id="gsc_prf_in">Example Author</div>', 'lxml')
        fetch.return_value = soup, [3, 5], [2020, 2021]
        with matplotlib.rc_context({'text.usetex': False, 'font.serif': ['DejaVu Serif']}):
            for args, expected in [([], 90), (['-r', '0'], 0), (['--rotation=37.5'], 37.5)]:
                with self.subTest(args=args), patch.object(chart.plt, 'savefig'), patch.object(chart.plt, 'clf'):
                    try:
                        chart.main([*args, 'example'])
                        labels = chart.plt.gca().get_xticklabels()
                        self.assertEqual([label.get_rotation() for label in labels], [expected, expected])
                    finally:
                        chart.plt.close()

    @patch.object(chart, 'get_citations_years')
    def test_invalid_rotation_exits_before_fetching(self, fetch):
        for value in ['bad', 'nan', 'inf']:
            with self.subTest(value=value), redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as error:
                    chart.main(['--rotation', value, 'example'])
                self.assertEqual(error.exception.code, 2)
        fetch.assert_not_called()
