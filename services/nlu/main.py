"""NL Intelligence Service - Persian-first NLU"""

from contextlib import asynccontextmanager
import ipaddress
import re
import structlog
from fastapi import FastAPI
from shared.config import settings

logger = structlog.get_logger()

# Security glossary terms
GLOSSARY = {
    "ascan": ["اسکن", "اسکن کردن", "اسکن شبکه", "بررسی شبکه", "network scan"],
    "vulnscan": ["آسیب‌پذیری", "اسکن آسیب‌پذیری", "vulnerability scan", "vuln scan"],
    "nmap": ["nmap", "ان‌مپ", "پورت اسکن", "port scan"],
    "nuclei": ["nuclei", "نوکلی", "템플릿", "template"],
    "bruteforce": ["بروت فورس", "bruteforce", "brute force", "رمز عبور", "پسورد", "password"],
    "exploit": ["اکسپلویت", "exploit", "استفاده از باگ", "استفاده از آسیب‌پذیری"],
    "dns": ["dns", "دی‌ان‌اس", "دامنه", "domain", "subdomain", "زیردامنه"],
    "ssl": ["ssl", "tls", "گواهی", "certificate", "testssl"],
    "http": ["http", "https", "وب", "web", "httpx", "probing"],
    "subdomain": ["زیردامنه", "subdomain", "enum", "enumrate"],
}

OPERATION_CLASSES = {
    "C1": ["ascan", "dns", "ssl", "http"],
    "C2": ["vulnscan", "nmap", "nuclei"],
    "C3": ["bruteforce"],
    "C4": ["exploit"],
}


def classify_operation(intents: list[str]) -> str:
    """Determine highest operation class from detected intents."""
    for cls in ["C4", "C3", "C2", "C1"]:
        for intent in intents:
            if intent in OPERATION_CLASSES.get(cls, []):
                return cls
    return "C1"


def extract_targets(text: str) -> list[dict]:
    """Extract CIDRs, IPs, FQDNs from text."""
    targets = []
    
    # CIDR patterns (IPv4 and IPv6)
    cidr_pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}/\d{1,2}\b'
    for match in re.finditer(cidr_pattern, text):
        try:
            network = ipaddress.ip_network(match.group(), strict=False)
            targets.append({"type": "cidr", "value": str(network)})
        except ValueError:
            pass
    
    # IPv4 addresses
    ip_pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
    for match in re.finditer(ip_pattern, text):
        ip = match.group()
        if not any(t["value"] == ip for t in targets):
            try:
                ipaddress.ip_address(ip)
                targets.append({"type": "ip", "value": ip})
            except ValueError:
                pass
    
    # FQDNs (basic pattern)
    fqdn_pattern = r'\b[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(?:\.[a-zA-Z]{2,})+\b'
    for match in re.finditer(fqdn_pattern, text):
        fqdn = match.group().lower()
        if not any(t["value"] == fqdn for t in targets) and not re.match(r'^\d+\.\d+\.\d+\.\d+$', fqdn):
            targets.append({"type": "fqdn", "value": fqdn})
    
    return targets


def detect_intents(text: str) -> list[str]:
    """Detect security intents from text using glossary."""
    text_lower = text.lower()
    detected = []
    for intent, keywords in GLOSSARY.items():
        for kw in keywords:
            if kw.lower() in text_lower:
                detected.append(intent)
                break
    return detected


def build_subtasks(intents: list[str], targets: list[dict]) -> list[dict]:
    """Build subtasks from intents and targets."""
    subtasks = []
    
    if "nmap" in intents or "ascan" in intents:
        for t in targets:
            if t["type"] in ("cidr", "ip"):
                subtasks.append({
                    "tool": "nmap",
                    "args": {"target": t["value"], "args": "-sS -T4"}
                })
    
    if "nuclei" in intents or "vulnscan" in intents:
        for t in targets:
            if t["type"] in ("cidr", "ip", "fqdn"):
                subtasks.append({
                    "tool": "nuclei",
                    "args": {"target": t["value"], "templates": "cves"}
                })
    
    if "bruteforce" in intents:
        for t in targets:
            if t["type"] == "ip":
                subtasks.append({
                    "tool": "script",
                    "args": {"script": f"hydra -L /wordlists/users.txt -P /wordlists/pass.txt {t['value']} ssh"}
                })
    
    if "dns" in intents or "subdomain" in intents:
        for t in targets:
            if t["type"] == "fqdn":
                subtasks.append({
                    "tool": "dnsrecon",
                    "args": {"target": t["value"]}
                })
    
    if "ssl" in intents:
        for t in targets:
            if t["type"] in ("ip", "fqdn"):
                target_val = t["value"]
                if ":" not in target_val:
                    target_val += ":443"
                subtasks.append({
                    "tool": "sslscan",
                    "args": {"target": target_val}
                })
    
    if "http" in intents:
        for t in targets:
            if t["type"] in ("ip", "fqdn"):
                subtasks.append({
                    "tool": "httpx",
                    "args": {"target": t["value"]}
                })
    
    # Default: if no specific tool detected but we have targets, do nmap
    if not subtasks and targets:
        for t in targets:
            if t["type"] in ("cidr", "ip"):
                subtasks.append({
                    "tool": "nmap",
                    "args": {"target": t["value"], "args": "-sS -T4"}
                })
    
    return subtasks


def generate_interpretation_fa(intents: list[str], targets: list[dict], op_class: str) -> str:
    """Generate Persian interpretation of what will be done."""
    if not targets:
        return "هیچ هدف مشخصی یافت نشد. لطفاً محدوده IP یا دامنه را ذکر کنید."
    
    target_str = "، ".join([t["value"] for t in targets[:3]])
    if len(targets) > 3:
        target_str += f" و {len(targets) - 3} مورد دیگر"
    
    actions = []
    if "nmap" in intents or "ascan" in intents:
        actions.append("اسکن پورت‌های باز و تشخیص سرویس‌ها")
    if "nuclei" in intents or "vulnscan" in intents:
        actions.append("اسکن آسیب‌پذیری با nuclei")
    if "bruteforce" in intents:
        actions.append("بروت‌فورس SSH")
    if "dns" in intents or "subdomain" in intents:
        actions.append("لیست‌سازی زیردامنه‌ها و رکوردهای DNS")
    if "ssl" in intents:
        actions.append("بررسی تنظیمات SSL/TLS")
    if "http" in intents:
        actions.append("بررسی سرویس‌های HTTP/HTTPS")
    if not actions:
        actions.append("اسکن شبکه")
    
    will_not = []
    if op_class == "C1":
        will_not = ["استفاده از اکسپلویت", "بروت‌فورس", "تغییر تنظیمات"]
    elif op_class == "C2":
        will_not = ["بروت‌فورس", "اکسپلویت", "تغییر تنظیمات سیستم"]
    elif op_class == "C3":
        will_not = ["اکسپلویت", "تغییر تنظیمات سیستم"]
    else:
        will_not = ["تغییرات غیرمجاز"]
    
    return (
        f"من {'، '.join(actions)} روی {target_str} انجام می‌دهم. "
        f"این عملیات کلاس {op_class} است. "
        f"اقداماتی که انجام نخواهد شد: {'، '.join(will_not)}."
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("nlu_started", version=settings.VERSION)
    yield
    logger.info("nlu_stopped")


app = FastAPI(
    title="Sylvie - NL Intelligence", version=settings.VERSION, lifespan=lifespan,
)


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "nlu"}


@app.post("/v1/parse")
async def parse_utterance(request: dict):
    """
    Parse natural language utterance into TaskSpec.

    Input: { "text": "user utterance", "lang": "fa|en", "context": {...}, "engagement_id": "..." }
    Output: { "task_spec": {...}, "confidence": 0.9, "interpretation": {...}, "questions": [] }
    """
    text = request.get("text", "")
    lang = request.get("lang", "fa")
    context = request.get("context", {})
    engagement_id = request.get("engagement_id") or context.get("engagement_id")

    # Detect intents and extract targets
    intents = detect_intents(text)
    targets = extract_targets(text)
    op_class = classify_operation(intents)
    subtasks = build_subtasks(intents, targets)
    
    # Primary target (first CIDR/IP found)
    primary_target = {}
    for t in targets:
        if t["type"] in ("cidr", "ip"):
            primary_target = t
            break
    if not primary_target and targets:
        primary_target = targets[0]

    # Confidence based on detection quality
    confidence = 0.5
    if intents:
        confidence += 0.2
    if targets:
        confidence += 0.2
    if subtasks:
        confidence += 0.1
    confidence = min(confidence, 0.95)

    # Generate clarification questions if low confidence
    questions = []
    if confidence < settings.NLU_CONFIDENCE_THRESHOLD_LOW:
        if not targets:
            questions.append({
                "id": "target",
                "question_fa": "چه محدوده IP یا دامنه‌ای می‌خواهید اسکن شود؟",
                "question_en": "What IP range or domain should be scanned?",
                "type": "cidr"
            })
        if not intents:
            questions.append({
                "id": "intent",
                "question_fa": "چه نوع اسکن یا عملیات مد نظر است؟",
                "question_en": "What type of scan or operation?",
                "type": "choice",
                "options": ["vulnerability_scan", "port_scan", "dns_enum", "ssl_check"]
            })

    interpretation_fa = generate_interpretation_fa(intents, targets, op_class)

    return {
        "task_spec": {
            "version": "1.0",
            "input": {"text": text, "lang": lang},
            "intent": intents[0] if intents else "unknown",
            "operation_class": op_class,
            "target": primary_target,
            "authorization": {"engagement_id": engagement_id},
            "subtasks": subtasks,
            "interpretation": {
                "will_do": [s["tool"] for s in subtasks],
                "will_not_do": ["exploit", "bruteforce", "system_modification"] if op_class == "C1" else [],
                "risk_notes": [],
            },
        },
        "confidence": round(confidence, 2),
        "interpretation": {
            "fa": interpretation_fa,
            "en": f"I will perform {'/'.join([s['tool'] for s in subtasks])} on {primary_target.get('value', 'target')}. Class: {op_class}.",
        },
        "questions": questions,
    }


@app.post("/v1/clarify")
async def clarify(request: dict):
    """Handle clarification answers and re-parse."""
    # TODO: Implement clarification loop with context
    return {"status": "ok", "message": "Clarification received, re-parsing..."}