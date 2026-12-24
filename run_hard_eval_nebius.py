#!/usr/bin/env python3
import datetime, os,json,subprocess,sys,time
from pathlib import Path
sys.path.insert(0,".")
from upsolve_memory.agents import ModelBackedSolver,Reviewer
from upsolve_memory.hard_problems import HARD_FAMILIES
from upsolve_memory.memory_store import LocalMemoryStore
from upsolve_memory.problems import FAMILIES
MODEL="deepseek-ai/DeepSeek-V4-Pro-0813"
HELPER=os.environ.get("NEBIUS_CHAT_HELPER", str(Path.home() / "workspace/custom-connectors/custom.nebius-token-factory/bin/chat.py"))
usage={"prompt_tokens":0,"completion_tokens":0,"calls":0}
def generate(prompt):
 payload={"model":MODEL,"temperature":0,"max_tokens":4000,"messages":[{"role":"user","content":prompt+"\nReturn ONLY Python code, no explanation."}]}
 for attempt in range(3):
  p=subprocess.run(["python3",HELPER],input=json.dumps(payload),capture_output=True,text=True,timeout=300)
  try: data=json.loads(p.stdout)
  except Exception: print("bad",p.stdout[:300],file=sys.stderr); time.sleep(10); continue
  if "choices" in data:
   u=data.get("usage") or {}; usage["prompt_tokens"]+=u.get("prompt_tokens",0); usage["completion_tokens"]+=u.get("completion_tokens",0); usage["calls"]+=1
   text=data["choices"][0]["message"]["content"] or ""
   if "```" in text: text=text.split("```")[1].removeprefix("python").strip()
   return text
  print("api error",json.dumps(data)[:400],file=sys.stderr); time.sleep(20)
 raise RuntimeError("model call failed")
rows=[]
for family,hard in HARD_FAMILIES.items():
 train,_=FAMILIES[family]; store=LocalMemoryStore()
 solver=ModelBackedSolver(store,code_generator=generate)
 off=solver.attempt(hard,use_memory=False)
 det=ModelBackedSolver(store); att=det.attempt(train,use_memory=False)
 if not att["passed"]: Reviewer(store).review_failure(train,att)
 on=solver.attempt(hard,use_memory=True)
 row={"family":family,"problem":hard.id,"memory_off":off["passed"],"memory_on":on["passed"],"recalled":len(on["recalled"])}
 rows.append(row); print(row,usage,flush=True)
 cost=usage["prompt_tokens"]/1e6*1.32+usage["completion_tokens"]/1e6*3.96
 doc={"model":MODEL,"provider":"Nebius Token Factory","date":datetime.date.today().isoformat(),"protocol":"HARD_EVAL.md Nebius section","n":len(rows),"off_pass":sum(r["memory_off"] for r in rows),"on_pass":sum(r["memory_on"] for r in rows),"usage":usage,"est_cost_usd":round(cost,4),"rows":rows}
 json.dump(doc,open("hard_eval_nebius_pro_results.json","w"),indent=2)
print(json.dumps(doc,indent=2))
