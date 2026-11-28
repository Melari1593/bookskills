"""Construye grafo_mocktails.json a partir de parsed.json (dos libros de mocktails)."""
import json, unicodedata
from collections import Counter

d = json.load(open('parsed.json', encoding='utf-8'))

def norm(s):
    s = s.replace('ď', "d'").replace('’', "'")
    return unicodedata.normalize('NFKD', s.lower())

import re
_cache = {}
def has(t, keys):
    for k in keys:
        nk = norm(k)
        rx = _cache.get(nk)
        if rx is None:
            rx = _cache[nk] = re.compile(r'(?<![a-z])' + re.escape(nk) + (r'(?![a-z])' if len(nk) <= 4 else ''))
        if rx.search(t):
            return True
    return False

# ---------------------------------------------------------------- ingredientes (ES)
ING = [
    (['grapefruit', 'pamplemousse'], 'pomelo'), (['cranberr', 'airelle'], 'arándano rojo'),
    (['pineapple', 'ananas'], 'piña'), (['mango', 'mangue'], 'mango'), (['passion'], 'maracuyá'),
    (['watermelon', 'pastèque'], 'sandía'), (['melon'], 'melón'), (['strawberr', 'fraise'], 'fresa'),
    (['raspberr', 'framboise'], 'frambuesa'), (['blueberr', 'myrtille'], 'arándano'),
    (['blackberr', 'mûre'], 'mora'), (['cherr', 'cerise'], 'cereza'), (['peach', 'pêche'], 'durazno'),
    (['apricot', 'abricot'], 'albaricoque'), (['pear', 'poire'], 'pera'), (['apple', 'pomme'], 'manzana'),
    (['banana', 'banane'], 'banano'), (['kiwi'], 'kiwi'), (['papaya'], 'papaya'), (['avocado'], 'aguacate'),
    (['litchi'], 'lichi'), (['figue', 'fig '], 'higo'), (['pomegranate', 'grenade'], 'granada'),
    (['groseille', 'currant'], 'grosella'), (['rhubarb', 'rhubarbe'], 'ruibarbo'),
    (['fruit du dragon'], 'pitahaya'), (['grape', 'raisin'], 'uva'),
    (['orange'], 'naranja'), (['lime', 'citron vert'], 'lima'), (['lemon', 'citron jaune'], 'limón'),
    (['cucumber', 'concombre'], 'pepino'), (['tomato', 'tomate'], 'tomate'), (['carrot', 'carotte'], 'zanahoria'),
    (['celery', 'céleri'], 'apio'), (['beet', 'betterave'], 'remolacha'), (['pumpkin', 'potiron'], 'calabaza'),
    (['spinach', 'épinard'], 'espinaca'), (['kale'], 'kale'), (['lettuce', 'laitue'], 'lechuga'),
    (['sorrel', 'oseille'], 'acedera'), (['parsley', 'persil'], 'perejil'), (['fève'], 'haba'),
    (['mint', 'menthe'], 'menta'), (['basil', 'basilic'], 'albahaca'), (['rosemary', 'romarin'], 'romero'),
    (['sage', 'sauge'], 'salvia'), (['thyme', 'thym'], 'tomillo'), (['lavender', 'lavande'], 'lavanda'),
    (['verveine'], 'verbena'), (['aneth', 'dill'], 'eneldo'), (['ginger', 'gingembre'], 'jengibre'),
    (['turmeric', 'curcuma'], 'cúrcuma'), (['cinnamon', 'cannelle'], 'canela'), (['curry'], 'curry'),
    (['cardamom'], 'cardamomo'), (['vanill'], 'vainilla'), (['eau de rose', 'rose water', 'rosewater'], 'agua de rosas'),
    (['violette'], 'violeta'), (['hibiscus'], 'hibisco'), (['green tea', 'thé vert'], 'té verde'),
    (['darjeeling'], 'té darjeeling'), (['black tea', 'thé noir', 'iced tea', 'thé glacé'], 'té negro'),
    (['coffee', 'café,', 'café fort', 'expresso', 'espresso'], 'café'), (['cacao', 'cocoa', 'chocolat'], 'cacao'),
    (['caramel'], 'caramelo'), (['honey', 'miel'], 'miel'), (['coconut', 'coco'], 'coco'),
    (['almond', 'amande'], 'almendra'), (['walnut', 'noix de pécan', 'cerneaux', 'noix concass', 'noix hach'], 'nuez'), (['pistach'], 'pistacho'),
    (['quinoa'], 'quinua'), (['oat', 'céréales', 'flocons'], 'avena o cereal'),
    (['spiruline', 'spirulina'], 'espirulina'), (['yogurt', 'yaourt', 'yoghurt'], 'yogur'),
    (['ribot', 'buttermilk'], 'suero de mantequilla'), (['ice cream', 'glace à', 'crème glacée', 'sherbet', 'sorbet'], 'helado'),
    (['milk', 'lait'], 'leche'), (['whey'], 'suero lácteo'), (['egg'], 'huevo pasteurizado'),
    (['rice', 'riz'], 'arroz'), (['souchet'], 'chufa'),
]

def ingredientes(text, title):
    t = norm(title + ' ' + text)
    out = []
    for keys, es in ING:
        if has(t, keys) and es not in out:
            out.append(es)
    # "citron" solo (sin vert ni jaune) = limón en el libro B
    if 'limón' not in out and 'citron' in t.replace('citron vert', '') and 'citronnade' not in t:
        out.append('limón')
    return out

# ---------------------------------------------------------------- técnicas (sección del libro A que las presenta)
TEC = [
    ('shaker', ['shaker', 'secouez', 'shake well', 'shake vigorously'], 'A2.1'),
    ('mortero', ['muddle', 'pilon', 'écrasez'], 'A2.1'),
    ('licuadora', ['blender', 'blend', 'mixez', 'puree'], 'A2.1'),
    ('hielo_picado', ['crushed ice', 'glace pilée'], 'A2.1'),
    ('colador', ['strain', 'filtrez', 'passez', 'sieve', 'chinois'], 'A2.1'),
    ('exprimidor', ['juiced', 'pressez', 'squeeze', 'centrifugeuse', 'juicer'], 'A2.1'),
    ('infusion', ['steep', 'infuse', 'brew'], 'A2.2'),
    ('shrub', ['vinegar', 'vinaigre'], 'A2.5'),
    ('faux', ['non-alcoholic', 'sans alcool', 'bitters'], 'A2.6'),
    ('hielo_sabor', ['frozen', 'congel', 'surgel'], 'A2.7'),
    ('sirope', ['syrup', 'sirop'], 'A2.9'),
    ('citricos', ['lime', 'lemon', 'citron'], 'A2.9'),
    ('hierbas', ['mint', 'basil', 'menthe', 'basilic', 'rosemary', 'romarin', 'sage', 'sauge', 'thyme', 'thym', 'verveine', 'cilantro', 'lavender', 'lavande', 'aneth'], 'A2.9'),
    ('burbujas', ['soda', 'sparkling', 'tonic', 'ginger ale', 'ginger beer', 'eau gazeuse', 'limonade', 'seltzer', 'cola', 'canada dry'], 'A2.9'),
    ('tes', ['tea', 'thé', 'darjeeling', 'rooibos', 'tisane'], 'A2.9'),
]
TEC_ES = {'licuadora': 'licuadora', 'shaker': 'coctelera', 'mortero': 'machacado', 'infusion': 'infusión', 'sirope': 'sirope',
          'burbujas': 'burbujas', 'hielo_picado': 'hielo picado', 'exprimidor': 'jugo exprimido', 'shrub': 'vinagre',
          'hielo_sabor': 'fruta congelada', 'tes': 'té o infusión', 'colador': 'colado'}

def tecnicas(text):
    t = norm(text)
    secs, its = [], []
    for it, keys, sec in TEC:
        if has(t, keys):
            its.append(it)
            if sec not in secs:
                secs.append(sec)
    return secs, its

# ---------------------------------------------------------------- alertas por receta
IMIT = ['façon', 'negroni', 'margarita', 'mojito', 'sangria', 'bloody', 'daïquiri', 'caïpirinha', 'caipirinha', 'spritz',
        'bellini', 'pina colada', 'moscow mule', 'cosmopolitan', 'gimlet', 'sunrise', 'virgin', 'shirley temple',
        'arnold palmer', 'punch', 'cordial']

def alertas(title, text, carbs):
    t = norm(title + ' ' + text)
    t_nocaf = t
    for x in ['cuillerée à café', 'cuillère à café', 'cuillerées à café', 'cuillères à café', 'tasse à expresso', 'tasses à expresso', 'chocolat blanc', 'white chocolate']:
        t_nocaf = t_nocaf.replace(norm(x), '')
    z = []
    if has(t, ['grapefruit', 'pamplemousse']): z.append('Z.1')
    added = has(t, ['sugar', 'sucre', 'cassonade', 'syrup', 'sirop', 'honey', 'miel', 'sherbet', 'ice cream', 'crème glacée',
                    'glace à', 'caramel', 'limonade', 'cola', 'ginger ale', 'agave', 'maple'])
    if added or (carbs and float(carbs) >= 25): z.append('Z.2')
    if has(t, ['honey', 'miel']): z.append('Z.3')
    if has(t_nocaf, ['green tea', 'black tea', 'iced tea', 'thé vert', 'thé noir', 'thé glacé', 'darjeeling', 'coffee', 'café',
                     'espresso', 'expresso', 'cacao', 'cocoa', 'chocolat', 'matcha', 'cola', 'tea bag', 'arnold palmer']): z.append('Z.4')
    if has(norm(title), IMIT) or has(t, ['champagne sans alcool']): z.append('Z.5')
    if has(t, ['kombucha', 'bitters', 'champagne sans alcool']): z.append('Z.6')
    if has(t, ['sorrel', 'oseille', 'spinach', 'épinard', 'rhubarb', 'rhubarbe', 'betterave', 'beet']): z.append('Z.7')
    if has(t, ['spiruline', 'spirulina']): z.append('Z.8')
    if has(t, ['cinnamon', 'cannelle']): z.append('Z.9')
    if has(t, ['turmeric', 'curcuma']): z.append('Z.10')
    if has(t, ['walnut', 'almond', 'amande', 'cerneaux', 'noix concass', 'noix hach', 'noix de pécan', 'noix de cajou', 'pistach', 'cashew', 'noisette', 'peanut', 'cacahu', 'worcestershire', 'soja', ' soy']): z.append('Z.11')
    if has(t, ['hibiscus']): z.append('Z.12')
    if has(norm(title), ['anti-fatigue', 'healthy', 'power', 'goddess', 'sinless', 'detox', 'détox']): z.append('Z.13')
    if has(t, ['egg']): z.append('Z.14')
    return z

def resumen(ings, its, carbs):
    partes = []
    if ings:
        partes.append('Ingredientes clave: ' + ', '.join(ings[:5]) + '.')
    tt = list(dict.fromkeys(TEC_ES[i] for i in its if i in TEC_ES))
    if tt:
        partes.append('Técnica: ' + ', '.join(tt) + '.')
    if carbs:
        partes.append(f'El libro da {carbs} g de carbohidratos por porción.')
    return ' '.join(partes)

# ---------------------------------------------------------------- capítulos A1–A2
chapters, req_sec = [], {}
chapters.append({"num": "A1", "title": "¿Por qué pasarse a los mocktails?", "block": "afund",
    "summary": "Libro A (Narrell, 2021), cap. 1. Define el mocktail y enumera sus ventajas frente al cóctel: salud, calorías, sueño, costo, resaca, juicio y adicción.",
    "sections": [
        {"num": "A1.1", "title": "Qué es un mocktail", "items": ["mocktail"],
         "summary": "Cóctel sin alcohol: imita un clásico o crea una bebida nueva con jugos, sodas, siropes, aguas infusionadas, tés y especias."},
        {"num": "A1.2", "title": "Ventajas según la autora", "items": [],
         "summary": "Lista de beneficios frente al alcohol. Incluye afirmaciones que piden matiz: que son \"más saludables\" y que son seguros para todos, también en el embarazo y en la recuperación."}]})
req_sec["A1.2"] = ["A1.1", "Z.5", "Z.6", "Z.13", "Z.4"]

chapters.append({"num": "A2", "title": "En la cocina del mocktail", "block": "afund",
    "summary": "Libro A, cap. 2. Herramientas de bar, técnicas para dar cuerpo sin alcohol (infusiones, oleo saccharum, shrubs, bases inusuales) e ingredientes esenciales.",
    "sections": [
        {"num": "A2.1", "title": "Herramientas de bar", "items": ["shaker", "mortero", "licuadora", "hielo_picado", "colador", "exprimidor"],
         "summary": "Abrebotellas, gasificador, coctelera, colador, tablas, triturador de hielo, moldes, medidor, exprimidor, mortero, pelador, rallador, licuadora y vasos."},
        {"num": "A2.2", "title": "Infusiones", "items": ["infusion"], "summary": "Dar profundidad con bases infusionadas (té, siropes) en lugar de licores infusionados."},
        {"num": "A2.3", "title": "Oleo saccharum", "items": ["oleo"], "summary": "Azúcar con cáscaras de cítrico en bolsa sin aire por unas horas: saca los aceites aromáticos que le faltan a una bebida sin alcohol."},
        {"num": "A2.4", "title": "Bases inusuales", "items": ["bases_inusuales"], "summary": "Cambiar el agua con gas o el jugo por bases con sabor, como el jugo de pepino."},
        {"num": "A2.5", "title": "Shrubs", "items": ["shrub"], "summary": "Fruta, azúcar, aromáticos y vinagre: el vinagre da el \"mordisco\" que daría el alcohol."},
        {"num": "A2.6", "title": "Bebidas \"faux\" y amargos sin alcohol", "items": ["faux", "amargos"], "summary": "Destilados sin alcohol para imitar un cóctel y amargos para cortar el dulzor; la autora advierte que algunos amargos llevan algo de alcohol."},
        {"num": "A2.7", "title": "Evitar la dilución", "items": ["hielo_sabor"], "summary": "El agua es el enemigo: congelar el propio mocktail o la fruta en cubos y enfriar los ingredientes antes."},
        {"num": "A2.8", "title": "Los cuatro pasos", "items": ["base_baja", "fruta_entera"], "summary": "Base líquida baja en azúcar, fruta entera, hierbas o especias encima y un vaso que haga sentir que es un cóctel."},
        {"num": "A2.9", "title": "Ingredientes esenciales", "items": ["sirope", "citricos", "hierbas", "burbujas", "decoracion", "tes"],
         "summary": "Siropes infusionados, cítricos como sustituto del alcohol, hierbas machacadas, burbujas y aquafaba, decoración, purés, shrubs, tés y amargos."},
        {"num": "A2.10", "title": "Nota de seguridad del libro", "items": [], "summary": "Evitar alérgenos, consultar al médico con enfermedades o fármacos, no usar pomelo con anticoagulantes y vigilar el azúcar en diabetes."}]})
req_sec.update({"A2.3": ["A2.9"], "A2.5": ["A2.9"], "A2.6": ["A1.1", "Z.6"], "A2.8": ["Z.2"], "A2.10": ["Z.1", "Z.2", "Z.11"]})

# ---------------------------------------------------------------- recetas libro A
A_CH = [('MOCKTAILS', 'A3', 'Mocktails (libro A)', 'Libro A, cap. 3, parte 1. Treinta mocktails: sangrías y clásicos sin alcohol, granizados, cordiales, batidos y bebidas de verduras.'),
        ('LEMONADES', 'A4', 'Limonadas (libro A)', 'Libro A, cap. 3, parte 2. Veinte limonadas: clásica, con frutas, con hierbas, con té verde y con lavanda.'),
        ('SMOOTHIE DRINKS', 'A5', 'Smoothies (libro A)', 'Libro A, cap. 3, parte 3. Veinte smoothies con fruta congelada, yogur, agua de coco, semillas y verduras.')]
recA = {r['title']: r for r in d['a']}
for key, num, title, summ in A_CH:
    secs = []
    for k, t in enumerate(d['groups'][key], 1):
        r = recA[t]; sn = f"{num}.{k}"
        tsecs, its = tecnicas(r['text'])
        secs.append({"num": sn, "title": t, "items": ['yogur'] if (num == 'A5' and k == 1) else [],
                     "summary": resumen(ingredientes(r['text'], t), its, r['carbs'])})
        extra = ['A5.1'] if (num == 'A5' and k > 1 and has(norm(r['text']), ['yogurt', 'yaourt'])) else []
        req_sec[sn] = tsecs + alertas(t, r['text'], r['carbs']) + extra
    chapters.append({"num": num, "title": title, "block": "arec", "summary": summ, "sections": secs})

# ---------------------------------------------------------------- recetas libro B
B_CH = [('Mocktails', 'B1', 'Mocktails (libro B)', 'bmoc', 'Libro B (Sauvages, 2015). Treinta y seis versiones sin alcohol de clásicos (cosmopolitan, negroni, mojito, margarita, sangría) y tónicos con flores y especias.'),
        ('Smoothies et jus', 'B2', 'Smoothies y jugos (libro B)', 'bsmo', 'Libro B. Veinticinco smoothies y cuatro jugos, de fruta, de verduras, con yogur, leche de almendra o lait ribot.'),
        ('Milk-shakes', 'B3', 'Milk-shakes (libro B)', 'bmil', 'Libro B. Veintiséis milk-shakes con leche y helado, desde vainilla-caramelo hasta espirulina, té verde y legumbres.'),
        ('Boissons maison', 'B4', 'Bebidas caseras (libro B)', 'bcas', 'Libro B. Limonadas, citronada, tés helados, horchata y lassis.')]
recB = {}
for r in d['b']:
    recB.setdefault(r['chapter'], []).append(r)
title2num = {}
for key, num, title, block, summ in B_CH:
    secs = []
    first_lassi = None
    for k, r in enumerate(recB[key], 1):
        t = r['title']; sn = f"{num}.{k}"; title2num[norm(t)] = sn
        ingtxt = '\n'.join(r['ing'])
        tsecs, its = tecnicas(r['text'])
        items = []
        if num == 'B3' and k == 1:
            items = ['base_milkshake']
        if num == 'B4' and 'lassi' in norm(t) and first_lassi is None:
            items = ['lassi']; first_lassi = sn
        secs.append({"num": sn, "title": t, "items": items, "summary": resumen(ingredientes(ingtxt, t), its, None)})
        extra = []
        if num == 'B3' and k > 1:
            extra.append('B3.1')
        if has(norm(ingtxt), ['yaourt', 'ribot']):
            extra.append(first_lassi if (num == 'B4' and first_lassi and first_lassi != sn) else 'A5.1')
        req_sec[sn] = tsecs + alertas(t, ingtxt + ' ' + ' '.join(r['tip']), None) + extra
    chapters.append({"num": num, "title": title, "block": block, "summary": summ, "sections": secs})

# ---------------------------------------------------------------- capítulo Z: alertas añadidas
Z = [
 ("Z.1", "Pomelo e interacciones con fármacos", "z_pomelo", "Pomelo (toronja) y fármacos", "Furanocumarinas del pomelo → inhiben la CYP3A4 intestinal",
  "Imprecisa. El libro A solo nombra la warfarina. El problema principal es la CYP3A4: el pomelo sube los niveles de más de 85 fármacos, entre ellos algunas estatinas, bloqueadores de canales de calcio, inmunosupresores y antiarrítmicos, con riesgo de rabdomiólisis, arritmias o falla renal. Un vaso puede bastar y el efecto dura horas (Bailey 2013, doi:10.1503/cmaj.120951). Antes de servir recetas con pomelo, pregunta por los medicamentos."),
 ("Z.2", "Azúcar y jugos", "z_azucar", "Azúcar libre y jugos", "Siropes, azúcar, miel, helado, soda y jugos suman azúcar libre",
  "Imprecisa. El libro A dice que los mocktails son \"mucho más saludables\", pero varias recetas superan 25 g de carbohidratos por porción (Grapefruit Fizz: 43 g). En un metaanálisis de 17 cohortes, cada porción diaria de bebida azucarada se asoció a 13 % más diabetes tipo 2 tras ajustar por adiposidad; el jugo de fruta tuvo una asociación menor (7 %) y no es una alternativa saludable (Imamura 2015, doi:10.1136/bmj.h3576). El propio libro A pide bases bajas en azúcar (A2.8): úsalas, y en diabetes cuenta los carbohidratos."),
 ("Z.3", "Miel en menores de 12 meses", "z_miel", "Miel en lactantes", "Riesgo de botulismo infantil",
  "Riesgo omitido. No des recetas con miel a menores de 12 meses: la miel es el único factor de riesgo bien establecido del botulismo infantil (Harris 2024, doi:10.1007/s00284-024-03828-0)."),
 ("Z.4", "Cafeína en tés, café y cacao", "z_cafeina", "Cafeína", "Té verde, té negro, darjeeling, café, cacao y cola",
  "Riesgo omitido. El libro A dice que los mocktails son seguros para niños y embarazadas, pero las recetas con té, café, cacao o cola llevan cafeína. El cacao en polvo tiene ≈ 0,21 % de cafeína y 1,9 % de teobromina (Shively 1984, PMID 6396642). En el embarazo y en niños, cuenta la cafeína total del día; no las sirvas de noche si hay insomnio (interpretación)."),
 ("Z.5", "Bebidas que imitan cócteles y recuperación", "z_recuperacion", "Imitar cócteles en recuperación", "Sabor, vaso y ritual de cóctel → señales de craving",
  "Imprecisa. El libro A dice que los mocktails son seguros para personas en recuperación. En una revisión sistemática de 10 estudios, las bebidas sin o con poco alcohol aumentaron el craving y el deseo de beber en personas con trastorno por consumo de alcohol, más cuanto más grave la dependencia (Caballeria 2022, doi:10.3390/nu14193925). En recuperación, prefiere bebidas que no imiten un cóctel (limonadas, smoothies) y valóralo con el equipo tratante."),
 ("Z.6", "Kombucha, amargos y \"sin alcohol\" con trazas", "z_trazas", "Kombucha y trazas de alcohol", "Kombucha, amargos y espumosos \"sin alcohol\" pueden llevar etanol",
  "Riesgo omitido. La kombucha es fermentada y puede superar 0,5 % de alcohol, lo que motivó métodos de control (Ebersole 2017, doi:10.5740/jaoacint.16-0404). Una revisión no halló beneficios clínicos y sí casos de daño hepático y acidosis (Ernst 2003, doi:10.1159/000071667); hay un caso de acidosis láctica grave en un paciente con VIH (Kole 2009, doi:10.1177/0885066609332963). Los amargos llevan alcohol (lo dice el libro A). En embarazo, niños, recuperación, inmunosupresión o enfermedad hepática, no uses kombucha ni amargos con alcohol."),
 ("Z.7", "Acedera, espinaca, ruibarbo y remolacha: oxalato", "z_oxalato", "Oxalato en jugos verdes", "Hojas y raíces ricas en oxalato, licuadas en cantidad",
  "Riesgo omitido. En el libro A, \"sorrel\" es acedera (Rumex), una hoja rica en ácido oxálico, no jamaica; se licúa cruda con espinaca. Hay casos de nefropatía por oxalato e insuficiencia renal aguda por \"juicing\" con jugos ricos en oxalato, sobre todo con enfermedad renal crónica (Getting 2013, doi:10.1016/j.amjmed.2013.03.019). Con enfermedad renal o cálculos de oxalato, no los tomes a diario."),
 ("Z.8", "Espirulina", "z_espirulina", "Espirulina en batidos", "Milk-shake à la spiruline (libro B)",
  "Matiz. La espirulina puede tener microcistinas si el lote está contaminado, y casi toda su \"B12\" es pseudovitamina inactiva (ver Super Powders 9.3 y nutraceuticos 12). Compra producto con análisis de toxinas; no la uses como fuente de B12."),
 ("Z.9", "Canela cassia y cumarina", "z_canela", "Canela cassia", "Recetas con canela molida o en rama",
  "Riesgo omitido. La canela cassia tiene cumarina; la ingesta tolerable es 0,1 mg/kg al día y un niño de 15 kg llega con unos 0,5 g de cassia (BfR). Usa canela de Ceilán (ver healing-herbal-infusions, tabla de seguridad)."),
 ("Z.10", "Cúrcuma con pimienta", "z_curcuma", "Cúrcuma con pimienta", "Turmeric Mocktail (libro A)",
  "Matiz. La cúrcuma como especia en la comida no se asocia a daño hepático; los suplementos concentrados o con piperina sí (DILIN 2022, doi:10.1016/j.amjmed.2022.09.026). La piperina aumenta la absorción de algunos fármacos. Con anticoagulantes o enfermedad hepática o biliar, consulta."),
 ("Z.11", "Alérgenos", "z_alergenos", "Alérgenos en mocktails", "Frutos secos, leche, huevo, soya y pescado (salsa Worcestershire)",
  "Matiz. El libro A pide evitar los alérgenos. Las recetas con nuez, almendra, pistacho, horchata, leche, yogur, huevo o salsa Worcestershire (anchoa) deben avisarse a los invitados. Rotula la bebida en una fiesta (interpretación)."),
 ("Z.12", "Hibisco (jamaica)", "z_hibisco", "Jugo de hibisco", "Jus d'hibiscus aux framboises (libro B)",
  "Matiz. El hibisco baja la presión arterial (−7 mmHg sistólica en metaanálisis); con antihipertensivos, vigila la hipotensión. No lo uses en el embarazo (ver healing-herbal-infusions, bebida 1)."),
 ("Z.13", "Afirmaciones de salud", "z_claims", "Nombres y promesas de salud", "\"Anti-fatigue\", \"healthy\", \"power\", \"sinless\" y beneficios del cap. 1",
  "Sin evidencia humana. Ninguna receta de los dos libros tiene ensayos. Un nombre como \"anti-fatiga\" o \"power drink\" no es una indicación: la fatiga persistente necesita buscar la causa (ver healing-herbal-infusions, sección 14)."),
 ("Z.14", "Huevo en batidos", "z_huevo", "Huevo en batidos", "Producto de huevo y claras pasteurizadas (libro A)",
  "Matiz. El libro A usa producto de huevo y claras pasteurizadas: está bien. No los cambies por huevo crudo, sobre todo en embarazo, niños, adultos mayores e inmunosupresión (riesgo de Salmonella; ver FERRANDI S3)."),
]
zsecs, zitems = [], {}
for num, title, iid, ititle, formula, caution in Z:
    zsecs.append({"num": num, "title": title, "items": [iid]})
    zitems[iid] = {"title": ititle, "formula": formula, "summary": "Alerta añadida al grafo; no está en los libros.", "caution": caution}
chapters.insert(0, {"num": "Z", "title": "Alertas de evidencia (añadidas, no son de los libros)", "block": "zal",
    "summary": "Riesgos y matices verificados en PubMed el 2026-11-28 que los libros omiten o simplifican. Cada receta enlaza las alertas que le aplican.",
    "sections": zsecs})

# ---------------------------------------------------------------- ítems
items = {
 "mocktail": {"title": "Mocktail", "formula": "cóctel − alcohol", "summary": "Bebida sin alcohol que imita un cóctel o crea uno nuevo."},
 "shaker": {"title": "Coctelera (shaker)", "summary": "Mezcla y enfría jugos, siropes y hielo; muchas traen colador."},
 "mortero": {"title": "Mortero de bar (muddler)", "summary": "Machaca hierbas, especias y fruta para soltar sus aromas en la bebida."},
 "licuadora": {"title": "Licuadora", "summary": "Para granizados, purés y smoothies."},
 "hielo_picado": {"title": "Hielo picado", "summary": "Muchos mocktails lo piden; enfría rápido pero diluye más."},
 "colador": {"title": "Colador fino", "summary": "Quita pulpa y restos de hierbas al servir."},
 "exprimidor": {"title": "Exprimidor", "summary": "Jugo fresco de cítricos u otras frutas; mejora el sabor frente al embotellado."},
 "infusion": {"title": "Infusión", "summary": "Bases con té, especias o hierbas en remojo para dar profundidad."},
 "oleo": {"title": "Oleo saccharum", "formula": "cáscara de cítrico + azúcar → sirope aromático", "summary": "Saca los aceites de la cáscara con azúcar, sin calor."},
 "bases_inusuales": {"title": "Bases inusuales", "summary": "Jugo de pepino u otras bases con sabor en lugar de agua con gas."},
 "shrub": {"title": "Shrub", "formula": "fruta + azúcar + vinagre", "summary": "\"Vinagre para beber\": acidez y mordisco sin alcohol."},
 "faux": {"title": "Destilados sin alcohol", "summary": "Imitan el perfil de un licor; no saben igual."},
 "amargos": {"title": "Amargos sin alcohol", "summary": "Unas gotas cortan el dulzor; muchos llevan algo de alcohol."},
 "hielo_sabor": {"title": "Hielo de mocktail y fruta congelada", "summary": "Cubos hechos con la bebida o fruta congelada: enfrían sin diluir."},
 "base_baja": {"title": "Base baja en azúcar", "summary": "Agua mineral con gas, agua de coco o kombucha en lugar de jugo azucarado."},
 "fruta_entera": {"title": "Fruta entera", "summary": "Aporta fibra; congelada enfría sin aguar."},
 "sirope": {"title": "Sirope infusionado", "formula": "azúcar : agua = 1 : 1 + hierba o especia", "summary": "Se cocina, se infusiona y se cuela; el libro A dice que dura 2 semanas en la nevera."},
 "citricos": {"title": "Cítricos", "summary": "Lima o limón dan la acidez y frescura que reemplazan al alcohol."},
 "hierbas": {"title": "Hierbas machacadas", "summary": "Albahaca, menta y cilantro, machacadas con un poco de azúcar."},
 "burbujas": {"title": "Burbujas y aquafaba", "summary": "Soda, tónica o ginger beer aligeran; la aquafaba batida da espuma."},
 "decoracion": {"title": "Decoración", "summary": "Vaso adecuado, cáscaras, hierbas, flores comestibles y bordes de especias."},
 "tes": {"title": "Tés e infusiones", "summary": "Rooibos, rosa mosqueta o tés con flores y especias dan profundidad."},
 "yogur": {"title": "Yogur y lácteos fermentados", "summary": "Dan cuerpo y acidez a smoothies y lassis."},
 "base_milkshake": {"title": "Base de milk-shake", "formula": "leche + helado (+ fruta) en licuadora", "summary": "Base del capítulo de milk-shakes del libro B."},
 "lassi": {"title": "Lassi", "formula": "yogur + agua o leche + fruta o especia", "summary": "Bebida india de yogur batido."},
}
items.update(zitems)
req_items = {"oleo": ["citricos"], "shrub": ["sirope"], "sirope": ["infusion"], "amargos": ["faux"], "hielo_sabor": ["licuadora"],
             "lassi": ["yogur"], "base_milkshake": ["licuadora"], "z_recuperacion": ["mocktail"], "z_trazas": ["amargos"],
             "z_azucar": ["sirope"]}

# ---------------------------------------------------------------- recursos
bidx = d['b_index']
def nums(lst):
    return [title2num[norm(t)] for t in lst if norm(t) in title2num]
resources = [
 {"id": "RA", "title": "Tablas de conversión (libro A)", "usedBy": ["A2.8"]},
 {"id": "RB0", "title": "Equivalencias de medidas (libro B)", "usedBy": ["B1.1"]},
 {"id": "RB1", "title": "Índice: antojo de cítricos (libro B)", "usedBy": nums(bidx["Envie d'agrumes"])},
 {"id": "RB2", "title": "Índice: antojo de frutos rojos (libro B)", "usedBy": nums(bidx["Envie de fruits rouges"])},
 {"id": "RB3", "title": "Índice: antojo de frutas exóticas (libro B)", "usedBy": nums(bidx["Envie de fruits exotiques"])},
]

nrec = sum(len(c['sections']) for c in chapters if c['num'][0] in 'AB' and c['num'] not in ('A1', 'A2'))
graph = {
 "meta": {"title": "Mocktails: dos libros como grafo",
          "subtitle": f"Libro A: Kathrin Narrell, Mocktails (2021) · Libro B: Dominique Sauvages, Mocktails, jus, smoothies, milk-shakes & Co. (Mango, 2015) · {nrec} recetas, técnicas y {len(Z)} alertas de evidencia",
          "itemLabel": "Técnica o alerta", "itemLabelPlural": "Técnicas y alertas",
          "resourceLabel": "Tabla o índice", "resourceLabelPlural": "Tablas e índices",
          "searchHint": "Buscar: oleo saccharum, pomelo, Mojito, lassi…"},
 "blocks": {"afund": {"name": "Libro A · fundamentos y técnicas"}, "arec": {"name": "Libro A · recetas"},
            "bmoc": {"name": "Libro B · mocktails"}, "bsmo": {"name": "Libro B · smoothies y jugos"},
            "bmil": {"name": "Libro B · milk-shakes"}, "bcas": {"name": "Libro B · bebidas caseras"},
            "zal": {"name": "Alertas de evidencia (añadidas)", "color": "#B07A12"}},
 "chapters": chapters, "items": items, "resources": resources,
 "requires": {"chapters": {"A2": ["A1"], "A3": ["A2"], "A4": ["A2"], "A5": ["A2"], "B1": ["A2"], "B2": ["A2"], "B3": ["A2"], "B4": ["A2"]},
              "sections": {k: list(dict.fromkeys(v)) for k, v in req_sec.items() if v}, "items": req_items}}
json.dump(graph, open('grafo_mocktails.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
ns = sum(len(c['sections']) for c in chapters)
nreq = sum(len(v) for v in graph['requires']['sections'].values())
cz = Counter(z for v in graph['requires']['sections'].values() for z in v if z.startswith('Z'))
print('capítulos', len(chapters), 'secciones', ns, 'recetas', nrec, 'ítems', len(items), 'req secciones', nreq, dict(sorted(cz.items(), key=lambda x: float(x[0][2:]))))
