import asyncio
import json

from mcp import Client

from hausla.mcp_server import TOOLS, build_server


def run(calls):
    async def go():
        async with Client(build_server(log_level="ERROR")) as c:
            names = [t.name for t in (await c.list_tools()).tools]
            out = []
            for name, args in calls:
                r = await c.call_tool(name, args)
                out.append((r.is_error, r.content[0].text if r.content else ""))
            res = [str(r.uri) for r in (await c.list_resources()).resources]
            prompts = [p.name for p in (await c.list_prompts()).prompts]
            return names, out, res, prompts

    return asyncio.run(go())


def test_mcp_tools():
    names, out, res, prompts = run([
        ("helplines", {"age_band": "13-17"}), ("rights_guide", {"topic": "posh"}), ("rights_guide", {"topic": "dowry demands"}),
        ("find_schemes", {"situations": ["daughter"]}), ("wage_gap", {"kind": "casual", "your_pay": 300}),
        ("maternity_leave", {"due_date": "2027-03-01", "adoption": True}), ("ssy_savings", {"yearly_deposit": 12000, "girl_age": 2}),
        ("loan_emi", {"amount": 100000, "annual_rate": 12, "months": 12}), ("safety_plan", {"lang": "ur"}),
        ("digital_safety", {"problem": "hacked"}), ("letter_draft", {"kind": "rti", "org": "Collector Office"}),
        ("maternity_leave", {"due_date": "soon"}), ("find_schemes", {"situations": ["astronaut"]}),
    ])
    assert tuple(names) == TOOLS
    ok = [json.loads(t) for e, t in out[:11]]
    assert [h["number"] for h in ok[0]["helplines"]][:2] == ["112", "1098"]
    assert ok[1]["id"] == "posh" and ok[2]["matches"][0]["id"] == "dowry"
    assert ok[3]["schemes"][0]["id"] == "ssy"
    assert ok[4]["unit"] == "day" and ok[5]["weeks"] == 12 and ok[6]["maturity"] == 574570 and ok[7]["emi"] == 8885
    assert "Collector Office" in ok[10]["letter"]
    assert out[11][0] and out[12][0]
    assert set(res) == {"hausla://helplines", "hausla://about"} and len(prompts) == 2
