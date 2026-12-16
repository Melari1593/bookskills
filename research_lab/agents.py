ROLES = {
 'principal':'Define scope, research question and specialist assignments.',
 'molecular':'Assess molecular mechanisms and distinguish hypotheses from evidence.',
 'bioinformatics':'Identify datasets, computational methods and validation needs.',
 'biomaterials':'Assess material properties, characterization and comparators.',
 'tissue_engineering':'Assess scaffold requirements and biological endpoints.',
 'pharmacology':'Assess mechanisms, exposure and potential interactions.',
 'phytochemistry':'Assess compound identity, extraction evidence and variability.',
 'statistics':'Assess endpoints, bias, replication and sample-size assumptions.',
 'literature':'Assess retrieved evidence and missing study details.',
 'biofabrication':'Assess manufacturing feasibility and quality controls.',
 'regulatory':'Identify ethics, biosafety and regulatory questions; do not certify compliance.',
 'reviewer':'Critique unsupported claims, contradictions and missing controls.'
}
LABS = {
 'regenerative_medicine':['molecular','biomaterials','tissue_engineering','statistics'],
 'mycology':['molecular','biomaterials','tissue_engineering','biofabrication'],
 'phytochemistry':['phytochemistry','pharmacology','molecular'],
 'multiomics':['bioinformatics','molecular','statistics'],
 'biofabrication':['biomaterials','biofabrication','tissue_engineering'],
 'biotextiles':['biomaterials','phytochemistry','biofabrication']
}
