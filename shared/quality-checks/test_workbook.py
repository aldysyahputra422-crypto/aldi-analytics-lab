import unittest
from openpyxl import Workbook
from workbook import inspect_sheet


class QualityTest(unittest.TestCase):
    def setUp(self):
        self.sheet = Workbook().active
        self.sheet.append(["Qty", "Amount"])
        self.sheet.append([2, "=ROUND(A2*3,2)"])

    def test_local(self):
        self.assertFalse(inspect_sheet(self.sheet))

    def test_panes(self):
        for position in ["A2", "B1", "B2"]:
            self.sheet.freeze_panes = position
            self.assertTrue(inspect_sheet(self.sheet))

    def test_references(self):
        for formula in ["=A$2", "=SUM(Tab!A2)", "=INDIRECT(A2)", "=offset(A2,1,0)", "#REF!"]:
            self.sheet["B2"] = formula
            self.assertTrue(inspect_sheet(self.sheet), formula)
