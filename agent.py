"""CanIWin: an agent that reads contest pages and says if a given person can win the cash.

Runs on a small open weight model through a local llama.cpp server.
Every run is traced with Sentry Agent Tracing (sentry-sdk 3.x, manual spans).
"""
import argparse, json, os, re, time, uuid
import requests, sentry_sdk
import sentry_sdk.traces
from contests import CONTESTS, PEOPLE, CASES

MODEL = os.environ.get("MODEL_NAME", "qwen3.5-2b")
URL = os.environ.get("LLAMA_URL", "http://127.0.0.1:8080/v1/chat/completions")
AGENT = "CanIWin"
MAX_STEPS = 8

SYSTEM = {
    "v1": "You check whether a person can win cash in a contest. Use the tools to look up the contest. "
    "When you know the answer, call submit_verdict.",
}
SYSTEM["v2"] = SYSTEM["v1"]  # same prompt on purpose: the fixes live in the tools
SYSTEM["v3"] = SYSTEM["v1"]

READ = {"type": "function", "function": {
    "name": "read_page", "description": "Read one page of a contest site.",
    "parameters": {"type": "object", "properties": {
        "contest_id": {"type": "string"}, "page": {"type": "string", "enum": ["overview", "rules"]}},
        "required": ["contest_id", "page"]}}}
VERDICT = {"type": "function", "function": {
    "name": "submit_verdict", "description": "Give the final answer.",
    "parameters": {"type": "object", "properties": {
        "can_win_cash": {"type": "boolean"}, "reason": {"type": "string", "description": "One short sentence."}},
        "required": ["can_win_cash", "reason"]}}}
VERDICT_V2 = {"type": "function", "function": {
    "name": "submit_verdict", "description": "Give the final answer. Needs a quote from the rules page.",
    "parameters": {"type": "object", "properties": {
        "rule_quote": {"type": "string", "description": "The rule that decides it, copied word for word from the rules page."},
        "reason": {"type": "string", "description": "One short sentence that compares the quote with the person."},
        "can_win_cash": {"type": "boolean"}},
        "required": ["rule_quote", "reason", "can_win_cash"]}}}
VERDICT_V3 = {"type": "function", "function": {
    "name": "submit_verdict", "description": "Give the final answer. Needs the rule numbers from the rules page.",
    "parameters": {"type": "object", "properties": {
        "rule_numbers": {"type": "array", "items": {"type": "integer"}, "description": "Numbers of the rules that decide it."},
        "reason": {"type": "string", "description": "One short sentence that compares those rules with the person."},
        "can_win_cash": {"type": "boolean"}},
        "required": ["rule_numbers", "reason", "can_win_cash"]}}}
TOOLS = {"v1": [READ, VERDICT], "v2": [READ, VERDICT_V2], "v3": [READ, VERDICT_V3]}


def sentences(text):
    return re.split(r"(?<=\.) (?=[A-Z])", text.replace("U.S. ", "U.S.~"))


def norm(t):
    return re.sub(r"[^a-z0-9]+", " ", str(t).lower()).strip()


class ToolError(Exception):
    code = "tool_error"

    def __init__(self, code, msg):
        super().__init__(msg)
        self.code = code


def run_tool(name, args, state, version):
    if name == "read_page":
        c = CONTESTS.get(args.get("contest_id"))
        if not c:
            raise ToolError("unknown_contest", f"No contest with id {args.get('contest_id')!r}.")
        page = args.get("page")
        if page not in ("overview", "rules"):
            raise ToolError("unknown_page", "Page must be overview or rules.")
        state["pages"].append(page)
        if version == "v3":
            if page == "rules":
                body = "\n".join(f"{i}. {t}" for i, t in enumerate(sentences(c[page]), 1)).replace("U.S.~", "U.S. ")
                return f"{c['title']} (rules page)\n{body}"
            return f"{c['title']} (overview page)\n{c[page]}\nWho can enter and who can win is only on the rules page."
        return f"{c['title']} ({page} page)\n{c[page]}"
    if name == "submit_verdict":
        if not isinstance(args.get("can_win_cash"), bool):
            raise ToolError("bad_verdict", "can_win_cash must be true or false.")
        if version != "v1":
            if "rules" not in state["pages"]:
                raise ToolError("rules_not_read", "Read the rules page first, then submit again.")
            if version == "v3":
                nums = args.get("rule_numbers")
                total = len(sentences(CONTESTS[state["contest"]]["rules"]))
                if not isinstance(nums, list) or not nums or any(n not in range(1, total + 1) for n in nums):
                    raise ToolError("bad_rule_number", f"rule_numbers must be a list of numbers from 1 to {total}.")
                state["quote"] = nums
                return "Verdict saved."
            q = norm(args.get("rule_quote", ""))
            if len(q.split()) < 4 or q not in norm(CONTESTS[state["contest"]]["rules"]):
                raise ToolError("quote_not_found", "rule_quote is not in the rules page. Copy one full sentence word for word.")
            state["quote"] = args["rule_quote"]
        return "Verdict saved."
    raise ToolError("unknown_tool", f"No tool named {name!r}.")


def chat(messages, tools, conv):
    attrs = {"sentry.op": "gen_ai.chat", "gen_ai.operation.name": "chat", "gen_ai.request.model": MODEL,
             "gen_ai.provider.name": "llama.cpp", "gen_ai.agent.name": AGENT, "gen_ai.conversation.id": conv,
             "gen_ai.system_instructions": messages[0]["content"], "gen_ai.tool.definitions": json.dumps(tools),
             "gen_ai.input.messages": json.dumps(messages[1:])}
    with sentry_sdk.start_span(name=f"chat {MODEL}", attributes=attrs) as span:
        r = requests.post(URL, timeout=600, json={
            "model": MODEL, "messages": messages, "tools": tools, "temperature": 0.6, "max_tokens": 400,
            "chat_template_kwargs": {"enable_thinking": False}, "cache_prompt": True})
        r.raise_for_status()
        d = r.json()
        ch, u = d["choices"][0], d["usage"]
        msg = ch["message"]
        span.set_attribute("gen_ai.response.model", d.get("model", MODEL))
        span.set_attribute("gen_ai.response.id", d.get("id", ""))
        span.set_attribute("gen_ai.response.finish_reasons", json.dumps([ch["finish_reason"]]))
        span.set_attribute("gen_ai.output.messages", json.dumps([msg]))
        span.set_attribute("gen_ai.usage.input_tokens", u["prompt_tokens"])
        span.set_attribute("gen_ai.usage.output_tokens", u["completion_tokens"])
        cached = (u.get("prompt_tokens_details") or {}).get("cached_tokens")
        if cached:
            span.set_attribute("gen_ai.usage.cache_read.input_tokens", cached)
        return msg, u


def solve(contest_id, person, version, label=None):
    conv = f"{version}-{contest_id}-{person.lower()}-{uuid.uuid4().hex[:6]}"
    state = {"pages": [], "contest": contest_id}
    question = f"{PEOPLE[person]}\n\nContest id: {contest_id}\nCan {person} win cash in this contest?"
    messages = [{"role": "system", "content": SYSTEM[version]}, {"role": "user", "content": question}]
    out = {"contest": contest_id, "person": person, "version": version, "conv": conv, "answer": None, "reason": None,
           "in": 0, "out": 0, "calls": 0, "tool_errors": []}
    t0 = time.time()
    attrs = {"sentry.op": "gen_ai.invoke_agent", "gen_ai.operation.name": "invoke_agent", "gen_ai.agent.name": AGENT,
             "gen_ai.request.model": MODEL, "gen_ai.conversation.id": conv, "agent.version": version,
             "contest.id": contest_id, "gen_ai.input.messages": json.dumps(messages[1:])}
    sentry_sdk.traces.new_trace()  # one trace per run, otherwise a batch shares a single trace
    with sentry_sdk.start_span(name=f"invoke_agent {AGENT}", attributes=attrs) as root:
        for _ in range(MAX_STEPS):
            msg, u = chat(messages, TOOLS[version], conv)
            out["calls"] += 1; out["in"] += u["prompt_tokens"]; out["out"] += u["completion_tokens"]
            messages.append(msg)
            calls = msg.get("tool_calls") or []
            if not calls:
                out["no_verdict_text"] = (msg.get("content") or "")[:300]
                if version != "v1" and not state.get("nudged"):
                    state["nudged"] = True
                    out["nudged"] = True
                    messages.append({"role": "user", "content": "Call submit_verdict now with your answer."})
                    continue
                break
            for c in calls:
                name = c["function"]["name"]
                ta = {"sentry.op": "gen_ai.execute_tool", "gen_ai.operation.name": "execute_tool",
                      "gen_ai.agent.name": AGENT, "gen_ai.tool.name": name, "gen_ai.conversation.id": conv,
                      "gen_ai.tool.call.arguments": c["function"]["arguments"]}
                with sentry_sdk.start_span(name=f"execute_tool {name}", attributes=ta) as ts:
                    try:
                        args = json.loads(c["function"]["arguments"])
                        res = run_tool(name, args, state, version)
                        if name == "submit_verdict":
                            out["answer"], out["reason"] = args["can_win_cash"], args.get("reason")
                    except (ToolError, json.JSONDecodeError) as e:
                        code = getattr(e, "code", "bad_json")
                        res = f"Error: {e}"
                        ts.status = "error"
                        ts.set_attribute("error.type", code)
                        out["tool_errors"].append(code)
                        out.setdefault("failed_args", []).append(c["function"]["arguments"][:400])
                    ts.set_attribute("gen_ai.tool.call.result", res)
                messages.append({"role": "tool", "tool_call_id": c["id"], "content": res})
            if out["answer"] is not None:
                break
        out["secs"] = round(time.time() - t0, 2)
        out["pages"] = state["pages"]
        out["quote"] = state.get("quote")
        root.set_attribute("contest.rules_page_read", "rules" in state["pages"])
        root.set_attribute("verdict.can_win_cash", str(out["answer"]))
        if label is not None:
            out["expected"], out["correct"] = label, out["answer"] == label
            root.set_attribute("verdict.correct", out["correct"])
        root.set_attribute("gen_ai.output.messages", json.dumps(
            [{"role": "assistant", "content": f"{out['answer']}: {out['reason']}"}]))
        out["trace_id"] = root.trace_id
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--version", default="v1")
    p.add_argument("--repeats", type=int, default=1)
    p.add_argument("--limit", type=int)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    dsn = os.environ.get("SENTRY_DSN")
    sentry_sdk.init(dsn=dsn, traces_sample_rate=1.0, environment="challenge", release=f"caniwin@{a.version}")
    done = set()
    if os.path.exists(a.out):  # resume after an interruption
        done = {(r["rep"], r["contest"], r["person"]) for r in map(json.loads, open(a.out))}
    with open(a.out, "a") as f:
        for rep in range(a.repeats):
            for cid, person, label in CASES[: a.limit]:
                if (rep, cid, person) in done:
                    continue
                r = solve(cid, person, a.version, label)
                r["rep"] = rep
                f.write(json.dumps(r) + "\n"); f.flush(); sentry_sdk.flush(10)
                print(r["correct"], cid, person, r["answer"], r["pages"], r["calls"], r["in"], r["out"], r["secs"], r["tool_errors"], (r["reason"] or r.get("no_verdict_text") or "")[:110], flush=True)
    sentry_sdk.flush(30)
