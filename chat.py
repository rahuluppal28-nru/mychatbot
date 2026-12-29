import boto3

client = boto3.client("bedrock-runtime", region_name="ap-southeast-2")
history = []

while True:
    history.append({"role": "user", "content": [{"text": input("You: ")}]})
    response = client.converse(
        modelId="global.anthropic.claude-opus-4-6-v1",
        system=[{"text": "You are a friendly, concise assistant."}],
        messages=history,
        inferenceConfig={"maxTokens": 4000},
    )
    blocks = response["output"]["message"]["content"]
    reply = "".join(b["text"] for b in blocks if "text" in b) or "(no reply)"
    print("Bot:", reply)
    history.append({"role": "assistant", "content": [{"text": reply}]})