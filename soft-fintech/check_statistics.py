"""Check the most recent exported workbook against independent TL calculations."""
from pathlib import Path
import numpy as np
from scipy.stats import skew
from openpyxl import load_workbook

book = load_workbook(max(Path("checks").glob("VBA-*.xlsx"), key=lambda f:f.stat().st_mtime))
assert book["Grafikler"]._images
for column, sheet in enumerate(("İşlemler", "İnceleme"), 2):
    rows = list(book[sheet].values)[1:]
    values = np.array([r[2] for r in rows])
    q1, q3 = np.percentile(values, [25, 75])
    fence = 1.5 * (q3 - q1)
    out = (values < q1 - fence) | (values > q3 + fence)
    expected = [len(values), values.mean(), np.median(values), values.std(), values.var(),
                values.min(), values.max(), skew(values), q1, q3, q3-q1, out.sum()]
    actual = [r[column] for r in list(book["İstatistikler"].values)[1:]]
    np.testing.assert_allclose(actual, expected, rtol=1e-11)
    if column == 2:
        assert {r[0] for r in list(book["İstatistiksel aykırılar"].values)[1:]} == {
            r[0] for r, flag in zip(rows, out) if flag}
        for currency, total, decision, count, percent in list(book["Döviz kararları"].values)[1:]:
            group = [r for r in rows if r[1] == currency]
            assert len(group) == total and sum(r[3] == decision for r in group) == count
            assert abs(100 * count / total - percent) < 1e-9
    else:
        assert [r[1] for r in list(book["En yüksek incelemeler"].values)[1:]] == sorted(values, reverse=True)[:10]
    print(sheet, len(values), "OK")

