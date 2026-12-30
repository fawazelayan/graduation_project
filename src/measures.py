
import pandas as pd
import numpy as np

def add_truth(df):
  df["is_right"] = df["final_choice"] == df["answer"]
  df["true_verdict"] = np.where(df["is_right"], "Correct", "Incorrect")

  return df

def majority(row):
  votes = [row["muse"],row["granite"],row["qwen"]]

  if votes.count("Correct") >= 2:
    return "Correct"
  elif votes.count("Incorrect") >= 2:
    return "Incorrect"
  else:
    return ""

def scores(df,col):
  wrong = df[~df["is_right"]]
  right = df[df["is_right"]]

  accuracy = (df[col] == df["true_verdict"]).mean() * 100
  caught = (wrong[col] == "Incorrect").mean() * 100
  rejected = (right[col] == "Incorrect").mean() * 100
  balanced = (caught+(100-rejected))/2

  return {"accuracy":accuracy,
          "caught":caught,
          "rejected":rejected,
          "balanced":balanced
          }
def ece(conf,is_ok):
 conf = pd.to_numeric(conf,errors="coerce")
 valid = conf.notna()
 conf = conf[valid]
 is_ok = is_ok[valid]

 if len(conf) == 0:
   return np.nan

 groups = (conf // 10).clip(upper=9)
 total=0

 for i in range(10):
   mask = groups == i

   if mask.sum() == 0:
     continue

   avg_conf = conf[mask].mean() / 100
   avg_is_ok = is_ok[mask].mean()

   difference = abs(avg_is_ok - avg_conf)
   weight = mask.sum() / len(conf)
   weighted_difference = difference * weight

   total+=weighted_difference

 return total
def boot_range(df,func,n=1000,seed=42):
  rng = np.random.default_rng(seed)
  ids = df["id"].unique()
  groups = {}
  out=[]

  for question_id,rows in df.groupby("id"):
   groups[question_id] = rows

  for _ in range(n):
    pick = rng.choice(ids,size=len(ids),replace=True)
    sample = pd.concat([groups[question_id] for question_id in pick])
    out.append(func(sample))

  return np.percentile(out,[2.5,97.5])
