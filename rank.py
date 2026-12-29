import pandas as pd
import json

with open("fixtures.json", encoding="utf-8") as file:
    data = json.load(file)
def rank_disease(data):
   results=[]
   for disease in data["diseases"]:
       shared=[]
       for symptom in data["case"]["symptoms"]:
            if symptom in disease["symptoms"]:
                shared.append(symptom)
       
       A=set(data["case"]["symptoms"])
       B=set(disease["symptoms"])
       C = A.intersection(B)
       D = A.union(B)
       if len(D) == 0:
           jaccard_index = 0.0
       else:
           jaccard_index = float(len(C))/float(len(D))
           results.append((disease["name"], jaccard_index, shared))
       
       
       
   results.sort(key=lambda result: result[1], reverse=True)
   
   
   return results
   

   
      
           
            
ranked_results = rank_disease(data)

for name, score, shared in ranked_results[:3]:
    if score > 0:
        print(f"{name}: {score:.3f} | Shared symptoms: {shared}")
    elif score == 0:
        print("No diseases share symptoms with this case")
