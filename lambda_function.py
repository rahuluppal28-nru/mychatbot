import json, os
import boto3

client = boto3.client("bedrock-runtime", region_name="ap-southeast-2")

PAGE = """<!doctype html><meta charset="utf-8"><title>My chatbot</title>
<h2>My chatbot</h2><div id="log"></div>
<form id="f"><input id="q" size="50" autofocus required><button>Send</button></form>
<script>
const history = [], code = prompt("Passcode");
function show(t) { const p = document.createElement("p"); p.textContent = t; log.append(p); }
f.onsubmit = async (e) => {
  e.preventDefault();
  const text = q.value; q.value = ""; show("You: " + text);
  const messages = [...history, {role: "user", content: [{text}]}];
  const r = await fetch("/", {method: "POST", body: JSON.stringify({messages}),
    headers: {"Content-Type": "application/json", "x-passcode": code}});
  if (!r.ok) return show("Error " + r.status);
  const {reply} = await r.json(); show("Bot: " + reply);
  history.push(messages.at(-1), {role: "assistant", content: [{text: reply}]});
};
</script>"""

def lambda_handler(event, context):
    if event["requestContext"]["http"]["method"] == "GET":
        return {"statusCode": 200, "headers": {"Content-Type": "text/html"}, "body": PAGE}

    if event["headers"].get("x-passcode") != os.environ["PASSCODE"]:
        return {"statusCode": 401, "body": "Wrong passcode"}

    messages = json.loads(event["body"])["messages"][-19:]  # limits cost
    response = client.converse(
        modelId="global.anthropic.claude-opus-4-6-v1",
        system=[{"text": "You are a friendly, concise assistant."}],
        messages=messages,
        inferenceConfig={"maxTokens": 4000},
    )
    blocks = response["output"]["message"]["content"]
    reply = "".join(b["text"] for b in blocks if "text" in b) or "(no reply)"
    return {"statusCode": 200, "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"reply": reply})}