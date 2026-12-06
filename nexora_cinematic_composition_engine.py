"""NEXORA CINEMATIC ENVIRONMENT COMPOSITION V8.7: deterministic shot layout refinement."""
from __future__ import annotations
import math

def create_cinematic_composition_plan(scene: dict, base_plan: dict, progress: float = 0.5, cast_count: int = 1) -> dict:
    if not isinstance(scene, dict) or not isinstance(base_plan, dict): raise TypeError("Scène et composition de base doivent être des objets.")
    if isinstance(progress, bool) or not isinstance(progress,(int,float)) or not math.isfinite(progress) or not 0 <= progress <= 1: raise ValueError("Progression invalide.")
    if isinstance(cast_count,bool) or not isinstance(cast_count,int) or not 1 <= cast_count <= 8: raise ValueError("Nombre de personnages invalide.")
    anchor=base_plan.get("subject_anchor",[320,160])
    if not isinstance(anchor,(list,tuple)) or len(anchor)!=2 or any(isinstance(v,bool) or not isinstance(v,(int,float)) for v in anchor): raise ValueError("Ancre de sujet invalide.")
    x,y=float(anchor[0]),float(anchor[1])
    layout=base_plan.get("layout","balanced")
    prompt=" ".join(str(scene.get(k,"")) for k in ("title","story_beat","visual_prompt","visual_direction","description")).lower()
    if cast_count >= 3: balance="group"; x=max(210,min(430,x)); spacing="wide_group"
    elif cast_count == 2: balance="two_subjects"; x=max(190,min(450,x)); spacing="paired"
    else: balance="single_subject"; spacing="single"
    if any(w in prompt for w in ("panorama","plan large","paysage","establishing")): framing="environment_first"; scale="wide"; x=320 if cast_count==1 else x
    elif any(w in prompt for w in ("gros plan","portrait","visage","close-up")): framing="face_first"; scale="close"; y=max(105,min(155,y))
    else: framing="balanced_storytelling"; scale=base_plan.get("shot_scale","medium")
    if layout=="subject_right": x=max(x,390) if cast_count==1 else x
    elif layout=="subject_left": x=min(x,250) if cast_count==1 else x
    safe=base_plan.get("safe_text_bounds",[24,205,616,336])
    if not isinstance(safe,(list,tuple)) or len(safe)!=4: safe=[24,205,616,336]
    return {"module":"NEXORA CINEMATIC ENVIRONMENT COMPOSITION","version":"8.7","framing":framing,"shot_scale":scale,"subject_balance":balance,"subject_anchor":[round(max(70,min(570,x)),2),round(max(85,min(195,y)),2)],"safe_text_bounds":list(safe),"visual_priority":["primary_subject","story_action","environment","caption"],"cast_count":cast_count,"spacing_profile":spacing,"progress":round(float(progress),4),"deterministic":True,"limitation":"rule_based_2d_composition_no_learned_visual_perception"}

def validate_cinematic_composition_plan(plan: dict) -> bool:
    if not isinstance(plan,dict) or plan.get("version")!="8.7" or plan.get("module")!="NEXORA CINEMATIC ENVIRONMENT COMPOSITION": return False
    anchor=plan.get("subject_anchor")
    if not isinstance(anchor,list) or len(anchor)!=2: return False
    if any(isinstance(v,bool) or not isinstance(v,(int,float)) for v in anchor): return False
    if not 70 <= anchor[0] <= 570 or not 85 <= anchor[1] <= 195: return False
    if plan.get("framing") not in ("environment_first","face_first","balanced_storytelling"): return False
    if plan.get("subject_balance") not in ("single_subject","two_subjects","group"): return False
    return isinstance(plan.get("visual_priority"),list) and len(plan["visual_priority"])==4
