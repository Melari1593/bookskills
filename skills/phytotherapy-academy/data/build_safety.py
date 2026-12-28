"""Curated educational rules from checked institutional sources.
No clinical recommendations are generated. Rule scope is manual, never inferred from molecular edges.
"""
import json
from pathlib import Path
D=Path(__file__).resolve().parent
DATE='2026-12-27'
S=[]
def source(i,title,url,section,kind):
    S.append(dict(id=i,title=title,url=url,section=section,kind=kind,checked=DATE));return i
H=source('SAFE-S01','EMA: Hypericum perforatum, monografía final rev. 1 (2022)','https://www.ema.europa.eu/en/documents/herbal-monograph/final-european-union-herbal-monograph-hypericum-perforatum-l-herba-revision-1_en.pdf','4.3–4.6, 4.8, 5.2','monografía institucional')
HA=source('SAFE-S02','EMA: Hypericum, informe de evaluación rev. 1','https://www.ema.europa.eu/en/documents/herbal-report/final-assessment-report-hypericum-perforatum-l-herba-revision-1_en.pdf','5.5.4, interacciones, p. 209','informe de evaluación')
HC=source('SAFE-S03','EMA: Sandimmun y nombres asociados, remisión','https://www.ema.europa.eu/en/medicines/human/referrals/sandimmun-associated-names','contraindicaciones 4.3','información de medicamentos')
ML=source('SAFE-S04','EMA: Mentha × piperita, hoja, rev. 1','https://www.ema.europa.eu/en/documents/herbal-monograph/european-union-herbal-monograph-mentha-x-piperita-l-folium-revision-1_en.pdf','4.4–4.6, p. 5','monografía institucional')
MO=source('SAFE-S05','EMA: aceite de menta piperita','https://www.ema.europa.eu/en/medicines/herbal/menthae-piperitae-aetheroleum','riesgos según vía e indicación','resumen institucional')
MA=source('SAFE-S06','EMA: Mentha × piperita hoja y aceite, evaluación rev. 1','https://www.ema.europa.eu/en/documents/herbal-report/assessment-report-mentha-x-piperita-l-folium-and-aetheroleum-revision-1_en.pdf','5.6, p. 95','informe de evaluación')
C=source('SAFE-S07','EMA: Calendula officinalis flor, evaluación rev. 1','https://www.ema.europa.eu/en/documents/herbal-report/final-assessment-report-calendula-officinalis-l-flos-revision-1_en.pdf','5.5–5.6, p. 35','informe de evaluación')
G=source('SAFE-S08','EMA: Zingiber officinale rizoma, monografía rev. 1','https://www.ema.europa.eu/en/documents/herbal-monograph/final-european-union-herbal-monograph-zingiber-officinale-roscoe-rhizoma-revision-1_en.pdf','4.6, p. 7','monografía institucional')
GA=source('SAFE-S09','EMA: Zingiber officinale rizoma, evaluación rev. 1','https://www.ema.europa.eu/en/documents/herbal-report/final-assessment-report-zingiber-officinale-roscoe-rhizoma-revision-1_en.pdf','5.5.4, pp. 66 y 70–71','informe de evaluación')
GN=source('SAFE-S10','NCCIH: Ginger, utilidad y seguridad','https://www.nccih.nih.gov/health/ginger','seguridad y embarazo','resumen institucional')
WHO=source('SAFE-S11','OMS: vigilancia de seguridad de plantas medicinales','https://iris.who.int/bitstream/handle/10665/43034/9241592214_eng.pdf','4.3–4.4, pp. 30–32','guía farmacovigilancia')
INV=source('SAFE-S12','INVIMA: vigilancia de medicamentos','https://www.invima.gov.co/productos-vigilados/medicamentos-y-productos-biologicos/vigilancia-sqb','canales y datos de reporte','autoridad Colombia')
REG=source('SAFE-S13','INVIMA: consulta de registros sanitarios','https://www.invima.gov.co/consulta-registros-sanitarios','consulta de producto','autoridad Colombia')
FOREAM=source('SAFE-S14','INVIMA: FOREAM versión 02 (2025)','https://www.invima.gov.co/legacy-files/medicamentos_vigilancia_sqb/ivc-vig-fm026.pdf','p. 3; incluye fitoterapéuticos','autoridad Colombia')
LT=source('SAFE-S15','NIH LiverTox: productos herbales y suplementos','https://www.ncbi.nlm.nih.gov/books/NBK548441/','dificultades de evaluación causal','revisión institucional')
FDA=source('SAFE-S16','openFDA: eventos adversos de medicamentos','https://open.fda.gov/apis/drug/event/','limitaciones de FAERS','documentación API')
FQ=source('SAFE-S17','openFDA: interpretar resultados','https://open.fda.gov/apis/drug/event/understanding-the-api-results/','agregados y limitaciones','documentación API')
R=[]
def rule(i,p,prep,trigger,values,title,priority,evidence,summary,limit,refs,mechanism=None):
    R.append(dict(id='SAFE-R'+str(i).zfill(2),plant_id=p,preparations=prep,trigger=trigger,values=values,title=title,priority=priority,evidence=evidence,summary=summary,limitation=limit,sources=refs,mechanism=mechanism))
# Alert priority is educational review urgency, not a treatment decision or quantified risk.
Hscope='Preparados orales de hipérico. La monografía diferencia extractos de uso establecido y preparados tradicionales según hiperforina y duración; el umbral descrito en la monografía no constituye una dosis recomendada. Si se desconoce el producto, no debe clasificarse como compatible.'
hp=['hypericum_oral']
hmechan='Inducción de enzimas CYP y del transportador P-gp; puede reducir exposición al fármaco.'
rule(1,'PL10',hp,'drug',['ciclosporina','tacrolimus','everolimus','sirolimus'],'Inmunosupresores de margen estrecho','prioritaria','contraindicación documentada en alcance','La EMA documenta incompatibilidad con preparados orales definidos; el descenso de exposición puede comprometer la inmunosupresión.',Hscope+' La referencia a tacrolimus es para uso sistémico; no extrapolar al tópico.',[H,HA,HC],hmechan)
rule(2,'PL10',hp,'drug',['warfarina','acenocumarol','fenprocumon'],'Anticoagulantes cumarínicos','prioritaria','contraindicación documentada en alcance','La interacción puede reducir el efecto anticoagulante; los cambios en uso del hipérico también pueden modificar la exposición.',Hscope,[H,HA],hmechan)
rule(3,'PL10',hp,'drug',['indinavir','fosamprenavir'],'Antirretrovirales: ejemplos documentados','prioritaria','contraindicación documentada en alcance','Se describe disminución de la exposición a determinados antirretrovirales.',Hscope+' No extrapolar a todos los antirretrovirales automáticamente.',[H,HA],hmechan)
rule(4,'PL10',hp,'drug',['imatinib','irinotecan'],'Antineoplásicos: ejemplos documentados','prioritaria','contraindicación documentada en alcance','La autoridad advierte incompatibilidades para fármacos oncológicos concretos.',Hscope+' No sustituye revisión del esquema oncológico.',[H,HA],hmechan)
rule(5,'PL10',hp,'drug',['anticonceptivos_hormonales'],'Anticoncepción hormonal','prioritaria','advertencia documentada','Puede disminuir la exposición hormonal y comprometer la fiabilidad anticonceptiva.',Hscope,[H],hmechan)
rule(6,'PL10',hp,'drug',['digoxina','simvastatina','alprazolam','diazepam','midazolam','metadona','fexofenadina','finasterida','amitriptilina'],'Interacciones farmacocinéticas de revisión','prioritaria','advertencia documentada','La monografía enumera fármacos cuya concentración puede reducirse; el riesgo depende del producto y del medicamento.',Hscope,[H],hmechan)
rule(7,'PL10',hp,'drug',['sertralina','paroxetina','buspirona','isrs'],'Fármacos serotoninérgicos','prioritaria','advertencia documentada','Los efectos serotoninérgicos pueden sumarse; se han descrito episodios de toxicidad serotoninérgica.',Hscope+' La lista no es exhaustiva.',[H], 'Interacción farmacodinámica; no se calcula una probabilidad individual.')
rule(8,'PL10',hp,'context',['embarazo','lactancia'],'Embarazo y lactancia','revision','precaución por datos insuficientes','La monografía desaconseja el uso medicinal en estas situaciones por ausencia de seguridad establecida y señales preclínicas.', 'No es una evaluación de una exposición real ni de riesgo fetal individual.',[H])
rule(9,'PL10',hp,'context',['menor_18'],'Edad pediátrica','revision','precaución por datos insuficientes','No se recomienda el uso oral medicinal en menores de edad según las indicaciones cubiertas.', 'No extrapolar a preparaciones tópicas.',[H])
rule(10,'PL10',hp,'context',['cirugia'],'Período perioperatorio','prioritaria','advertencia documentada','La autoridad indica revisar posibles interacciones con anestésicos antes de una cirugía.','No se propone intervalo de suspensión ni cambio autónomo de tratamiento.',[H])
rule(11,'PL10',['hypericum_oral','hypericum_topical'],'context',['uv_intensa'],'Exposición UV intensa','revision','advertencia documentada','Se advierte riesgo de fotosensibilidad durante el uso medicinal; en uso tópico la advertencia se refiere a las zonas tratadas.', 'Depende de preparación, vía y exposición; no estima riesgo individual.',[H])
rule(12,'PL10',hp,'context',['cualquier_medicacion'],'Revisión de otros medicamentos','revision','advertencia documentada','Se requiere revisión de medicación concomitante aunque el fármaco no aparezca en este catálogo.','La lista de ejemplos y productos no es exhaustiva.',[H])
rule(13,'PL06',['mint_leaf'],'context',['reflujo'],'Menta hoja y reflujo','revision','advertencia documentada','Las preparaciones de hoja pueden agravar la pirosis en personas con reflujo.','No extrapolar a todos los preparados de aceite ni al uso culinario.',[ML])
rule(14,'PL06',['mint_leaf'],'context',['litiasis_biliar','trastorno_biliar'],'Menta hoja y trastorno biliar','revision','advertencia documentada','La monografía solicita precaución con cálculos u otras enfermedades biliares.','La hoja no se equipara al aceite esencial.',[ML])
rule(15,'PL06',['mint_leaf'],'context',['embarazo','lactancia','menor_4'],'Menta hoja: poblaciones con datos escasos','revision','precaución por datos insuficientes','La seguridad del uso medicinal no está establecida en embarazo, lactancia y menores de cuatro años.','Se circunscribe a preparados de hoja.',[ML])
rule(16,'PL06',['mint_oil_gi'],'context',['litiasis_biliar','trastorno_biliar','hepatopatia','aclorhidria'],'Aceite oral de menta para síntomas digestivos','prioritaria','contraindicación documentada en alcance','La EMA restringe el uso de aceite medicinal para molestias abdominales en determinados trastornos hepáticos, biliares o acidez gástrica ausente.','No se aplica a la hoja, ni a usos de aceite por otras vías.',[MO,MA])
rule(17,'PL06',['mint_oil_gi'],'context',['reflujo'],'Aceite oral de menta y pirosis','revision','advertencia documentada','El aceite tomado por vía oral puede producir o agravar ardor; importa la formulación.', 'No extrapolar resultados de cápsulas a aceite sin formular.',[MA])
rule(18,'PL06',['mint_oil_gi','mint_oil_other'],'context',['menor_2'],'Aceite de menta en menores de dos años','prioritaria','contraindicación documentada en alcance','La EMA excluye el uso medicinal de aceite de menta en menores de dos años.','Existen restricciones adicionales según indicación y vía que no están cubiertas por esta regla.',[MO])
rule(19,'PL06',['mint_oil_gi','mint_oil_other'],'context',['embarazo','lactancia'],'Aceite de menta: embarazo y lactancia','revision','precaución por datos insuficientes','El informe considera insuficiente la información de seguridad en estas poblaciones.','No se trata de una evaluación del consumo culinario.',[MA])
rule(20,'PL08',['calendula_skin','calendula_oromucosal'],'context',['alergia_asteraceae'],'Caléndula y alergia a Asteraceae','prioritaria','contraindicación documentada en alcance','Las preparaciones medicinales de flor están contraindicadas en personas con hipersensibilidad a la planta o a su familia botánica.','No determina el riesgo de una formulación cosmética específica.',[C])
rule(21,'PL08',['calendula_skin','calendula_oromucosal'],'context',['embarazo','lactancia'],'Caléndula en embarazo y lactancia','revision','precaución por datos insuficientes','La evaluación no establece seguridad suficiente y no recomienda el uso medicinal en estas poblaciones.','Preparaciones cutáneas u oromucosas evaluadas, no extrapolar.',[C])
rule(22,'PL08',['calendula_skin'],'context',['menor_6'],'Caléndula cutánea en infancia','revision','precaución por datos insuficientes','El informe no recomienda el uso cutáneo medicinal por debajo de seis años.','Distinto de la vía oromucosa.',[C])
rule(23,'PL08',['calendula_oromucosal'],'context',['menor_12'],'Caléndula oromucosa en infancia','revision','precaución por datos insuficientes','El uso oromucoso medicinal por debajo de doce años no se recomienda por insuficiencia de información.','Distinto de la vía cutánea.',[C])
rule(24,'PL07',['ginger_medicinal'],'context',['embarazo'],'Jengibre medicinal en embarazo','revision','precaución por datos insuficientes','NCCIH describe posible beneficio para náusea gestacional; la monografía europea de 2025 conserva una precaución de evitar uso medicinal por insuficiencia de datos de seguridad.','No equivale a prohibición del jengibre alimentario ni a estimación del riesgo individual.',[G,GA,GN])
rule(25,'PL07',['ginger_medicinal'],'context',['lactancia'],'Jengibre medicinal en lactancia','revision','precaución por datos insuficientes','La monografía no establece seguridad durante lactancia.','No extrapolar al uso alimentario.',[G])
rule(26,'PL07',['ginger_medicinal'],'drug',['warfarina','fenprocumon','rivaroxaban'],'Jengibre y anticoagulantes: señal no confirmada','revision','señal clínica incierta','El informe de evaluación revisa casos aislados de sangrado o variaciones de coagulación, pero considera insuficiente la evidencia para establecer una advertencia causal general en la monografía.','No convertir casos aislados ni datos in vitro en contraindicación clínica demostrada; requiere evaluación profesional.',[GA])
rule(27,'PL07',['ginger_medicinal'],'context',['sintomas_gi'],'Jengibre y síntomas digestivos','revision','advertencia documentada','Se describen molestias digestivas y pirosis tras uso oral.','No atribuir automáticamente cada síntoma al jengibre.',[GN])
P={
 'PL10':[('hypericum_oral','Hipérico · preparado medicinal oral'),('hypericum_topical','Hipérico · preparado tópico')],
 'PL06':[('mint_leaf','Menta · hoja medicinal'),('mint_oil_gi','Menta · aceite oral para síntomas digestivos'),('mint_oil_other','Menta · aceite para otra indicación/vía')],
 'PL07':[('ginger_medicinal','Jengibre · rizoma medicinal/suplemento')],
 'PL08':[('calendula_skin','Caléndula · flor, uso cutáneo'),('calendula_oromucosal','Caléndula · flor, vía oromucosa')]
}
gaps=[dict(plant_id=p,reason='No se curaron reglas de seguridad específicas para este taxón/preparación en esta edición. La ausencia de alertas no demuestra seguridad.',status='no_evaluado') for p in ['PL01','PL02','PL03','PL04','PL05','PL09']]
drugs={
 'ciclosporina':['ciclosporine','cyclosporine','cyclosporin','ciclosporin','sandimmun','neoral'],
 'tacrolimus':['tacrolimús','prograf'], 'everolimus':[], 'sirolimus':[], 'warfarina':['warfarin'], 'acenocumarol':['acenocoumarol'], 'fenprocumon':['phenprocoumon','fenprocumón'],
 'indinavir':[], 'fosamprenavir':[], 'imatinib':[], 'irinotecan':['irinotecán'],
 'anticonceptivos_hormonales':['anticonceptivos hormonales','anticonceptivo hormonal','anticonceptivo oral','oral contraceptive','hormonal contraceptive'],
 'digoxina':['digoxin'],'simvastatina':['simvastatin'],'alprazolam':[],'diazepam':[],'midazolam':[],'metadona':['methadone'],'fexofenadina':['fexofenadine'],'finasterida':['finasteride'],'amitriptilina':['amitriptyline'],
 'sertralina':['sertraline'],'paroxetina':['paroxetine'],'buspirona':['buspirone'],'isrs':['ssri','inhibidores selectivos de la recaptacion de serotonina'],'rivaroxaban':['rivaroxabán']
}
contexts={
 'embarazo':'Embarazo','lactancia':'Lactancia','menor_2':'Edad < 2 años','menor_4':'Edad < 4 años','menor_6':'Edad < 6 años','menor_12':'Edad < 12 años','menor_18':'Edad < 18 años','cirugia':'Cirugía programada','uv_intensa':'Exposición UV intensa','cualquier_medicacion':'Otra medicación','reflujo':'Reflujo gastroesofágico','litiasis_biliar':'Litiasis biliar','trastorno_biliar':'Otro trastorno biliar','hepatopatia':'Enfermedad hepática','aclorhidria':'Aclorhidria','alergia_asteraceae':'Alergia Asteraceae','sintomas_gi':'Molestias gastrointestinales'
}
cases=[
 {'id':'CASO-01','title':'Hipérico y tacrolimus','plant':'PL10','prep':'hypericum_oral','drugs':['tacrolimus'],'contexts':[],'expected':['SAFE-R01','SAFE-R12'],'why':'Revisar riesgo de pérdida de exposición y alcance del preparado; no ajustar la medicación desde el visor.'},
 {'id':'CASO-02','title':'Jengibre y warfarina','plant':'PL07','prep':'ginger_medicinal','drugs':['warfarina'],'contexts':[],'expected':['SAFE-R26'],'why':'Es una señal clínica incierta, no una contraindicación causal demostrada.'},
 {'id':'CASO-03','title':'Hoja de menta y litiasis biliar','plant':'PL06','prep':'mint_leaf','drugs':[],'contexts':['litiasis_biliar'],'expected':['SAFE-R14'],'why':'Precaución de hoja, no contraindicaciones del aceite.'},
 {'id':'CASO-04','title':'Aceite oral de menta y litiasis','plant':'PL06','prep':'mint_oil_gi','drugs':[],'contexts':['litiasis_biliar'],'expected':['SAFE-R16'],'why':'Preparación diferente, advertencia regulatoria específica.'},
 {'id':'CASO-05','title':'Caléndula cutánea y alergia','plant':'PL08','prep':'calendula_skin','drugs':[],'contexts':['alergia_asteraceae'],'expected':['SAFE-R20'],'why':'Hipersensibilidad en la preparación medicinal cubierta.'},
 {'id':'CASO-06','title':'Guayaba y medicamento no catalogado','plant':'PL01','prep':'unknown','drugs':['medicamento ficticio'],'contexts':[],'expected':[],'why':'Brecha de cobertura: no hay una conclusión de seguridad.'},
 {'id':'CASO-07','title':'Embarazo y jengibre medicinal','plant':'PL07','prep':'ginger_medicinal','drugs':[],'contexts':['embarazo'],'expected':['SAFE-R24'],'why':'Distinguir evidencia de eficacia de la precaución en seguridad y del consumo como alimento.'}
]
out={'schema_version':'0.4.0','date':DATE,'sources':S,'preparations':{p:[{'id':i,'label':l} for i,l in v] for p,v in P.items()},'rules':R,'gaps':gaps,'drug_aliases':drugs,'contexts':contexts,'cases':cases}
(D/'safety.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
