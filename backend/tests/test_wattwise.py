import os,sys,unittest
sys.path.insert(0,os.path.join(os.path.dirname(__file__),".."))
from datastructures import balance,linear_search,binary_search,PriorityQueue
from server import appliance_id,appliance_values

APPS=[{"id":1,"name":"Heater","watts":2000,"priority":"low","is_on":1},{"id":2,"name":"Fridge","watts":180,"priority":"critical","is_on":1},{"id":3,"name":"AC","watts":1500,"priority":"high","is_on":1},{"id":4,"name":"TV","watts":150,"priority":"low","is_on":0}]

class TestWattWise(unittest.TestCase):
    def test_priority_order(self):
        pq=PriorityQueue()
        for a in APPS[:3]: pq.push(a)
        self.assertEqual([pq.pop()["name"] for _ in range(3)],["Fridge","AC","Heater"])
    def test_balance_defers_low(self):
        r=balance(APPS,2000)
        self.assertEqual([a["name"] for a in r["running"]],["Fridge","AC"])
        self.assertEqual([a["name"] for a in r["deferred"]],["Heater"])
        self.assertEqual(r["used"],1680)
    def test_off_appliance_ignored(self):
        r=balance(APPS,5000); self.assertNotIn("TV",[a["name"] for a in r["running"]])
    def test_linear_search(self):
        r=linear_search([120,300,750],750); self.assertTrue(r["found"]); self.assertEqual(r["comparisons"],3)
    def test_binary_search(self):
        r=binary_search([750,120,300],300); self.assertTrue(r["found"]); self.assertLessEqual(r["comparisons"],2)
    def test_not_found(self):
        self.assertFalse(linear_search([1,2],9)["found"])
    def test_valid_appliance_values(self):
        self.assertEqual(appliance_values({"name":" Fan ","watts":"75","priority":"HIGH","hours":2}),("Fan","General",75.0,"high","Home",2.0))
    def test_invalid_appliance_values(self):
        for payload in [{},{"name":"Fan"},{"name":"","watts":75},{"name":"Fan","watts":0},{"name":"Fan","watts":"abc"},{"name":"Fan","watts":75,"priority":"urgent"},{"name":"Fan","watts":75,"hours":25}]:
            with self.subTest(payload=payload),self.assertRaises(ValueError):
                appliance_values(payload)
    def test_invalid_appliance_id(self):
        for path in ["/api/appliances/abc/toggle","/api/appliances/0","/api/appliances/-1"]:
            with self.subTest(path=path),self.assertRaises(ValueError):
                appliance_id(path)

if __name__=="__main__": unittest.main()
