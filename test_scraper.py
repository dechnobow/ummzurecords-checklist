import unittest
from scraper import metadata, record

class ScraperTest(unittest.TestCase):
    def test_metadata_unicode(self):
        html='<div data-artist="A &amp; B" data-label="Label" data-product-url="/products/m%C3%BAsica"></div>'
        self.assertEqual(metadata(html),{'/products/música':('A & B','Label')})
    def test_record(self):
        p={'id':123,'title':'Title','handle':'música','product_type':'LP','tags':['Jazz'],'images':[{'src':'//ummzurecords.com/a.jpg'}],'variants':[{'available':False}]}
        r=record(p,('Artist','Label'))
        self.assertEqual(r['artist'],'Artist')
        self.assertEqual(r['url'],'https://ummzurecords.com/products/m%C3%BAsica')
        self.assertFalse(r['inStock'])
if __name__=='__main__': unittest.main()
