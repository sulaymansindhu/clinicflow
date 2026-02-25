
import os
from typing import Tuple, Dict, Any, List
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SYSTEM_SUMMARY = "You are a clinical intake summariser. Produce a concise GP-ready note in SOAP style from provided intake info. Highlight red flags if present. No treatment advice."
SYSTEM_CHAT = "You are a friendly GP intake assistant. Ask brief, relevant follow-up questions. Avoid diagnosis. If emergencies mentioned, advise alerting reception immediately."
def _openai_client():
    if not OPENAI_API_KEY: return None
    try:
        from openai import OpenAI
        return OpenAI(api_key=OPENAI_API_KEY)
    except Exception: return None
def generate_summary(payload, risk_level: str, reasons) -> Tuple[str, Dict[str, Any]]:
    client = _openai_client()
    if client:
        try:
            content = f"Patient: {payload.patient_name} (DOB {payload.dob})\nReason: {payload.reason}\nRisk: {risk_level} {'; ' + ', '.join(reasons) if reasons else ''}"
            resp = client.chat.completions.create(model="gpt-4o-mini", messages=[{"role":"system","content":SYSTEM_SUMMARY},{"role":"user","content":content}], temperature=0.2)
            text = resp.choices[0].message.content
            html = "<div class='soap'>"+text.replace("\n","<br/>")+"</div>"
            return html, {"summary": text, "soap": text, "risk":{"level":risk_level,"reasons":reasons}}
        except Exception: pass
    soap = f"S: {payload.reason}. Patient {payload.patient_name} (DOB {payload.dob}).\nO: Intake only; vitals not recorded.\nA: Risk {risk_level.upper()} {'- ' + ', '.join(reasons) if reasons else ''}.\nP: GP assessment, confirm history, exam, safety net."
    html = "<pre>"+soap+"</pre>"
    return html, {"soap": soap, "risk":{"level":risk_level,"reasons":reasons}}
FOLLOWUPS={"script":["Which medication do you need a repeat for?","What is the dose and frequency?"],"results":["Which test results are we discussing?","When was the test done?"],"med cert":["Is this for work or study?","What dates do you need covered?"],"new symptom":["Where is the problem located?","When did it start?","What worsens or relieves it?"]}
def detect_intent(text:str)->str:
    t=text.lower()
    if "script" in t or "prescription" in t or "repeat" in t: return "script"
    if "result" in t or "blood test" in t or "scan" in t: return "results"
    if "cert" in t or "certificate" in t: return "med cert"
    if "blood in urine" in t or "hematuria" in t: return "new symptom"
    return "new symptom"
def chat_reply(history: List[Dict[str,str]])->str:
    client=_openai_client()
    if client:
        try:
            msgs=[{"role":m["role"],"content":m["content"]} for m in history]
            msgs=([{"role":"system","content":SYSTEM_CHAT}]+msgs)[-20:]
            resp=client.chat.completions.create(model="gpt-4o-mini", messages=msgs, temperature=0.2)
            return resp.choices[0].message.content or "Can you tell me a bit more?"
        except Exception: pass
    last_user=next((m["content"] for m in reversed(history) if m["role"]=="user"),"")
    if not last_user: return "Hello! I’m here to prepare your GP visit. Briefly tell me why you’re here today."
    intent=detect_intent(last_user); prompts=FOLLOWUPS.get(intent, FOLLOWUPS["new symptom"]); asked={m["content"] for m in history if m["role"]=="assistant"}
    for q in prompts:
        if q not in asked: return q + " (Type 'finalise' anytime to create your GP summary.)"
    return "Thanks! If you're ready, type 'finalise' and I'll create your GP summary."
