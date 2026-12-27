"""Educational tissue engineering: dimensionless benchmark models, not clinical predictions."""
import argparse, hashlib, json, math, sys, re, subprocess
from pathlib import Path
from collections import deque
from importlib.metadata import version
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]; EX=ROOT/'references/tissue-examples'
def load(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,x):
    with Path(p).open('x',encoding='utf-8') as f: json.dump(x,f,ensure_ascii=False,indent=2,allow_nan=False)
def manifest():
    m=load(EX/'manifest.json')
    if m['data_kind']!='synthetic' or any(Path(k).name!=k or sha(EX/k)!=v for k,v in m['files'].items()): raise ValueError('Invalid example provenance')
    return m
def check_da(da,n):
    if not isinstance(n,int) or not 8<=n<=4096 or not isinstance(da,(int,float)) or not math.isfinite(da) or not 0<=da<=100: raise ValueError('Da or grid outside benchmark domain')
def exact(r,da,geometry):
    if geometry not in ('slab','sphere'): raise ValueError('Unknown geometry')
    if da==0: return 1.
    q=math.sqrt(da)
    if geometry=='slab': return math.cosh(q*r)/math.cosh(q)
    return q/math.sinh(q) if r==0 else math.sinh(q*r)/(r*math.sinh(q))
def diffusion(da=4.,n=64,geometry='sphere'):
    """Finite volume on [0,1], symmetry at 0, outer concentration=1; normalized D=1."""
    check_da(da,n)
    if geometry not in ('slab','sphere'): raise ValueError('Unknown geometry')
    d=1 if geometry=='slab' else 3; h=1/n
    lo=[];diag=[];hi=[];rhs=[];vol=[];xs=[]
    for i in range(n):
        a,b=i*h,(i+1)*h; v=(b**d-a**d)/d;vol.append(v);xs.append((a+b)/2)
        left=a**(d-1)/h if i else 0.;right=b**(d-1)/h*(2 if i==n-1 else 1)
        lo.append(-left);hi.append(-right if i<n-1 else 0);diag.append(left+right+da*v);rhs.append(right if i==n-1 else 0.)
    for i in range(1,n):
        q=lo[i]/diag[i-1];diag[i]-=q*hi[i-1];rhs[i]-=q*rhs[i-1]
    c=[0.]*n;c[-1]=rhs[-1]/diag[-1]
    for i in range(n-2,-1,-1):c[i]=(rhs[i]-hi[i]*c[i+1])/diag[i]
    err=max(abs(u-exact(r,da,geometry)) for r,u in zip(xs,c))
    flux=2*(1-c[-1])/h;sink=da*sum(v*u for v,u in zip(vol,c))
    if min(c)<-1e-10 or max(c)>1+1e-10: raise ValueError('Nonphysical discrete benchmark')
    return {'geometry':geometry,'da':da,'n':n,'r':xs,'c':c,'center_cell':c[0],'analytic_center':exact(0,da,geometry),'max_error':err,'balance_residual':abs(flux-sink),'normalized_inward_flux':flux,'integrated_sink':sink,'data_kind':'synthetic'}
def convergence(da=4.,geometry='sphere'):
    rows=[diffusion(da,n,geometry) for n in (16,32,64,128)]
    return [{'n':r['n'],'max_error':r['max_error'],'balance_residual':r['balance_residual']} for r in rows]
def organoid(da=4.,threshold=.5):
    if not 0<threshold<1: raise ValueError('Threshold outside normalized scale')
    results=[]
    for scale in (.5,1.,2.):
        d=da*scale**2;check_da(d,128);r=diffusion(d,128,'sphere')
        # volume-weighted fraction of concentration above a purely didactic threshold.
        frac=sum(((i+1)/128)**3-(i/128)**3 for i,c in enumerate(r['c']) if c>=threshold)
        results.append({'radius_factor':scale,'da':d,'center':r['analytic_center'],'fraction_above_threshold':frac})
    return {'scenarios':results,'threshold':threshold,'interpretation':'not viable fraction; no cell kinetics, perfusion or biological calibration'}
def mechanics(p):
    f,Ea,Eb,strain=(p[k] for k in ('solid_fraction','solid_modulus','soft_modulus','strain'))
    if not all(isinstance(x,(int,float)) and math.isfinite(x) for x in (f,Ea,Eb,strain)) or not 0<f<1 or not 0<Eb<=Ea<=100 or not 0<=strain<=.1: raise ValueError('Invalid normalized mechanical parameters')
    lower=1/(f/Ea+(1-f)/Eb);upper=f*Ea+(1-f)*Eb
    return {'reuss_bound':lower,'voigt_bound':upper,'stress_bounds':[lower*strain,upper*strain],'energy_density_bounds':[.5*lower*strain**2,.5*upper*strain**2],'mechanosensing_proxy':upper/(1+upper),'interpretation':'linear elastic mixture bounds, no actual tissue, no YAP/TAZ prediction'}
def scaffold(n=18,period=6,width=2):
    if not all(isinstance(x,int) for x in (n,period,width)) or not 6<=n<=60 or not 2<=period<=n or not 1<=width<period: raise ValueError('Invalid voxel dimensions')
    # union of orthogonal straight channels; a geometric benchmark only.
    def pore(x,y,z): return sum(q%period<width for q in (x,y,z))>=2
    pts={(x,y,z) for x in range(n) for y in range(n) for z in range(n) if pore(x,y,z)}
    starts={p for p in pts if p[0]==0};dist={p:0 for p in starts};q=deque(starts)
    while q:
        x,y,z=q.popleft()
        for a,b,c in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            k=(x+a,y+b,z+c)
            if k in pts and k not in dist:dist[k]=dist[(x,y,z)]+1;q.append(k)
    ends=[v for p,v in dist.items() if p[0]==n-1]
    return {'grid':[n]*3,'porosity':len(pts)/n**3,'inlet_connected_pore_fraction':len(dist)/len(pts),'through_connected':bool(ends),'shortest_path_ratio':min(ends)/(n-1) if ends else None,'interpretation':'voxel geometry, not permeability or manufacturing specification'}
def scaffold_sensitivity(p):
    # Conditional ideal mixture: pore filled with a soft solid, not empty pore mechanics.
    rows=[]
    for width in range(1,min(p['scaffold']['period'],5)):
        geom=scaffold(**{**p['scaffold'],'width':width})
        mech=mechanics({**p['mechanics'],'solid_fraction':1-geom['porosity']})
        rows.append({'width_voxels':width,'porosity':geom['porosity'],'reuss_bound':mech['reuss_bound'],'voigt_bound':mech['voigt_bound']})
    return {'rows':rows,'assumption':'soft solid fills pores; ideal mixture bounds, not a computed scaffold modulus'}
def graph(m):
    nodes=[];edges=[]
    for layer,names in {'material':['DEMO_SCAFFOLD'],'ecm':['DEMO_MATRIX'],'mechanics':['DEMO_STIFFNESS'],'transport':['DEMO_DIFFUSION'],'cell':['DEMO_CELL'],'organoid':['DEMO_ORGANOID'],'molecular':['DEMO_MECHANOSENSOR']}.items():
        for name in names:nodes.append({'id':layer+':'+name,'label':name,'layer':layer,'data_kind':'synthetic'})
    def edge(a,b,t,why):
        edges.append({'source':a,'target':b,'type':t,'evidence':'D','data_kind':'synthetic','record_hash':m['files']['parameters.json'],'falsifier':why})
    edge('material:DEMO_SCAFFOLD','transport:DEMO_DIFFUSION','hypothesis_not_tested','Compare measured effective transport in matched geometries')
    edge('ecm:DEMO_MATRIX','mechanics:DEMO_STIFFNESS','hypothesis_not_tested','Independent mechanical characterization')
    edge('mechanics:DEMO_STIFFNESS','molecular:DEMO_MECHANOSENSOR','hypothesis_not_tested','Independent molecular assay; toy proxy is not expression')
    edge('molecular:DEMO_MECHANOSENSOR','cell:DEMO_CELL','hypothesis_not_tested','Independent cell-state observations')
    edge('transport:DEMO_DIFFUSION','organoid:DEMO_ORGANOID','model_term','Independent concentration profiles')
    edge('cell:DEMO_CELL','organoid:DEMO_ORGANOID','hypothesis_not_tested','Cell composition measurements')
    edge('material:DEMO_SCAFFOLD','ecm:DEMO_MATRIX','hypothesis_not_tested','Independent matrix measurements')
    return {'nodes':nodes,'edges':edges,'clinical_validation':False}
def demo():
    m=manifest();p=load(EX/'parameters.json')
    return {'data_kind':'synthetic','clinical_validation':False,'provenance':m,'diffusion':diffusion(p['da']), 'convergence':convergence(p['da']), 'organoid':organoid(p['da'],p['threshold']), 'mechanics':mechanics(p['mechanics']), 'scaffold':scaffold(**p['scaffold']), 'scaffold_sensitivity':scaffold_sensitivity(p), 'graph':graph(m)}
def fipy_demo():
    import fipy
    import numpy as np
    rows=[]
    for n in (32,64,128):
        mesh=fipy.Grid1D(nx=n,dx=1/n);c=fipy.CellVariable(mesh=mesh,value=1.)
        c.constrain(1.,mesh.facesRight)
        (fipy.DiffusionTerm(coeff=1.)-fipy.ImplicitSourceTerm(coeff=4.)==0).solve(var=c)
        x=np.asarray(mesh.cellCenters[0]);v=np.asarray(c.value);ref=np.array([exact(float(r),4.,'slab') for r in x])
        rows.append({'n':n,'max_error':float(np.max(np.abs(v-ref))),'center_cell':float(v[0]),'difference_from_core':float(np.max(np.abs(v-np.array(diffusion(4.,n,'slab')['c'])))),'balance_residual':abs(float(2*n*(1-v[-1])-4*np.sum(v)/n))})
    return {'version':fipy.__version__,'results':rows,'data_kind':'synthetic','clinical_validation':False}
def fenics_demo():
    import dolfinx, ufl, numpy as np
    from mpi4py import MPI
    from dolfinx import mesh,fem
    from dolfinx.fem.petsc import LinearProblem
    if MPI.COMM_WORLD.size!=1: raise ValueError('Serial benchmark only')
    rows=[]
    for n in (16,32,64):
        domain=mesh.create_unit_interval(MPI.COMM_WORLD,n);V=fem.functionspace(domain,('Lagrange',1))
        right=fem.locate_dofs_geometrical(V,lambda x:np.isclose(x[0],1.))
        bc=fem.dirichletbc(dolfinx.default_scalar_type(1.),right,V);u=ufl.TrialFunction(V);v=ufl.TestFunction(V)
        a=(ufl.inner(ufl.grad(u),ufl.grad(v))+4*u*v)*ufl.dx
        L=fem.Constant(domain,dolfinx.default_scalar_type(0.))*v*ufl.dx
        problem=LinearProblem(a,L,bcs=[bc],petsc_options_prefix=f'tissue_diff_{n}_',petsc_options={'ksp_type':'preonly','pc_type':'lu'});uh=problem.solve()
        if problem.solver.getConvergedReason()<=0:raise RuntimeError('PETSc diffusion did not converge')
        x=V.tabulate_dof_coordinates()[:,0];err=max(abs(float(c.real)-exact(float(r),4.,'slab')) for r,c in zip(x,uh.x.array))
        left=fem.locate_dofs_geometrical(V,lambda x:np.isclose(x[0],0.))
        zero=fem.dirichletbc(dolfinx.default_scalar_type(0.),left,V);disp=fem.dirichletbc(dolfinx.default_scalar_type(.05),right,V)
        problem2=LinearProblem(2*ufl.inner(ufl.grad(u),ufl.grad(v))*ufl.dx,L,bcs=[zero,disp],petsc_options_prefix=f'tissue_mech_{n}_',petsc_options={'ksp_type':'preonly','pc_type':'lu'});uh2=problem2.solve()
        if problem2.solver.getConvergedReason()<=0:raise RuntimeError('PETSc mechanics did not converge')
        e2=max(abs(float(c.real)-.05*float(r)) for r,c in zip(x,uh2.x.array))
        rows.append({'n':n,'diffusion_max_error':err,'elastic_displacement_max_error':e2})
    return {'version':dolfinx.__version__,'results':rows,'data_kind':'synthetic','clinical_validation':False}
def physicell_prepare(source,out):
    """Prepare a short stock-template smoke run; does not build or execute C++."""
    source=Path(source).resolve();out=Path(out).resolve()
    if not re.fullmatch(r'[A-Za-z0-9_./-]+',str(out)):raise ValueError('Use a path without spaces or shell metacharacters')
    commit=subprocess.check_output(['git','-C',str(source),'rev-parse','HEAD'],text=True).strip()
    if commit!='dbd3499250141b27600e91e501c54c46f68f2763':raise ValueError('Expected PhysiCell 1.14.2 pinned source')
    template=source/'sample_projects/template/config/PhysiCell_settings.xml'
    # Read the actual pinned Git object, not a potentially edited working-tree file.
    raw=subprocess.check_output(['git','-C',str(source),'show','HEAD:sample_projects/template/config/PhysiCell_settings.xml'])
    root=ET.fromstring(raw)
    out.mkdir(parents=True,exist_ok=False);(out/'output').mkdir()
    settings={'./overall/max_time':'0.2','./parallel/omp_num_threads':'1','./save/folder':str(out/'output'),'./save/full_data/interval':'0.1','./save/SVG/enable':'false','./options/random_seed':'81'}
    for key,value in settings.items():
        node=root.find(key)
        if node is None:raise ValueError('Unexpected template schema '+key)
        node.text=value
    dest=out/'settings.xml';ET.ElementTree(root).write(dest,encoding='utf-8',xml_declaration=True)
    result={'source_commit':commit,'template_sha256':hashlib.sha256(raw).hexdigest(),'settings_sha256':sha(dest),'settings':str(dest),'data_kind':'synthetic','purpose':'stock template smoke test only, not organoid model'}
    save(out/'provenance.json',result);return result
def physicell_import(xml,xml_sha,mat=None,mat_sha=None):
    """Read a single local MultiCellDS snapshot; never execute binaries from input."""
    xml=Path(xml)
    if xml.stat().st_size>5_000_000 or sha(xml)!=xml_sha: raise ValueError('XML size/hash mismatch')
    raw=xml.read_bytes()
    if re.search(br'<!DOCTYPE|<!ENTITY',raw,re.I):raise ValueError('DTD forbidden')
    root=ET.fromstring(raw)
    if root.tag!='MultiCellDS':raise ValueError('Not MultiCellDS')
    time=root.find('./metadata/current_time')
    if time is None or not math.isfinite(float(time.text)) or float(time.text)<0: raise ValueError('Invalid time')
    result={'time':float(time.text),'time_units':time.get('units','unspecified'),'xml_sha256':xml_sha,'data_kind':'synthetic','clinical_validation':False}
    if (mat is None)!=(mat_sha is None):raise ValueError('Provide both MAT and checksum')
    if mat is not None:
        from scipy.io import loadmat
        mat=Path(mat)
        if mat.stat().st_size>50_000_000 or sha(mat)!=mat_sha:raise ValueError('MAT size/hash mismatch')
        linked=root.find('.//simplified_data/filename')
        if linked is None or Path(linked.text).name!=mat.name:raise ValueError('MAT not linked by XML')
        labels=root.findall('.//simplified_data/labels/label')
        index={v.text.strip():int(v.get('index')) for v in labels if v.text and v.get('index') is not None}
        import numpy as np
        d=loadmat(mat,variable_names=['cells'])['cells']
        if d.ndim!=2 or any(k not in index or not 0<=index[k]<d.shape[0] for k in ('ID','cell_type')):raise ValueError('Missing cell table labels')
        ids=d[index['ID']];types=d[index['cell_type']]
        if not np.all(np.isfinite(ids)) or len(set(ids))!=len(ids) or not np.all(np.isfinite(types)) or not np.all(types==np.floor(types)):raise ValueError('Invalid IDs/types')
        result.update({'matrix_sha256':mat_sha,'cell_count':int(d.shape[1]),'cell_type_counts':{str(int(t)):int(np.sum(types==t)) for t in np.unique(types)}})
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='cmd',required=True)
    for k in ('demo','fipy','fenics','verify'):
        a=s.add_parser(k);a.add_argument('--out',type=Path,required=True)
    a=s.add_parser('diffusion');a.add_argument('--da',type=float,required=True);a.add_argument('--n',type=int,default=64);a.add_argument('--geometry',choices=['sphere','slab'],required=True);a.add_argument('--out',type=Path,required=True)
    a=s.add_parser('physicell-prepare');a.add_argument('--source',type=Path,required=True);a.add_argument('--out',type=Path,required=True)
    a=s.add_parser('physicell-import');a.add_argument('--xml',type=Path,required=True);a.add_argument('--xml-sha256',required=True);a.add_argument('--mat',type=Path);a.add_argument('--mat-sha256');a.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    if a.cmd=='physicell-prepare':print(json.dumps(physicell_prepare(a.source,a.out),indent=2));return
    if a.cmd=='diffusion':r=diffusion(a.da,a.n,a.geometry)
    elif a.cmd=='physicell-import':r=physicell_import(a.xml,a.xml_sha256,a.mat,a.mat_sha256)
    else:r={'demo':demo,'fipy':fipy_demo,'fenics':fenics_demo,'verify':manifest}[a.cmd]()
    save(a.out,r);print(a.out)
if __name__=='__main__':
    try:main()
    except (ValueError,OSError,ImportError,KeyError,RuntimeError,ET.ParseError) as e: print('Error:',e,file=sys.stderr);sys.exit(1)
