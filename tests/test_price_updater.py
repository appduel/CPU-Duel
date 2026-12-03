import importlib.util,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('updater',ROOT/'scripts/update_prices.py');updater=importlib.util.module_from_spec(spec);spec.loader.exec_module(updater)
CPUS=json.loads((ROOT/'data/cpus.json').read_text())['cpus']

class PriceUpdateTests(unittest.TestCase):
    def test_exact_variant(self):
        for title,id in [('AMD Ryzen 5 5600GT','amd-ryzen-5-5600gt'),('Intel Core i5-12400F','intel-core-i5-12400f'),('Core Ultra 5 245KF','intel-core-ultra-5-245kf')]:
            self.assertEqual(updater.exact_model(title,CPUS),id)
        self.assertIsNone(updater.exact_model('Ryzen 5 5600GTR',CPUS))
    def test_product_safety(self):
        offer={'cpu':'amd-ryzen-5-5600gt','currency':'PEN','amount':500,'checkedAt':'2026-01-01','url':'https://example.com/cpu'}
        data={'@type':'Product','name':'Procesador AMD Ryzen 5 5600GT','offers':{'@type':'Offer','priceCurrency':'PEN','price':'399.90','availability':'https://schema.org/InStock'}}
        def fetch(_):return '<script type="application/ld+json">'+json.dumps(data)+'</script>'
        self.assertEqual(updater.check_product(offer,CPUS,fetch)['amount'],399.90)
        for key,value in [('priceCurrency','USD'),('price','NaN'),('availability','https://schema.org/PreOrder'),('priceValidUntil','2020-01-01')]:
            clone=json.loads(json.dumps(data));clone['offers'][key]=value
            with self.assertRaises(ValueError):updater.check_product(offer,CPUS,lambda _: '<script type="application/ld+json">'+json.dumps(clone)+'</script>')
        data['name']='Procesador AMD Ryzen 5 5600G'
        with self.assertRaises(ValueError):updater.check_product(offer,CPUS,fetch)
        self.assertEqual(offer['checkedAt'],'2026-01-01')
    def test_no_compra_combos(self):
        base={'id_producto':123,'nombre':'Procesador AMD Ryzen 5 5600GT','id_categoria':5,'id_subcategoria':27,'precioEspecial':100,'vendible':1,'stock':1}
        self.assertEqual(len(updater.compra_offers([base],CPUS)),1)
        for values in [{'id_categoria':55},{'nombre':base['nombre']+' + Watercooler Corsair'},{'es_outlet':True},{'visible_solo_en_combo':True},{'precioEspecial':0}]:
            self.assertEqual(updater.compra_offers([{**base,**values}],CPUS),[])

if __name__=='__main__':unittest.main()
