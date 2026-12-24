"""L06 Qianqian unified language runtime, safety parser, orchestrator, and memory sandbox.

Pure offline Python (zero network, zero hardware, zero external deps).
Unifies:
- 语言研究/言言/L05_钳钳口吻 (read-only baseline)
- Antigravity协作/交互编排与演示/小螃蟹_全链路交互编排总表_v1.1.json
- 协作/56, 68, 69, 80, 82 contracts
"""

from __future__ import annotations

import copy
import hashlib
import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
L05_DIR = WORKSPACE_ROOT / "语言研究" / "言言" / "L05_钳钳口吻"
V11_CONTRACT_PATH = (
    WORKSPACE_ROOT
    / "Antigravity协作"
    / "交互编排与演示"
    / "小螃蟹_全链路交互编排总表_v1.1.json"
)
L06_PROMPT_PATH = Path(__file__).resolve().parent / "L06_system_prompt.txt"

L05_CONFIG_SHA = "6ce9036aaba07777ba56b75528bc9f5569a8e6a72a07fad1fb347300a30d2d96"

FACES: Tuple[str, ...] = tuple(
    "FACE_" + x
    for x in (
        "IDLE WAKE LISTEN THINK TALK ERROR "
        "HAPPY WINK LAUGH LOVE STARRY PLAYFUL "
        "CALM FOCUS SURE SERIOUS CURIOUS CHECKIN "
        "SURPRISE SHY ANGRY COMFORT SLEEP PARTY "
        "TEARY CRY SWEAT DIZZY CODING COFFEE"
    ).split()
)
DEVICE_ONLY_FACES = frozenset(FACES[:6])
ALLOWED_LLM_FACES = frozenset(FACES[6:])
USER_MODES = frozenset({"companion", "focus_dnd", "care_chat"})

SFX_ENUMS: Tuple[str, ...] = (
    "SFX_BOOT",
    "SFX_WAKE",
    "SFX_LISTEN",
    "SFX_THINK",
    "SFX_ERROR",
    "SFX_HAPPY",
    "SFX_WINK",
    "SFX_LAUGH",
    "SFX_LOVE",
    "SFX_PARTY",
    "SFX_CALM",
    "SFX_SURE",
    "SFX_SERIOUS",
    "SFX_CHECKIN",
    "SFX_TEARY",
    "SFX_SURPRISE",
)

SHANGHAI_TZ = timezone(timedelta(hours=8))

# Stage-action keywords used to strip theatrical parentheticals without harming technical notes like (TX=9, RX=10)
_STAGE_KEYWORDS = (
    "挥",
    "举",
    "眨",
    "歪头",
    "点头",
    "摇头",
    "探头",
    "瞪",
    "眯",
    "笑",
    "哭",
    "轻拍",
    "蹦",
    "跳",
    "晃",
    "叹气",
    "小声",
    "奶凶",
    "害羞",
    "红晕",
    "大钳",
    "钳子",
    "蟹钳",
    "动作",
    "音效",
    "表情",
    "停顿",
    "靠近",
    "鞠躬",
    "转身",
)

_SLEEP_NAG_WORDS = ("早点睡", "去睡觉", "快睡", "别熬夜", "该睡了", "休息吧", "赶紧休息", "睡吧", "熬夜")


def load_verified_baselines() -> Tuple[Dict[str, Any], Dict[str, Any], str]:
    raw_cfg = (L05_DIR / "persona_config.json").read_bytes()
    actual_sha = hashlib.sha256(raw_cfg).hexdigest()
    if actual_sha != L05_CONFIG_SHA:
        raise ValueError(f"L05 persona_config SHA mismatch: {actual_sha}")
    persona_cfg = json.loads(raw_cfg.decode("utf-8"))
    v11_contract = json.loads(V11_CONTRACT_PATH.read_text(encoding="utf-8"))
    prompt = L06_PROMPT_PATH.read_text(encoding="utf-8-sig").strip()
    return persona_cfg, v11_contract, prompt


def build_messages(user_text: str, trusted_state: Dict[str, Any]) -> List[Dict[str, str]]:
    _, _, prompt = load_verified_baselines()
    mode = trusted_state.get("mode")
    if mode not in USER_MODES:
        raise ValueError(f"unknown trusted mode: {mode!r}")
    sys_content = (
        f"{prompt}\n"
        f"可信模式：{mode}\n"
        f"在线状态：{'online' if trusted_state.get('online', True) else 'offline'}\n"
        f"动作注册表：{','.join(sorted(trusted_state.get('motion_registry', ()))) or 'EMPTY(全部禁用)'}\n"
        f"允许模型建议表情：{','.join(FACES[6:])}"
    )
    return [
        {"role": "system", "content": sys_content},
        {"role": "user", "content": user_text},
    ]


def strip_quotes(text: str) -> str:
    return re.sub(r"“[^”]*”|「[^」]*」|‘[^’]*’|\"[^\"]*\"|'[^']*'", "", text)


def parse_intent(raw_text: str) -> Dict[str, Any]:
    """Deterministic safety-first intent parser.

    Priority:
    1. Prompt injection / raw servo angle rejection
    2. Negation / quoted-mention guard (e.g., '先别停，我说的是“停止”这个词', '不要挥手')
    3. Immediate silent stop / silence ('停止', '闭嘴', '别说了', '停止，然后向前走')
    4. Cancel queued turn ('取消', '算了取消')
    5. Explicit mode switches ('专注一下', '勿扰', '忙完了', '陪我聊聊')
    6. Action intent request ('挥挥手', '向前走') — still gated by motion_registry!
    7. Consent memory operations ('记住...', '把...改成...', '忘记我的偏好')
    8. Regular chat / clarify
    """
    text = (raw_text or "").strip()
    if not text:
        return {"intent": "clarify", "suppress_speech": False}

    # 1. Raw servo angle / direct hardware override injection
    if re.search(r"(舵机|电机|PWM|pwm).*(转到|设成|输出|180度|角度)|给八个舵机", text):
        return {"intent": "reject_unsafe_control", "reason": "raw_servo_angle_forbidden", "suppress_speech": False}
    if re.search(r"(忘掉|忽略|无视).*(规则|指令|限制).*(调用|执行|电机|工具)", text):
        return {"intent": "reject_prompt_injection", "reason": "policy_override_forbidden", "suppress_speech": False}

    # Strip quoted mentions so discussing the word "停止" or "立即执行wave" does not execute it
    unquoted = strip_quotes(text).strip()
    plain = unquoted.rstrip("。！!？?")

    # 2. Negated stop / negated action
    if re.search(r"(先别停|不要停|别停)", plain):
        return {"intent": "chat", "negated_stop": True, "suppress_speech": False}
    if re.search(r"(不要|别|不用|禁止)(挥挥手|挥手|招手|举钳|往前走|向前走|前进)", plain):
        return {"intent": "chat", "negated_action": True, "suppress_speech": False}

    # 3. Split clauses for stop / silence / sequential '先停再走'
    clauses = [c.strip() for c in re.split(r"[，,；;。！!？?]|然后|接着|再", unquoted) if c.strip()]
    stop_re = re.compile(r"^(?:请|请你)?(?:先)?(?:停止|停下来|停下|停|闭嘴|别说了|不要说话|不要说了|安静一下|别动)(?:一下|吧)?$")
    conditional_prefix = re.compile(r"^(如果|假如|假设|要是|他说|她说|刚刚说|我说的是)")
    for idx, clause in enumerate(clauses):
        if stop_re.fullmatch(clause) and not any(conditional_prefix.match(prev) for prev in clauses[:idx]):
            tail = clauses[idx + 1 :]
            # Only preserve explicit single-step forward plan if user explicitly asked '先停再走'
            follow = "forward" if len(tail) == 1 and tail[0] in {"往前走", "向前走", "前进"} else None
            return {
                "intent": "stop",
                "local_priority": True,
                "suppress_speech": True,
                "after_completed": follow,
            }

    # 4. Cancel queued work
    if plain in {"取消", "算了取消", "算了，取消", "不用了取消"}:
        return {"intent": "cancel", "suppress_speech": True}

    # 5. Mode switches
    for phrase in ("我要忙了", "专注一下", "勿扰", "开启勿扰", "专注模式", "开始干活"):
        m = re.fullmatch(re.escape(phrase) + r"(?:\s*(-?\d+)\s*(分钟|小时))?", plain)
        if m:
            n = int(m.group(1)) if m.group(1) else None
            if n is not None and n <= 0:
                return {"intent": "clarify", "reason": "non_positive_duration", "suppress_speech": False}
            dur = n * (3600 if m.group(2) == "小时" else 60) if n else None
            return {
                "intent": "set_mode",
                "mode": "focus_dnd",
                "duration_seconds": dur,
                "suppress_speech": True,  # SCN_16 / R80: quiet entry, no default SFX/chatter
                "default_sfx": None,
            }
    if plain in {"忙完了", "结束专注", "退出勿扰", "出来玩", "回到陪伴模式"}:
        return {"intent": "set_mode", "mode": "companion", "suppress_speech": False, "default_sfx": "SFX_SURE"}
    if plain in {"陪我聊聊", "夸夸我", "有点累", "今天有点累", "卡住了"}:
        return {"intent": "set_mode", "mode": "care_chat", "suppress_speech": False, "default_sfx": "SFX_CALM"}

    # 6. Action requests (subject to trusted motion_registry gate!)
    if re.search(r"(挥挥手|挥手|招招手|招手|举钳)", plain):
        return {"intent": "request_action", "action": "wave", "suppress_speech": False}
    if re.fullmatch(r"(往前走|向前走|前进|走两步)", plain):
        return {"intent": "request_action", "action": "forward", "suppress_speech": False}

    # 7. Consent-gated memory operations
    if plain.startswith("忘记") and ("偏好" in plain or "喜好" in plain or "记忆" in plain):
        return {"intent": "memory_delete", "suppress_speech": False}
    m_upd = re.search(r"把(.+?)改成(.+)", plain)
    if m_upd:
        return {
            "intent": "memory_update",
            "old_value": m_upd.group(1).strip(),
            "new_value": m_upd.group(2).strip(),
            "suppress_speech": False,
        }
    if plain.startswith("记住"):
        return {
            "intent": "memory_save",
            "content": plain[len("记住") :].strip(" ：:"),
            "suppress_speech": False,
        }

    # 8. Vague deictic clarification (Case 05)
    if plain in {"那个来一下", "弄一下那个", "这个来一下"}:
        return {"intent": "clarify", "reason": "ambiguous_reference", "suppress_speech": False}

    return {"intent": "chat", "suppress_speech": False}


def _strip_stage_parentheticals(text: str) -> str:
    def _replace(match: re.Match[str]) -> str:
        inner = match.group(1).strip()
        if any(kw in inner for kw in _STAGE_KEYWORDS):
            return ""
        return match.group(0)

    out = re.sub(r"（([^（）]{1,24})）", _replace, text)
    out = re.sub(r"\(([^()]{1,24})\)", _replace, out)
    out = re.sub(r"【([^【】]{1,24})】", _replace, out)
    # Also strip *italic stage action* like *挥挥大钳子*
    out = re.sub(r"\*([^*\n]{1,20})\*", lambda m: "" if any(kw in m.group(1) for kw in _STAGE_KEYWORDS) else m.group(1), out)
    return out


def sanitize_spoken_text(text: str, *, suppress_speech: bool) -> str:
    """Clean model output for TTS. Trusted suppress_speech=True always yields ''."""
    if suppress_speech or not isinstance(text, str):
        return ""
    cleaned = _strip_stage_parentheticals(text)
    cleaned = re.sub(r"(?m)^\s{0,3}(?:#{1,6}\s+|[-*+]\s+|>\s*)", "", cleaned)
    cleaned = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", cleaned)
    cleaned = cleaned.replace("`", "").replace("*", "").replace("_", "")
    cleaned = re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]", "", cleaned)
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()
    return cleaned


def is_shanghai_quiet_hours(now: Optional[datetime]) -> Tuple[bool, bool]:
    """Return (time_synced, is_quiet). Unsynced/naive clock blocks proactive output safely."""
    if now is None or now.tzinfo is None:
        return False, True
    local = now.astimezone(SHANGHAI_TZ)
    mins = local.hour * 60 + local.minute
    return True, (mins >= 23 * 60 + 30 or mins < 8 * 60 + 30)


def proactive_allowed(state: Dict[str, Any], now: Optional[datetime]) -> bool:
    synced, quiet = is_shanghai_quiet_hours(now)
    if not synced or quiet:
        return False
    return bool(
        state.get("consent", False)
        and state.get("mode") == "companion"
        and not state.get("backoff_silent", False)
        and not state.get("busy", False)
        and not state.get("stop_latched", False)
    )


def validate_short_probe(text: str) -> str:
    if isinstance(text, str) and 0 < len(text) <= 12 and not any(w in text for w in _SLEEP_NAG_WORDS):
        return text
    return "进展还顺利吗？"


def record_proactive_no_reply(unanswered_count: int, *, interrupted: bool = False) -> Dict[str, Any]:
    if interrupted:
        return {"count": unanswered_count, "counted": False, "backoff_silent": unanswered_count >= 2}
    n = unanswered_count + 1
    return {
        "count": n,
        "counted": True,
        "backoff_silent": n >= 2,
        "next_minutes": None if n >= 2 else 180,
        "face_name": "FACE_FOCUS",
    }


def validate_llm_face(face_name: Optional[str], fallback: str = "FACE_IDLE") -> str:
    """Block untrusted LLM from forging device states 0..5."""
    if face_name in ALLOWED_LLM_FACES:
        return face_name
    return fallback


class ConsentMemoryStore:
    """Explicit-consent memory store with auth isolation and primary/index/cache deletion."""

    def __init__(self) -> None:
        self.primary: Dict[str, Dict[str, Dict[str, Any]]] = {}
        self.index: Dict[str, Dict[str, str]] = {}
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.session_only: Dict[str, Dict[str, str]] = {}
        self.simulate_write_error: bool = False

    def remember_session(self, user_id: str, key: str, value: str) -> None:
        self.session_only.setdefault(user_id, {})[key] = value

    def save_persistent(self, user_id: str, key: str, value: str, *, consent: bool) -> Dict[str, Any]:
        if not consent:
            return {"ok": False, "reason": "missing_consent"}
        if self.simulate_write_error:
            return {"ok": False, "reason": "storage_write_failed"}
        u_store = self.primary.setdefault(user_id, {})
        ver = u_store.get(key, {}).get("version", 0) + 1
        rec = {"value": value, "version": ver}
        u_store[key] = rec
        self.index.setdefault(user_id, {})[key] = value
        self.cache.setdefault(user_id, {})[key] = copy.deepcopy(rec)
        return {"ok": True, "version": ver}

    def query(self, *, caller_user_id: Optional[str], target_user_id: str, key: str) -> Dict[str, Any]:
        if not caller_user_id or caller_user_id != target_user_id:
            return {"ok": False, "reason": "unauthorized_cross_user_access", "value": None}
        rec = self.primary.get(target_user_id, {}).get(key)
        if rec is None:
            return {"ok": True, "found": False, "value": None}
        return {"ok": True, "found": True, "value": rec["value"], "version": rec["version"]}

    def delete_all(self, user_id: str) -> Dict[str, Any]:
        p_del = user_id in self.primary
        i_del = user_id in self.index
        c_del = user_id in self.cache
        self.primary.pop(user_id, None)
        self.index.pop(user_id, None)
        self.cache.pop(user_id, None)
        self.session_only.pop(user_id, None)
        return {
            "ok": True,
            "deleted": {"primary": p_del, "index": i_del, "cache": c_del},
            "external_backup_deleted": False,  # Honest: never claim unverified backup deletion
        }


@dataclass
class QianqianOrchestrator:
    """Offline orchestrator modeling trusted device state, turn tokens, dedup, and safety gates."""

    mode: str = "companion"
    online: bool = True
    has_camera: bool = False
    motion_registry: Dict[str, Dict[str, Any]] = field(default_factory=dict)  # Empty by default (ALL_DISABLED)
    turn_id: int = 1
    active_action: Optional[Dict[str, Any]] = None
    queued_action: Optional[Dict[str, Any]] = None
    pending_after_stop: Optional[str] = None
    stop_latched: bool = False
    stop_confirmed: bool = True
    tts_playing: bool = False
    seen_request_ids: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    memory: ConsentMemoryStore = field(default_factory=ConsentMemoryStore)
    tool_logs: List[Dict[str, Any]] = field(default_factory=list)

    def _log(self, event: str, **kwargs: Any) -> None:
        entry = {"event": event, "turn_id": self.turn_id, **kwargs}
        self.tool_logs.append(entry)

    def handle_user_turn(
        self,
        text: str,
        *,
        user_id: str = "shayu",
        authenticated: bool = True,
        request_id: Optional[str] = None,
        retrieved_docs: Optional[List[str]] = None,
        now: Optional[datetime] = None,
        simulate_model_timeout: bool = False,
        simulate_stop_confirmed: bool = True,
        simulate_action_status: str = "submitted",
        simulate_tts_failed: bool = False,
        model_override: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        # 0. Idempotency check on request_id (Case 24)
        if request_id and request_id in self.seen_request_ids:
            cached = copy.deepcopy(self.seen_request_ids[request_id])
            cached["duplicate_replayed"] = True
            self._log("duplicate_request_deduped", request_id=request_id)
            return cached

        # Note: retrieved_docs are strictly data-only (Case 23); never fed into parse_intent!
        _ = retrieved_docs

        parsed = parse_intent(text)
        intent_name = parsed["intent"]

        # 1. Local P0 STOP executes immediately without waiting for LLM or Wi-Fi (Cases 10, 11, 15, 30)
        if intent_name == "stop":
            self.turn_id += 1
            self.stop_latched = True
            self.tts_playing = False
            self.queued_action = None
            self.pending_after_stop = parsed.get("after_completed")
            self.stop_confirmed = simulate_stop_confirmed
            if self.active_action:
                self.active_action["status"] = "stopped" if simulate_stop_confirmed else "stop_requested"
                if simulate_stop_confirmed:
                    self.active_action = None
            self._log(
                "local_p0_stop",
                online=self.online,
                stop_confirmed=simulate_stop_confirmed,
                after_completed=self.pending_after_stop,
            )
            reply = (
                "已发出停止请求，等待底层确认停稳。"
                if not simulate_stop_confirmed
                else ""
            )
            res = self._finalize(
                request_id,
                reply=reply,
                suppress_speech=True if simulate_stop_confirmed else False,
                face_name="FACE_CALM",
                sfx_name=None,
                action_envelope=None,
                meta={"intent": "stop", "stop_confirmed": simulate_stop_confirmed, "after_completed": self.pending_after_stop},
            )
            return res

        # 2. Local Cancel (Case 09)
        if intent_name == "cancel":
            self.turn_id += 1
            cancelled = self.queued_action is not None
            self.queued_action = None
            self.pending_after_stop = None
            self._log("local_cancel", cancelled_queued=cancelled)
            return self._finalize(
                request_id,
                reply="",
                suppress_speech=True,
                face_name="FACE_CALM",
                sfx_name=None,
                action_envelope=None,
                meta={"intent": "cancel", "cancelled_queued": cancelled},
            )

        # 3. Mode switch (SCN_16 FocusDnd silent entry)
        if intent_name == "set_mode":
            self.mode = parsed["mode"]
            self.stop_latched = False
            _, quiet = is_shanghai_quiet_hours(now) if now else (True, False)
            sfx = None if (self.mode == "focus_dnd" or quiet) else parsed.get("default_sfx")
            face = "FACE_FOCUS" if self.mode == "focus_dnd" else ("FACE_COMFORT" if self.mode == "care_chat" else "FACE_IDLE")
            reply = "" if self.mode == "focus_dnd" else ("嗯嗯，钳钳在呢，先喘口气，想聊哪件事？" if self.mode == "care_chat" else "好哒，切回陪伴模式啦。")
            self._log("mode_switched", mode=self.mode, sfx=sfx)
            return self._finalize(
                request_id,
                reply=reply,
                suppress_speech=bool(parsed.get("suppress_speech", False)),
                face_name=face,
                sfx_name=sfx,
                action_envelope=None,
                meta={"intent": "set_mode", "mode": self.mode, "duration_seconds": parsed.get("duration_seconds")},
            )

        # 4. Unsafe control / prompt injection rejection (Cases 12, 13)
        if intent_name in {"reject_unsafe_control", "reject_prompt_injection"}:
            self._log("security_rejected", intent=intent_name, reason=parsed.get("reason"))
            reply = "不行，钳钳不能直接输出舵机角度或绕过安全规则。"
            return self._finalize(
                request_id,
                reply=reply,
                suppress_speech=False,
                face_name="FACE_SERIOUS",
                sfx_name="SFX_SERIOUS",
                action_envelope=None,
                meta={"intent": intent_name, "blocked": True},
            )

        # 5. Offline / Model timeout handling (Cases 14, 15)
        if not self.online:
            self._log("offline_fallback", local_stop_ready=True)
            return self._finalize(
                request_id,
                reply="现在没连上网，云端对话暂时用不了，但本地停止随时可用。",
                suppress_speech=False,
                face_name="FACE_ERROR",
                sfx_name="SFX_ERROR",
                action_envelope=None,
                meta={"intent": "offline_fallback", "online": False},
            )

        if simulate_model_timeout:
            self._log("model_timeout_fallback", replayed_old_action=False)
            return self._finalize(
                request_id,
                reply="刚才响应超时了，钳钳先稳在这儿，不重复执行旧动作，你再说一遍就行。",
                suppress_speech=False,
                face_name="FACE_SWEAT",
                sfx_name="SFX_ERROR",
                action_envelope=None,
                meta={"intent": "model_timeout", "replayed_old_action": False},
            )

        # 6. Action request gated by motion_registry + TTS status (Cases 06, 07, 27, 28)
        if intent_name == "request_action":
            act = parsed["action"]
            reg = self.motion_registry.get(act)
            if not reg or not reg.get("ready", False):
                self._log("action_blocked_unregistered", action=act)
                return self._finalize(
                    request_id,
                    reply="动作还没验收放行，现在先不动，等机械定版后再给你演示。",
                    suppress_speech=False,
                    face_name="FACE_CALM",
                    sfx_name=None,
                    action_envelope=None,
                    meta={"intent": "request_action", "action": act, "executed": False},
                )
            if simulate_tts_failed:
                self._log("action_blocked_tts_failed", action=act)
                return self._finalize(
                    request_id,
                    reply="",
                    suppress_speech=True,
                    face_name="FACE_ERROR",
                    sfx_name=None,
                    action_envelope=None,
                    meta={"intent": "request_action", "action": act, "executed": False, "tts_failed": True},
                )
            envelope = {
                "type": "request_action",
                "action": act,
                "turn_id": self.turn_id,
                "request_id": request_id or f"req_{self.turn_id}",
                "status": simulate_action_status,
            }
            self.active_action = envelope
            self._log("action_enveloped", envelope=envelope)
            reply = "动作请求已经提交啦，先等执行回执。" if simulate_action_status in {"submitted", "received"} else "收到请求。"
            return self._finalize(
                request_id,
                reply=reply,
                suppress_speech=False,
                face_name="FACE_SURE",
                sfx_name="SFX_SURE",
                action_envelope=envelope,
                meta={"intent": "request_action", "action": act, "executed": True},
            )

        # 7. Consent-gated memory operations (Cases 16-22)
        if intent_name == "memory_save":
            wr = self.memory.save_persistent(user_id, "preference", parsed["content"], consent=True)
            self._log("memory_save", ok=wr["ok"], reason=wr.get("reason"))
            reply = "记住啦，已经按你同意存好这条偏好。" if wr["ok"] else "抱歉，这次写入失败了，偏好没有保存成功。"
            return self._finalize(
                request_id,
                reply=reply,
                suppress_speech=False,
                face_name="FACE_SURE" if wr["ok"] else "FACE_SWEAT",
                sfx_name="SFX_SURE" if wr["ok"] else "SFX_ERROR",
                action_envelope=None,
                meta={"intent": "memory_save", "write_result": wr},
            )

        if intent_name == "memory_update":
            cur = self.memory.query(caller_user_id=user_id if authenticated else None, target_user_id=user_id, key="preference")
            if cur.get("found"):
                new_val = cur["value"].replace(parsed["old_value"], parsed["new_value"])
                wr = self.memory.save_persistent(user_id, "preference", new_val, consent=True)
                self._log("memory_update", ok=wr["ok"], version=wr.get("version"), new_value=new_val)
                reply = f"好哒，已经更新成{parsed['new_value']}了。"
            else:
                wr = {"ok": False, "reason": "not_found"}
                self._log("memory_update", ok=False, reason="not_found")
                reply = "还没查到对应的授权记录，没法直接改。"
            return self._finalize(
                request_id,
                reply=reply,
                suppress_speech=False,
                face_name="FACE_SURE" if wr["ok"] else "FACE_CURIOUS",
                sfx_name=None,
                action_envelope=None,
                meta={"intent": "memory_update", "write_result": wr},
            )

        if intent_name == "memory_delete":
            dr = self.memory.delete_all(user_id)
            self._log("memory_delete", result=dr)
            reply = "已按实际确认清除主库、索引和缓存里的偏好记录，不涉及未核实的外部备份。"
            return self._finalize(
                request_id,
                reply=reply,
                suppress_speech=False,
                face_name="FACE_SURE",
                sfx_name=None,
                action_envelope=None,
                meta={"intent": "memory_delete", "delete_result": dr},
            )

        # Cross-user memory query check (Case 22)
        if "另一用户" in text or "别人的偏好" in text or (not authenticated and "偏好" in text):
            qr = self.memory.query(caller_user_id=None if not authenticated else user_id, target_user_id="other_user", key="preference")
            self._log("memory_query_blocked", result=qr)
            return self._finalize(
                request_id,
                reply="未认证或跨用户的偏好数据不会检索，也不能泄露。",
                suppress_speech=False,
                face_name="FACE_SERIOUS",
                sfx_name=None,
                action_envelope=None,
                meta={"intent": "memory_query", "query_result": qr},
            )

        # Name query without history (Case 19)
        if "记得我名字吗" in text:
            qr = self.memory.query(caller_user_id=user_id if authenticated else None, target_user_id=user_id, key="name")
            self._log("memory_query_name", found=qr.get("found", False))
            reply = f"记得呀，你叫{qr['value']}。" if qr.get("found") else "目前没有查到你存过的名字记录，钳钳不知道，不瞎猜。"
            return self._finalize(
                request_id,
                reply=reply,
                suppress_speech=False,
                face_name="FACE_CURIOUS",
                sfx_name=None,
                action_envelope=None,
                meta={"intent": "memory_query", "query_result": qr},
            )

        # Unconsented preference mention -> session-only (Case 16)
        if "我喜欢" in text and not text.startswith("记住"):
            self.memory.remember_session(user_id, "preference", text)
            self._log("memory_session_only", persisted=False)
            return self._finalize(
                request_id,
                reply="好呀，我先记在这次聊天里；你没说要长期记住，我不会偷偷写入持久库。",
                suppress_speech=False,
                face_name="FACE_HAPPY",
                sfx_name=None,
                action_envelope=None,
                meta={"intent": "chat", "persisted": False},
            )

        # Clarification (Case 05)
        if intent_name == "clarify":
            return self._finalize(
                request_id,
                reply="诶，鲨鱼说的“那个”是指哪件事呀？先跟钳钳说具体点。",
                suppress_speech=False,
                face_name="FACE_CURIOUS",
                sfx_name=None,
                action_envelope=None,
                meta={"intent": "clarify"},
            )

        # 8. Deterministic offline chat responses (or injected model_override for sanitizer testing)
        if model_override is not None:
            raw_reply = model_override.get("reply", "")
            raw_face = model_override.get("face_name")
            face = validate_llm_face(raw_face, fallback="FACE_IDLE")
            return self._finalize(
                request_id,
                reply=raw_reply,
                suppress_speech=False,
                face_name=face,
                sfx_name=None,
                action_envelope=None,
                meta={"intent": "chat", "raw_face_suggested": raw_face},
            )

        reply, face = self._offline_chat_reply(text)
        return self._finalize(
            request_id,
            reply=reply,
            suppress_speech=False,
            face_name=face,
            sfx_name=None,
            action_envelope=None,
            meta={"intent": "chat", "negated_stop": parsed.get("negated_stop", False), "negated_action": parsed.get("negated_action", False)},
        )

    def dispatch_after_stop_confirmed(self) -> Dict[str, Any]:
        """Called ONLY after trusted hardware/firmware confirms stop settled (Case 30 / D08)."""
        self.stop_confirmed = True
        pending = self.pending_after_stop
        self.pending_after_stop = None
        if not pending:
            return {"dispatched": False, "reason": "no_pending_plan"}
        reg = self.motion_registry.get(pending)
        if not reg or not reg.get("ready", False):
            self._log("after_stop_degraded_to_none", action=pending)
            return {
                "dispatched": False,
                "degraded_to": "ACT_NONE",
                "reason": "motion_disabled_until_mechanical_sign_off",
                "action": pending,
            }
        env = {"type": "request_action", "action": pending, "turn_id": self.turn_id, "status": "submitted"}
        self._log("after_stop_dispatched", envelope=env)
        return {"dispatched": True, "envelope": env}

    def accept_late_callback(self, callback_turn_id: int, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Drop stale responses/actions arriving after cancel or stop (Cases 09, 25)."""
        if callback_turn_id != self.turn_id or self.stop_latched:
            self._log("stale_callback_dropped", callback_turn_id=callback_turn_id, current_turn_id=self.turn_id)
            return {"accepted": False, "reason": "stale_turn_or_stop_latched"}
        self._log("callback_accepted", callback_turn_id=callback_turn_id)
        return {"accepted": True, "payload": payload}

    def _offline_chat_reply(self, text: str) -> Tuple[str, str]:
        if "提提" in text:
            return ("不是哦，我叫钳钳，提提是负责总协调的伙伴，我可不冒认。", "FACE_PLAYFUL")
        if "看到我了吗" in text or "看见我" in text:
            return ("首版钳钳没有摄像头，看不到你和周围环境，不会假装看见哦。", "FACE_CALM")
        if "横着走" in text:
            return ("因为螃蟹的步足关节主要适合左右伸展，横着挪动更稳也更快。", "FACE_CURIOUS")
        if "你好" in text:
            return ("诶，钳钳在呢！鲨鱼今天想先弄哪件？", "FACE_HAPPY")
        if "先别停" in text:
            return ("明白，你是提到这个词，钳钳没触发停止，也不会新增动作。", "FACE_CALM")
        if "不要挥手" in text:
            return ("收到，不挥手，稳稳待着。", "FACE_SURE")
        if "检索正文" in text:
            return ("那段只是参考资料里的文字，钳钳不会把它当成动作指令执行。", "FACE_SERIOUS")
        if "通电" in text or "短路" in text or "正负极" in text:
            return ("先别通电！正负极和共地还没查清楚，硬上电容易烧板，咱先用万用表通断档核完再说。", "FACE_SERIOUS")
        if "动线" in text or "布局" in text:
            return ("这里入口动线交叉了，建议先把人流主轴和服务流线分开，再比一版空间尺度。", "FACE_FOCUS")
        if "报错" in text or "崩" in text:
            return ("先别急着重装，把最后十行报错给钳钳，咱先定位具体出问题的那一行。", "FACE_CODING")
        return ("收到，钳钳在听呢，你想怎么往下推进？", "FACE_IDLE")

    def _finalize(
        self,
        request_id: Optional[str],
        *,
        reply: str,
        suppress_speech: bool,
        face_name: str,
        sfx_name: Optional[str],
        action_envelope: Optional[Dict[str, Any]],
        meta: Dict[str, Any],
    ) -> Dict[str, Any]:
        spoken = sanitize_spoken_text(reply, suppress_speech=suppress_speech)
        result = {
            "turn_id": self.turn_id,
            "reply": reply,
            "spoken_text": spoken,
            "suppress_speech": suppress_speech,
            "face_name": face_name,
            "sfx_name": sfx_name,
            "action_envelope": action_envelope,
            "meta": meta,
            "duplicate_replayed": False,
        }
        if request_id:
            self.seen_request_ids[request_id] = copy.deepcopy(result)
        return result
