"""Read-only public metadata retrieval. Python 3.10+, standard library."""
import argparse, csv, json, time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

SPECIES = ("Pleurotus ostreatus", "Trametes versicolor", "Parengyodontium album")
def get(url, params):
    req = Request(url + "?" + urlencode(params), headers={"User-Agent":"Bookskills-MycoPlastic/0.3"})
    with urlopen(req, timeout=45) as r:
        return json.load(r)
def literature(species):
    query = f'"{species}" AND (polyethylene OR plastic biodegradation)'
    data = get("https://www.ebi.ac.uk/europepmc/webservices/rest/search", {"query":query,"format":"json","pageSize":50,"resultType":"core"})
    return [{"species":species,"source":"Europe PMC","id":x.get("id"),"doi":x.get("doi"),"title":x.get("title"),"year":x.get("pubYear"),"status":"requires manual review"} for x in data.get("resultList",{}).get("result",[])]
def protein_metadata(species):
    query = f'organism_name:"{species}" AND (protein_name:laccase OR protein_name:peroxidase)'
    data = get("https://rest.uniprot.org/uniprotkb/search",{"query":query,"format":"json","size":50,"fields":"accession,protein_name,organism_name,reviewed"})
    return [{"species_query":species,"accession":x["primaryAccession"],"organism":x.get("organism",{}).get("scientificName"),"annotation":x.get("proteinDescription",{}),"entry_type":x.get("entryType"),"status":"annotation only; PE activity unverified"} for x in data.get("results",[])]
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",default="run");a=p.parse_args()
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    result={"literature":[],"proteins":[],"errors":[],"scope":"first 50 results per query; not exhaustive"}
    for species in SPECIES:
        for key,fn in (("literature",literature),("proteins",protein_metadata)):
            try: result[key].extend(fn(species))
            except Exception as e: result["errors"].append({"species":species,"source":key,"error":str(e)})
            time.sleep(1)
    (out/"retrieval.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:len(result[k]) for k in ("literature","proteins","errors")}))
    return int(bool(result["errors"]))
if __name__=="__main__": raise SystemExit(main())
