import unittest
from unittest.mock import AsyncMock, Mock

from src.ajan1_topla import add_history, normalize_tcmb


def bulletin(day):
    return f'''<Tarih_Date Tarih="{day}">
      <Currency CurrencyCode="USD"><Unit>1</Unit><ForexBuying>40</ForexBuying></Currency>
      <Currency CurrencyCode="EUR"><Unit>1</Unit><ForexBuying>44</ForexBuying></Currency>
    </Tarih_Date>'''.encode()


def response(day):
    return Mock(status=200, ok=True, body=AsyncMock(return_value=bulletin(day)))


class BulletinTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.payload = normalize_tcmb(bulletin("05.01.2026"), enforce_freshness=False)
        self.request = Mock(get=AsyncMock())

    async def test_weekend_holiday_and_year_boundary(self):
        self.request.get.side_effect = [
            response("02.01.2026"), Mock(status=404), response("31.12.2025"),
            response("30.12.2025"), response("29.12.2025"),
        ]
        await add_history(self.payload, self.request, None, 0, 1000)
        rates = self.payload["kurlar"]
        days = ["2026-01-05", "2026-01-02", "2025-12-31", "2025-12-30", "2025-12-29"]
        self.assertEqual([(r["tarih"], r["doviz_cinsi"]) for r in rates],
                         [(d, c) for d in days for c in ("USD", "EUR")])
        self.assertEqual([c.args[0].split("/")[-1] for c in self.request.get.await_args_list],
                         ["02012026.xml", "01012026.xml", "31122025.xml", "30122025.xml", "29122025.xml"])
        for r in rates:
            rate = r["alis_kuru_try"]
            self.assertEqual(rate["uretim_zamani"], r["tarih"] + "T15:30:00+03:00")
            self.assertGreater(rate["deger"], 0)

    async def test_wrong_date(self):
        self.request.get.return_value = response("05.01.2026")
        with self.assertRaises(ValueError):
            await add_history(self.payload, self.request, None, 0, 1000)

    async def test_http_error_does_not_publish_partial_history(self):
        self.request.get.side_effect = [response("02.01.2026"), Mock(status=503, ok=False)]
        with self.assertRaisesRegex(RuntimeError, "503"):
            await add_history(self.payload, self.request, None, 0, 1000)
        self.assertEqual(len(self.payload["kurlar"]), 2)

    async def test_missing_archive_is_bounded(self):
        self.request.get.return_value = Mock(status=404)
        with self.assertRaises(RuntimeError):
            await add_history(self.payload, self.request, None, 0, 1000)
        self.assertEqual(self.request.get.await_count, 15)

    async def test_disallowed_archive(self):
        robots = Mock()
        robots.can_fetch.return_value = False
        with self.assertRaisesRegex(RuntimeError, "robots"):
            await add_history(self.payload, self.request, robots, 0, 1000)
        self.request.get.assert_not_awaited()
