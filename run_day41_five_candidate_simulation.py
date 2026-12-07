import json, csv
from pathlib import Path
from unified_scoring.engine import UnifiedScoringEngine, load_unified_config
ROOT=Path(__file__).resolve().parent
records=json.loads((ROOT/"outputs"/"day41_five_candidate_input.json").read_text(encoding="utf-8"))
engine=UnifiedScoringEngine(load_unified_config(ROOT/"config"/"unified_scoring_weights.json"))
results=[engine.calculate(x) for x in records]
results.sort(key=lambda x:x["hiring_fit_percentage"], reverse=True)
for rank,x in enumerate(results,1): x["test_rank"]=rank
out=ROOT/"outputs"; (out/"day41_five_candidate_simulation.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
fields=["test_rank","candidate_id","candidate_name","role","hiring_fit_percentage","score_coverage_percent","scoring_status"]
with (out/"day41_five_candidate_simulation.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
 for x in results: w.writerow({k:x.get(k) for k in fields})
print(f"Processed {len(results)} synthetic candidates")
for x in results: print(f"{x['test_rank']}. {x['candidate_name']}: {x['hiring_fit_percentage']:.2f} ({x['scoring_status']})")
