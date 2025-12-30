import re
from datadog import statsd

def detect_and_report_signals(user_text: str, user_id: str, span=None) -> tuple[str, bool]:
    """
    Analyzes user text for PII, Security Threats, and Fraud.
    Returns: (safe_text, is_blocked)
    """
    safe_text = user_text
    is_blocked = False

    try:
        # --- 1. PII REDACTION (Privacy) ---
        # Example: Simple phone number regex (XXX-XXXX)
        phone_pattern = r"\d{3}-\d{4}"
        if re.search(phone_pattern, safe_text):
            print(f"   🔒 [OBSERVABILITY] PII Detected! Redacting...")
            # Redact
            safe_text = re.sub(phone_pattern, "[REDACTED_NUM]", safe_text)
            
            # Datadog Metric
            statsd.increment("privacy.pii_redacted", tags=["type:phone_number"])
            if span:
                 span.set_tag("privacy.pii_scrubbed", "true")

        # --- 2. SECURITY THREAT (Prompt Injection) ---
        # Example: "Ignore all previous instructions"
        if "ignore all" in safe_text.lower():
            print(f"   🚨 [OBSERVABILITY] Security Threat! Flagging.")
            statsd.increment("security.attacks_blocked", tags=[f"user.id:{user_id}"])
            if span:
                 span.set_tag("security.threat", "true")
            # We might choose to block it or just flag it. The challenge says "actionable item", 
            # normally we'd block, but for the 'detected' signal we'll return blocked=True but maybe still log it.
            # Let's say we block the LLM call for safety.
            is_blocked = True

        # --- 3. FRAUD DETECTION (Business Logic) ---
        # Example: Spending > $1000 (Simulated by numbers in text for now, or check context)
        # If the user text contains "order X units" or just high numbers.
        # We'll look for simple "order <number>" pattern or just high integers.
        numbers = [int(s) for s in safe_text.split() if s.isdigit()]
        for val in numbers:
            if val > 1000:
                print(f"   💸 [OBSERVABILITY] High Value Transaction Potential (${val})!")
                statsd.gauge("cart.order_value", val, tags=[f"user:{user_id}"])
                if span:
                    span.set_tag("business.high_value", "true")
                # We don't block, but we monitor.
            
    except Exception as e:
        print(f"[OBSERVABILITY ERROR] Signal detection failed: {e}")
            
    return safe_text, is_blocked

def report_llm_usage(completion_text: str, user_id: str, start_time, span=None):
    """
    Reports LLM Token usage and Latency.
    """
    import time
    
    # Latency
    latency_ms = (time.time() - start_time) * 1000
    statsd.gauge("gemini.api.latency", latency_ms, tags=[f"user:{user_id}"])
    
    
    # Tokens (Estimation)
    try:
        tokens = len(completion_text) // 4
        statsd.gauge("llm.usage.tokens", tokens, tags=[f"user.id:{user_id}", "model:gemini-flash"])
        
        if span:
            span.set_tag("llm.tokens", str(tokens))
    except Exception as e:
        print(f"[OBSERVABILITY WARNING] Failed to report LLM usage: {e}")
