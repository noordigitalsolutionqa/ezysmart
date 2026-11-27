from urllib.parse import urlencode

GROUPS = [["Men","aqsa-men",["Thobes","Jubbas","Farsi Kurta Sets","Pathani Suits"]],["Women","aqsa-women",["Modest Dresses","Tunics","Co-ord Sets","Jilbabs","Modest Activewear"]],["Abayas & Pardhas","aqsa-abayas-pardhas",["Classic Black","White Abayas","Dubai Abayas","Front Open","Embroidered","Printed","Denim","Butterfly","Korean Nida","Turkish","Two-Piece","Zip Front","Keffiyeh","Pardhas","Shrugs"]],["Kaftans","aqsa-kaftans",["Irani Kaftans","Designer Kaftans"]],["Hijabs","aqsa-hijabs",["Chiffon","Georgette","Jersey","Cotton","Satin","Instant Hijabs"]],["Kids","aqsa-kids",["Girls Abayas","Girls Hijabs","Boys Thobes","Kids Kurta Sets"]],["Hajj & Umrah","aqsa-hajj-umrah",["Ihram","Pilgrimage Essentials"]],["Prayer Wear","aqsa-prayer-wear",["Prayer Dresses","Khimars"]],["Accessories","aqsa-accessories",["Niqabs","Inner Caps","Hijab Magnets","Hijab Pins","Sleeve Extenders"]],["Luxury Collection","aqsa-luxury-collection",["Bridal Abayas","Occasion Wear","Premium Embroidery"]],["Fragrances","aqsa-fragrances",["Attars","Perfumes"]],["Islamic Lifestyle","aqsa-islamic-lifestyle",["Prayer Mats","Tasbih","Gift Sets"]]]

def navigation(request):
    items = [{"name": "New Arrivals", "query": "collection=new"}]
    items += [{"name": name, "query": urlencode({"category": slug})} for name, slug, children in GROUPS]
    items += [{"name": "Featured", "query": "collection=featured"}, {"name": "Sale", "query": "collection=sale"}]
    return {"aqsa_navigation": items}
